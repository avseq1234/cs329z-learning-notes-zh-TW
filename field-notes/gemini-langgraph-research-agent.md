# Gemini LangGraph 快速入門：追蹤一個研究迴圈

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 開源實作研究，不是個人部署經驗。

**證據依據：** 檢視固定版本的後端原始碼。逐步追蹤與評估案例都是說明用或提議性質；撰寫本筆記時沒有執行該應用程式。

**上游快照：** [Gemini Fullstack LangGraph Quickstart commit `e34e569`](https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/tree/e34e569de465340e42f36cd3cab4fac0c3ce7036)（2026 年 10 月 10 日存取）。以下程式碼連結都使用這個 commit，讓所描述的路徑保持固定。

**課程連結：** [第 5 講：LangGraph 的狀態、節點與邊](../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)，尤其是[代理人迴圈的邊如何決定](../lectures/05-frameworks-and-orchestration.md#an-agent-loop-uses-a-different-edge-decision)。另見[工作流程與代理人](../concepts/workflows-vs-agents.md)與[代理人式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)。

## 案例與背景

### 這個實作有助於回答的問題

在反覆進行的研究代理人中，由誰決定是否再搜尋一次？又是什麼防止迴圈無限執行？這個[後端圖][graph]提供了一個精簡的例子：在程式碼定義的路徑中，嵌入模型的判斷。它與第 5 講討論的行事曆及警示工作流程是不同的例子，也不是課程使用的系統。

## 做法與證據

<a id="what-the-code-does"></a>

### 程式碼做了什麼

[狀態定義][state]攜帶訊息、搜尋查詢、研究結果、來源，以及研究迴圈計數。查詢與結果等清單欄位使用 reducer，把平行搜尋分支的更新合併。圖依循以下路徑：

| 階段 | 從固定版本原始碼觀察到的內容 | 決策由誰負責 |
| --- | --- | --- |
| `generate_query` | 模型依使用者的問題，用[查詢 schema][schemas] 產生結構化的初始查詢清單。提示詞允許數量少於設定的上限。 | 模型選擇查詢文字；程式碼選擇這是第一個節點。 |
| `continue_to_web_research` | 程式碼為每個查詢建立一個 `Send`，展開到 `web_research`。 | 程式碼派送各分支。 |
| `web_research` | Gemini 使用其 Google Search 工具；節點把文字與引用來源收集到狀態中。 | 程式碼為每個查詢呼叫具搜尋功能的模型。 |
| `reflection` | 模型傳回結構化的 `is_sufficient`、`knowledge_gap` 與 `follow_up_queries`；節點每輪反思把 `research_loop_count` 加一，而不是每個搜尋查詢加一。 | 模型判斷證據是否充足，並建議新查詢。 |
| `evaluate_research` | 如果 `is_sufficient` 為 true，**或**迴圈計數已達 `max_research_loops`，程式碼就轉到 `finalize_answer`；否則用 `Send` 派送後續查詢。 | 程式碼負責分支與迴圈的硬性上限；分支的其中一項輸入是模型的判斷。 |
| `finalize_answer` | 模型把收集到的結果綜合成答案；程式碼把簡短的引用 URL 換回原始 URL。 | 模型在程式碼定義的最後步驟中撰寫答案。 |

[圖的接線][graph]固定了 `START -> generate_query -> web_research -> reflection`，再由條件邊回到研究或前往收尾，最後到 `END`。[設定][configuration]把 `max_research_loops` 預設為 2。上限會限制迭代次數，但到達上限，並不代表證據充足或答案正確。

```mermaid
flowchart TD
  Q["使用者問題"] --> G["產生初始查詢：模型"]
  G --> W["展開網路搜尋：程式碼"]
  W --> S["收集摘要與來源"]
  S --> R["反思是否充足與缺口：模型"]
  R --> D{"已充足，或達到迴圈上限？"}
  D -- 是 --> A["完成答案並還原來源 URL"]
  D -- 否 --> W
```

這張圖顯示主要路徑。初始展開可以有多個平行搜尋；之後每次展開則使用模型提出的後續查詢。[設定][configuration]預設最多三個初始查詢，但[提示詞][prompts]要求模型只使用所需的數量。

<a id="worked-example-an-unanswered-comparison"></a>

### 完整範例：沒有得到回答的比較

這是說明用的追蹤，不是快速入門專案的實際執行。假設使用者詢問，某個虛構專案的支援政策從 2024 年到 2025 年有何改變。初始搜尋找到 2024 年的政策，但沒有可靠的 2025 年政策。

| 輪次 | 反思後的示意狀態 | 程式碼定義的下一步 |
| --- | --- | --- |
| 1 | `is_sufficient=false`；`knowledge_gap="2025 policy missing"`；一個後續查詢；`research_loop_count=1` | 把後續查詢派送到 `web_research`。 |
| 2 | 新摘要仍缺少 2025 年政策；`is_sufficient=false`；`research_loop_count=2` | 因為已達預設的迴圈上限，轉到 `finalize_answer`。 |

即使證據仍不充足，第二輪的路徑還是遵守了圖的停止規則。可靠的最終答案應該保留這項不確定性，但光靠路徑並不會強制做到。[收尾程式碼][graph]要求模型根據收集到的摘要回答，再把引用的短 URL 換成所收集來源的原始 URL。這項 URL 替換，並不檢查每項主張是否有其引用支持。

## 經驗與取捨

### 如何評估一項改動

要做受控的路由測試，就提供已知的搜尋摘要與反思輸出，再記錄選擇了哪條邊。把這些測試，與檢查答案品質及引用支持度的即時搜尋測試分開：

| 要測試的情況 | 預期行為或問題 |
| --- | --- |
| 第一次反思說 `is_sufficient=true` | 圖是否直接收尾，沒有多做一次不必要的搜尋？答案是否真的有支持，還是模型太早停止？ |
| 第一次反思說 `false`，並提供後續查詢 | 那些查詢是否派送出去？是否針對所述的 `knowledge_gap`？ |
| 在預設上限下，第二次反思仍說 `false` | 圖是否照程式碼收尾？答案是否承認缺少證據？ |
| 反思說 `false`，但沒有提供後續查詢 | 空的展開會發生什麼？固定版本的程式碼在這裡沒有明確的恢復分支；這項行為需要測試。 |
| 答案引用了收集到的來源 | 短 URL 是否還原成原始 URL？來源是否真的支持所引用的主張？ |

為每個案例記錄初始查詢、每則搜尋摘要與來源、反思欄位、迴圈計數、選擇的邊，以及最終引用。只看最終答案，會掩蓋過早停止或沒有幫助的搜尋迴圈。[引用輔助函式][utils]會把來源標記插入搜尋摘要；最後的節點只還原答案用到的 URL，所以引用格式與證據支持需要分別檢查。

## 課程連結

### 與第 5 講的連結

課堂的行事曆圖用 Python 檢查必要欄位，再依循固定分支。在這裡，模型的 `is_sufficient` 結果會影響條件邊，而可用路徑、展開方式與停止上限仍由 Python 定義。這樣描述控制邊界，比把整張圖稱為「模型控制」或「確定性」更精確。

它也與[警示調查的實務筆記](alert-investigation.md)形成對比。那個系統以程式把已知警示對應到技能，驗證提議的參數，並在執行會改變系統的動作前暫停，等待人工核准。快速入門專案的後端研究圖沒有類似的核准節點，看得到的工具活動只有網路研究。兩者的任務與風險邊界不同，所以這是在比較控制方式的選擇，不是建議把其中一種政策照搬到另一個系統。

## 限制與未解問題

### 範圍

本筆記追蹤的是固定版本的後端原始碼。我們沒有執行應用程式、量測答案品質，也沒有驗證它在所有搜尋回應下的行為。上述評估案例是提案，不是報告的結果。本筆記並未主張該快速入門專案實作了人工核准、正式環境等級的引用驗證，或課堂的行事曆工作流程。

[graph]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/graph.py
[state]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/state.py
[configuration]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/configuration.py
[schemas]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/tools_and_schemas.py
[prompts]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/prompts.py
[utils]: https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart/blob/e34e569de465340e42f36cd3cab4fac0c3ce7036/backend/src/agent/utils.py
