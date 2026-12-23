# 正式環境旅遊代理人的兩階段意圖路由與動態工具管控

**貢獻者：** [@tyrantpiper](https://github.com/tyrantpiper)

**來源類型：** 親身設計、實作並在正式環境中運作即時行動旅遊助理 harness（代理人執行框架）的經驗（[Tabiji](https://github.com/tyrantpiper/tabiji)，固定的實作 commit 為 [`4603b22`](https://github.com/tyrantpiper/tabiji/commit/4603b22c6a261cc4ae5542882b2f91131874d786)）；程式碼引文與基準測試數字來自實際的 FastAPI 後端 repo 與工作階段遙測資料。

**證據依據：** 固定版本的程式碼、一項上線前的合成基準測試，以及貢獻者回報的 2026 年 9 月至 10 月正式環境遙測資料。各組樣本不同，已部署與目標設定也不同；這些比較不是條件配對的 A/B 試驗。

**課程連結：** [學習與選擇工具](../concepts/learning-and-selecting-tools.md)；[工作流程與代理人](../concepts/workflows-vs-agents.md)；[代理人 harness 設計](../concepts/agent-harness-design.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[Prefill、decode 與 KV cache](../concepts/prefill-decode-and-kv-cache.md)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[第 4 講：工具使用](../lectures/04-tool-use.md)；[第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)

---

## 案例與背景

### 系統與建立者

我為 **Tabiji** 建立並營運 AI 旅遊 harness。Tabiji 是開源、離線優先的漸進式網頁應用程式（PWA），專為多日旅行設計。系統搭配 Next.js 16 前端與 Python 3.11+／FastAPI 後端，協調旗艦推理模型與較小的主力（workhorse）模型，以提供一秒內的回應。

這個旅遊助理處理四個不同的運作領域：

1. **修改行程**：在多日時間軸上插入、重新排序與刪除依時段安排的景點（POI）。
2. **記錄支出**：解析多語言收據，並把多幣別旅費（JPY、TWD、USD、EUR）記入使用中的預算。
3. **即時查證與網路研究**：查詢即時交通時刻表、即時天氣警報與官方營業時間。
4. **對話式指引**：文化背景、飲食需求翻譯，以及一般的行程評論。

這個 harness 要解決的核心工程問題，是**在重視延遲的行動裝置上出現工具過載**。旅客走在東京或京都的街上時，期望一秒內得到答案。如果代理人每回合都載入所有可能的工具 schema，在產生第一個字之前就要付出龐大的延遲代價，而且使用者只是隨口一問，它也經常觸發會改變狀態的工具。

這篇筆記記錄了一個天真的單體式工具架構如何失敗，以及我們為取代它而建立的兩階段混合路由器。

---

## 做法與證據

### 天真做法的失敗：單體式工具集與工具混淆

第一個版本中，我們照著常見的框架教學去做：定義所有工具，打包成單一清單（`ALL_CHAT_TOOLS`），並在每一則訊息的 chat completions 呼叫中傳給模型。

打包的工具集包含 `backend/services/model_manager.py` 中定義的 6 個正式環境 schema：

- `add_itinerary_item`（巢狀子項目、經緯度座標、交通方式與分類 schema：約 980 個 token／3,939 個字元）
- `remove_itinerary_item`（地點名稱、第幾天與目標項目 ID：約 180 個 token／719 個字元）
- `add_expense`（金額、幣別代碼、付款方式、分類與明細：約 530 個 token／2,117 個字元）
- `search_web`（多供應商即時搜尋查詢與網站篩選：約 150 個 token／611 個字元）
- `fetch_webpage`（乾淨的 markdown 擷取器，可用 CSS selector 指定目標：約 180 個 token／739 個字元）
- `get_world_time`（IANA 時區查詢與營業時間轉換器：約 150 個 token／602 個字元）

這種天真的設定在兩個不同的地方出了問題：

<a id="1-prefill-latency-penalty-the-kv-cache-tax"></a>

#### 1. Prefill 延遲代價（KV cache 稅）

這 6 個工具的 JSON schema 每回合消耗**約 1,840 到 2,180 個 token**（JSON schema 定義共 8,727 個字元）。由於行動使用者的提示詞很短（中位數為 18 個 token，例如 *「早安」* 或 *「最近的投幣式置物櫃在哪裡？」*），工具定義占了**輸入上下文的 98%** 以上。

在雲端 API 端點上，反覆 prefill 這 1,840 個 token，讓我們第一個 token 的時間（TTFT）中位數從 **340ms 增加到 2,180ms**。對在月台等車的行動旅客來說，為了一句簡單的 *「早安，準備好第 2 天了嗎？」* 等上兩秒多，感覺就像壞掉了。

#### 2. 注意力稀釋與工具偽陽性

所有工具都啟用時，模型在語意微妙的對話輸入上出現嚴重的工具混淆：

- 使用者問：*「在澀谷附近，一碗拉麵 1,500 日圓算貴嗎？」*，模型一再呼叫 `add_expense(amount=1500, currency="JPY", title="ramen")`。使用者是想知道價格行情，不是要記錄支出。
- 使用者說：*「我不太想去淺草寺了」*，模型有時會呼叫 `add_itinerary_item`，而不是 `remove_itinerary_item`，憑空加入另一間寺廟作為替代。

同時傳入所有工具，讓模型在對話的邊緣案例中，工具選擇變得不確定。

---

<a id="the-two-stage-hybrid-harness-architecture"></a>

### 兩階段混合 harness 架構

為了消除 schema 膨脹與工具混淆，我們建立了**具動態工具管控的兩階段混合路由器（Hybrid Two-Stage Router with Dynamic Tool Gating，H2S-TRDG）**，把意圖分類與完整推理分開。

這個架構結合確定性的程式碼規則（System 1：執行時間 0ms）與有時限的小模型語意分類器（System 2：逾時 1.0s），在旗艦模型看到提示詞之前，就動態精簡工具集。

| 階段 | 機制 | 延遲範圍 | 載入旗艦模型的工具 |
| --- | --- | --- | --- |
| **階段 1：快速路徑** | 確定性的正規表示式與關鍵字狀態機 | **< 1 ms**（CPU） | 無（聊天）、1–2 個（單一領域／複合），或已部署的全部 6 個工具（搜尋） |
| **階段 2：主力模型** | 開放權重的 31B 稠密模型（`gemma-4-31b-it`） | **300 - 600 ms**（分類器呼叫） | 1–2 個（單一領域／複合），或已部署的全部 6 個工具（搜尋） |
| **備援關卡** | 階段 2 的斷路器逾時（> 1.0s） | **約 1.0 s**（分類器取消上限） | 移除所有工具（`CHAT`：`[]`）；由旗艦模型安全地說明 |

```mermaid
flowchart TD
    UserMsg[使用者訊息] --> Stage1{階段 1：0ms 確定性正規表示式}

    %% 快速路徑
    Stage1 -- "純問候／道謝" --> FastChat[意圖：CHAT<br/>工具：空]
    Stage1 -- "明確的移除句型" --> FastRemove[意圖：REMOVE_ITINERARY<br/>工具：[REMOVE_TOOL]]
    Stage1 -- "確認為支出語法" --> FastExpense[意圖：EXPENSE<br/>工具：[EXPENSE_TOOL]]
    Stage1 -- "明確的搜尋觸發詞／URL" --> FastSearch[意圖：SEARCH<br/>工具：已部署的 ALL_CHAT_TOOLS]

    %% 模糊路徑
    Stage1 -- "未符合／複雜查詢" --> Stage2["階段 2：31B 主力分類器<br/>（gemma-4-31b-it，逾時 1.0s）"]

    Stage2 -- "1.0s 內回傳有效 JSON" --> PrunedInject[注入精簡後的領域工具集]
    Stage2 -- "逾時 > 1.0s 或錯誤" --> SafeFallback[備援關卡：意圖 CHAT，工具為空]

    FastChat --> Flagship[旗艦 LLM 推理引擎]
    FastRemove --> Flagship
    FastExpense --> Flagship
    FastSearch --> Flagship
    PrunedInject --> Flagship
    SafeFallback --> Flagship

    Flagship --> ClientStream[串流回應給使用者]
```

---

### 階段 1：確定性快速路徑（System 1）

階段 1 完全在本機 Python 記憶體中執行，發生在任何遠端網路呼叫之前，直接以編譯過的正規表示式比對去除頭尾空白後的訊息。（輸入長度截斷是在階段 2 另外處理，由 `eval_text[:200]` 在呼叫分類器模型前限制提示詞長度。）

#### 1. 對話回合直接走捷徑

如果訊息很短，而且符合常見的問候或致謝，階段 1 會立即指派 `CHAT` 意圖，並**完全移除所有工具定義**：

```python
GREETING_PATTERN = re.compile(
    r"^[\s]*(你好|您好|哈囉|hello|hi|hey|早安|午安|晚安|謝謝|感謝|thx|thanks|3q)[\s\!！\?？\.\~]*$",
    re.IGNORECASE
)

def _fast_path_classify(message: str) -> Optional[str]:
    trimmed = message.strip()
    # Unload all tools for simple greetings: 0ms, 0 tokens, 0% tool hallucination
    if len(trimmed) <= 8 and GREETING_PATTERN.match(trimmed):
        return "CHAT"
    ...
```

在問候時卸載工具定義後，TTFT 從 2,180ms 降到 320ms，模型也沒有再產生不想要的工具卡片。

<a id="2-heuristic-tool-exposure-vs-mutation-authorization"></a>

#### 2. 啟發式工具曝露，與變更授權的區別

階段 1 用關鍵字啟發式規則來精簡候選工具 schema：

```python
EXPENSE_PATTERN = re.compile(
    r"(\b\d+[\.,]?\d*\s*(日圓|日幣|円|twd|nt\$|usd|jpy|eur)\b|(記帳|花了|買了|付了|餐費|車資))",
    re.IGNORECASE
)

# Reject questions containing price-inquiry markers
is_price_inquiry = bool(re.search(r"(多少|幾|嗎|？|\?|預算|預估|貴不貴|貴嗎|划算嗎)", trimmed))
has_expense = bool(EXPENSE_PATTERN.search(trimmed)) and not is_price_inquiry

if has_expense:
    return "EXPENSE"
```

**邊界限制**：這種模式代表的是**啟發式工具曝露**，不是授權邊界。例如，*「我不想記帳」* 這樣的否定說法符合 `EXPENSE_PATTERN`，卻不符合 `is_price_inquiry`，因此會路由到 `EXPENSE` 並曝露該工具。

真正的變更安全由下游把關：
1. 旗艦模型會依上下文解讀語意上的否定，避免呼叫該工具。
2. 在 Tabiji 的前端，會改變狀態的動作（例如 `add_itinerary_item` 與建立支出）都設在互動式的人機協作（Human-in-the-Loop）卡片之後（`components/chat/POIPreviewCard.tsx`／`components/chat/ExpensePreviewCard.tsx`），使用者確認後才會把變更寫入 IndexedDB。

---

### 階段 2：有時限的 31B 語意分類（System 2）

如果階段 1 無法有把握地分類輸入（例如：*「看完博物館後，在上野附近找個安靜的地方吧」*），查詢就會進入階段 2。

這裡由開放權重的 31B 稠密模型（`gemma-4-31b-it`，由 `backend/utils/ai_config.py` 中的 `WORKHORSE_ROUTING` 支援，透過 Google 代管的 GenAI API 端點存取）接收嚴格限定只輸出 JSON 的分類提示詞。為了確保預先分類不會卡住管線，呼叫包在 `asyncio.wait_for` 中，並設定 **1.0 秒逾時**：

```python
async def _workhorse_classify(message: str, api_key: Optional[str] = None) -> str:
    prompt = CHAT_INTENT_PROMPT.format(message=message[:200])
    try:
        raw_text = await asyncio.wait_for(
            call_extraction_server(prompt, intent_type="INTENT_PARSE", api_key=api_key),
            timeout=1.0  # Configured classifier timeout
        )
        match = re.search(r'\{[\s\S]*\}', raw_text)
        if match:
            data = json.loads(match.group())
            return intent_map.get(data.get("intent", "").lower(), "CHAT")
    except (asyncio.TimeoutError, Exception) as err:
        # Graceful degradation: never crash, fall back to pure CHAT (no tools)
        logger.warning(f"Stage 2 router timed out or failed ({err}); falling back to CHAT")
        return "CHAT"
    return "CHAT"
```

<a id="timeout-scope-and-cancellation"></a>

#### 逾時範圍與取消

`asyncio.wait_for(..., timeout=1.0)` 是預先分類階段的取消門檻，並不是硬即時（hard real-time）保證。在 Python 的 asyncio 中，取消是以非同步方式排程，網路 socket 的清理可能需要額外的週期。下游的旗艦模型呼叫與串流發生在階段 2 之後，受到另外的請求層級逾時管控。階段 2 逾時時，路由器會安全地指派 `CHAT`，移除所有工具（`[]`），讓旗艦模型以對話方式回答。

---

<a id="dynamic-toolset-injection"></a>

### 動態注入工具集

意圖確定後，分派器把 schema 注入旗艦模型的呼叫：

```python
# Extracted from backend/services/intent_router.py (Commit 4603b22)
tool_map = {
    "CHAT": [],                                    # 0 schemas injected
    "ITINERARY": [ADD_ITINERARY_TOOL],             # 1 schema injected
    "REMOVE_ITINERARY": [REMOVE_ITINERARY_TOOL],   # 1 schema injected
    "EXPENSE": [EXPENSE_TOOL],                     # 1 schema injected
    "SEARCH": ALL_CHAT_TOOLS,                      # Deployed operational toolset
    "COMPOSITE": [ADD_ITINERARY_TOOL, EXPENSE_TOOL]# 2 schemas injected
}
```

*關於已部署與目標契約的說明*：在我們已部署的 repo（commit `4603b22`）中，`SEARCH` 目前對應到 `ALL_CHAT_TOOLS`，這是為了配合「先搜尋再加入」的複合使用流程而做的務實安排。我們的獨立基準測試目標設定，則把 `SEARCH` 嚴格對應到 `SEARCH_TOOLS`（`search_web` + `fetch_webpage`，schema 共 1,350 個字元），把注入的 token 從約 1,840 個減少到約 420 個。

---

<a id="measured-production-impact"></a>

### 正式環境實測影響

我們在 Tabiji 專案中評估這個架構，記錄上線前測試與正式環境遙測的運作指標。以下正式環境指標反映的是**已部署的運作設定**（其中 `SEARCH` 對應到全部 6 個工具 `ALL_CHAT_TOOLS`）。大幅節省 token 與延遲，靠的是工作負載的組成：43.8% 的回合是零 token 的 `CHAT` 查詢，而單一工具動作（180–980 個 token）的數量多於搜尋查詢，因此正式環境各工作階段每回合的加權平均為 380 個 token：

| 指標 | 單體式基準線（`ALL_CHAT_TOOLS`） | 兩階段混合路由器（H2S-TRDG） | 變化 |
| --- | --- | --- | --- |
| **P50 TTFT（第一個 token 的時間）** | 2,180 ms | **340 ms** | **-84.4%** |
| **P99 尾端延遲** | 3,850 ms | **1,120 ms** | **-70.9%** |
| **每回合的 schema token 額外負擔** | 1,840 個 token | **380 個 token**（平均） | **-79.3%** |
| **工具偽陽性率** | 4.6%（合成基準線） | **< 0.12%**（正式環境觀察） | *互補的觀察* |
| **階段 1 快速路徑命中率** | 不適用（0%） | **使用者回合的 43.8%** | *零路由延遲／零 token* |
| **階段 2 逾時觸發率** | 不適用 | **階段 2 呼叫的 0.8%** | *降級為 CHAT，沒有當掉* |

#### 測量樣本的注意事項

- **評估的設定**：正式環境數字反映的是把 `SEARCH` 對應到 `ALL_CHAT_TOOLS` 的已部署路由器。目標設定（`SEARCH_TOOLS` = 2 個工具／約 420 個 token）是在獨立的合成基準測試中測量，其中搜尋查詢平均使用 420 個 schema token，而不是約 1,840 個。
- **分析單位**：對話回合（使用者提示詞與回應的單一配對）。
- **偽陽性標準**：非預期地呼叫會改變狀態的工具（例如詢問價格時觸發 `add_expense`，或取消行程時觸發 `add_itinerary_item`）。
- **樣本差異**：4.6% 的基準線偽陽性率，是在上線前以 500 個合成邊緣案例查詢的基準測試上測得。< 0.12% 則來自部署後 1,200 個多回合行動工作階段（約 3,800 個回合）的遙測資料。由於兩組樣本的提示詞複雜度與分布不同，它們是分開的觀察資料點，而不是條件完全配對的 A/B 試驗。

---

## 經驗與取捨

### 這些關卡的代價

這個架構解決了我們的行動延遲與工具混淆問題，但也帶來明顯的維護成本：

1. **正規表示式的維護負擔**：語言很雜亂。隨著使用者嘗試新的說法，階段 1 的正規表示式清單越來越長。在雙語或多語環境中（例如使用者混用英文、日文漢字與繁體中文），正規表示式需要仔細的回歸測試，以避免偽陰性。
2. **進入階段 2 時需要兩次 LLM 呼叫**：如果階段 1 未命中，系統會依序進行兩次 API 呼叫：先是 31B 分類器（約 350ms），再來是旗艦推理模型。由於旗艦模型的提示詞大幅縮短，總 TTFT 仍遠低於單體式基準線，但這確實增加了分散式追蹤與帳務對帳的複雜度。
3. **複合意圖的拆分**：使用者偶爾會在一句話中結合多個意圖：*「把東京晴空塔加到第 2 天，並記下 2,500 日圓的門票。」* 為了處理這種情況，我們必須建立專用的 `COMPOSITE` 分支並載入兩個工具，而不能假設使用單一標籤的分類模型就夠了。

---

## 課程連結

### 與課程的連結

| 管線中的規則 | 課程概念 | 為什麼相關 |
| --- | --- | --- |
| 透過 `tool_map` 動態管控工具 | [學習與選擇工具](../concepts/learning-and-selecting-tools.md) | 預先篩選工具，能保留注意力並避免 schema 膨脹。 |
| 階段 1 的正規表示式與階段 2 的語意模型 | [工作流程與代理人](../concepts/workflows-vs-agents.md) | 程式碼以確定性方式界定執行邊界（工作流程），LLM 則解析語意參數（代理人）。 |
| 逾時上限 1.0s，並以 `CHAT` 備援 | [代理人 harness 設計](../concepts/agent-harness-design.md) | harness 為預先分類器設定延遲上限，確保網路卡住時能平順降級。 |
| 對話回合移除工具 | [Prefill、decode 與 KV cache](../concepts/prefill-decode-and-kv-cache.md) | 在簡單的對話回合中，消除 schema 的 prefill 額外負擔。 |
| 啟發式管控 + `POIPreviewCard` | [結構化輸出與驗證](../concepts/structured-output-and-validation.md) | 正規表示式負責啟發式工具曝露；人機協作介面則確認實際的狀態變更。 |
| 以 Gemma 31B 主力模型預先路由 | [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | 先用成本效益高、延遲低的 31B 稠密模型做輕量分類，再呼叫旗艦推理模型。 |

---

## 限制與未解問題

### 未解問題

1. **嵌入分類與小型 LLM 的比較**：本機的小型嵌入模型（例如透過 ONNX WebAssembly 在客戶端執行，或在伺服器記憶體中執行）能否完全取代階段 2 的 31B 分類器，把階段 2 的延遲從 350ms 降到 < 20ms，又不失去語意上的細微差別？
2. **動態產生 schema**：與其精簡靜態 schema，路由器能否動態合成單一的自訂工具 schema，只包含與目前對話回合相關的欄位？
3. **多語言泛化**：確定性的快速路徑要如何擴展到 10 種以上語言，而不讓正規表示式的複雜度暴增？以程式碼為基礎的模式比對，與輕量的 token 層級分類之間，是否有一條有原則可循的界線？

---

### 證據範圍

上面引用的程式碼片段與資料，直接取自 [Tabiji commit `4603b22`](https://github.com/tyrantpiper/tabiji/commit/4603b22c6a261cc4ae5542882b2f91131874d786) 中的 `backend/services/intent_router.py`、`backend/services/model_manager.py` 與 `backend/utils/ai_config.py`。schema 的 token 長度，是從 `ALL_CHAT_TOOLS`（8,727 個字元）與 `SEARCH_TOOLS`（1,350 個字元）序列化後的 JSON 宣告計算得出。1,200 個工作階段的遙測資料擷取於 2026 年 9 月至 10 月之間。4.6% 的基準線，是在較早的單體式版本上，以 500 個合成測試查詢評估。1.0s 門檻則是依我們的行動 TTFT 預算，根據經驗設定。
