# qmd：追蹤本地混合搜尋管線，直到交接給代理人

**貢獻者：** [@wiasliaw](https://github.com/wiasliaw)

**來源類型：** 開源實作研究。

**證據依據：** 閱讀 qmd 某個固定 commit 的 [README][readme]、[`docs/SYNTAX.md`][syntax]，以及原始碼檔案 `src/store.ts`、`src/llm.ts`、`src/ast.ts`、`src/cli/qmd.ts`、`src/mcp/server.ts` 和 `src/index.ts`。沒有執行評估來測試 qmd 管線的各個階段。從程式碼推論的行為，列在「限制與未解問題」中。

**上游快照：** [qmd commit `86d2365`](https://github.com/tobi/qmd/tree/86d2365d17fc682e491c2c53d1e4a884aee8682a)（2026 年 10 月 14 日；`package.json` 標示版本 2.8.3）。README 和 SYNTAX 於 2026 年 11 月 2 日取用，原始碼於 2026 年 11 月 9 日取用。以下程式碼連結都指向這個 commit，讓文中描述的路徑保持固定。

**課程連結：** [第 3 講：四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)、[切塊](../lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found)、[上下文檢索](../lectures/03-rag-and-agents.md#give-isolated-chunks-enough-context)、[混合搜尋與重新排序](../lectures/03-rag-and-agents.md#hybrid-search-and-reranking)、[誰決定何時搜尋](../lectures/03-rag-and-agents.md#who-decides-when-to-search)，以及 [RAG 在哪裡失敗](../lectures/03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)；[第 4 講：MCP](../lectures/04-tool-use.md#mcp-host-client-server)。另請參閱[詞彙、密集與混合檢索](../concepts/lexical-dense-and-hybrid-retrieval.md)和[代理人式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)。

## 案例與背景

### 這個實作有助於回答的問題

qmd 是在使用者電腦上執行的 Markdown 檔案搜尋引擎。它的 [README][readme] 說它「很適合你的代理式流程」，並說 `--json` 和 `--files` 輸出格式是[「為代理式工作流程設計」][readme-agents]。給它一個問題，qmd 就會以代理人能讀的格式，回傳最相關的文件和段落。

第 3 講的[實務運作四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)把 RAG 系統分成擷取建檔（ingestion）、檢索（retrieval）、增強（augmentation）和生成（generation）。本筆記要問的是：qmd 實作了四個階段中的哪些、如何實作；qmd 在哪裡把結果交給代理人，代理人還要做什麼；以及哪些設定會改變管線的行為。

這個階段框架來自第 3 講筆記，qmd 的文件並沒有使用它。

### qmd 的邊界在哪裡

| 階段 | 由誰完成 | 發生什麼事 |
| --- | --- | --- |
| 擷取建檔 | qmd（`qmd update`、`qmd embed`） | 把每個檔案存進 SQLite、建立關鍵字索引、把檔案切成文件區塊，再為每個區塊產生嵌入。 |
| 檢索 | qmd（`qmd query`） | 改寫問題、執行關鍵字搜尋和向量搜尋、合併排名清單，再為前幾名候選重新排序。 |
| 增強 | 分工 | qmd 選擇回傳哪些結果、用什麼形式：完整文件或摘錄、Markdown 或 JSON，並附上使用者對路徑的描述。代理人再把它們放進提示詞。 |
| 生成 | 代理人 | qmd 不撰寫答案。它的生成式模型只為查詢擴展撰寫子查詢。README 的管線圖[止於「Final Results」][readme-fusion-diagram]。 |

```mermaid
flowchart LR
  subgraph IDX["擷取建檔：qmd update / qmd embed"]
    F["Markdown 檔案<br/>collection + glob"] --> I["1. 儲存<br/>標題、雜湊、docid"]
    I --> FTS[("documents_fts<br/>FTS5")]
    I --> C["2. 切塊<br/>≤900 tokens，15% 重疊<br/>斷點分數 x 距離衰減"]
    C --> E["3. 嵌入<br/>標題前綴 + 區塊文字"]
    E --> V[("sqlite-vec<br/>區塊向量")]
  end

  subgraph QRY["檢索：qmd query"]
    Q["問題"] --> X["4. 轉換<br/>擴展成 lex / vec / hyde<br/>或手寫的查詢文件"]
    X -- "lex + 原始問題" --> B["5. BM25 搜尋<br/>套用中繼資料篩選"]
    X -- "vec / hyde + 原始問題" --> S["5. 向量搜尋<br/>套用中繼資料篩選"]
    FTS -.-> B
    V -.-> S
    B --> R["6. RRF 融合<br/>k=60、權重、前段名次加分"]
    S --> R
    R --> RR["7. 重排序<br/>cross-encoder + 依名次混合"]
  end

  RR --> O["8. 交接<br/>--json / --files / --md --full<br/>get / multi-get、context、MCP"]

  subgraph AG["qmd 之外：代理人"]
    O --> P["增強：組出提示詞"] --> G["生成：撰寫答案"]
  end
```

## 做法與證據

### 閱讀了什麼

文件和程式碼不一致時，本筆記以程式碼為準，並在該項說法旁註明。以下是文中使用的詞彙：

| 詞彙 | 意義 |
| --- | --- |
| 文件區塊（chunk） | 切分文件後得到的一個片段。向量搜尋比較的就是文件區塊。 |
| 斷點（break point） | 文件區塊可以結束的位置，例如標題或空白行。每一種都有基礎分數。 |
| 查詢文件（query document） | 多行查詢，每一行以類型開頭（`lex`、`vec` 或 `hyde`）。 |
| HyDE（Hypothetical Document Embeddings） | 不用問題，而是用假設答案的嵌入來搜尋。 |
| 意圖（intent） | 用來消除問題歧義的背景文字。它本身不會用來搜尋。 |
| 依名次混合（position-aware blend） | qmd 對自己混合方式的稱呼：把融合後的名次與重排序器分數混在一起。 |

### 1. 擷取建檔：一個 SQLite 檔案

`qmd update` 讀取每個 collection（一個目錄加上一個 glob 模式），解析每個檔案的標題、為內容計算雜湊，再儲存文件。它會寫入[四種紀錄][tables]：

- `documents`：每個檔案一列，包含 collection、路徑、標題和內容雜湊。
- `content`：全文，以雜湊為鍵。
- `document_metadata`：選用的具型別中繼資料。
- `documents_fts`：關鍵字索引，是一張 SQLite FTS5 表格，有 [`filepath`、`title` 和 `body` 欄位][fts-ddl]。BM25 搜尋讀取這份索引。

簡短的文件 ID（docid）是[雜湊的前六個字元][docid]，不會另外儲存。切塊和嵌入是獨立的步驟，由 `qmd embed` 執行。

FTS5 的 `unicode61` 斷詞器不會把中文、日文或韓文（CJK）切成詞。因此 qmd 在建立索引前，會[在每個 CJK 字元之間加上空格][cjk]，讓每個字元成為一個 token。

文件可以在 frontmatter 的 `qmd.metadata` 區塊宣告具型別的中繼資料。[中繼資料無效][readme-metadata]的文件仍會建立索引，但帶有中繼資料篩選的搜尋會排除它，直到修正為止。BM25 查詢是用 [`extraction_error IS NULL` 條件][search-fts]做到這一點。

所有內容都存在一個 SQLite 檔案中：預設是 `~/.cache/qmd/index.sqlite`，執行 `qmd init` 後則是在專案內的 `.qmd/`。除了上述表格，`content_vectors` 會記錄每個文件區塊的位置（雜湊、序號、起始位置）、嵌入模型，以及一個嵌入指紋。這個指紋是[由模型名稱、提示詞格式、區塊大小和重疊量計算出的雜湊][fingerprint]。向量本身存在 sqlite-vec 表格中。`llm_cache` 則快取查詢擴展和重排序的模型輸出。

設定檔 `index.yml` 列出要建立索引的目錄和要使用的模型。根據 [README][readme-config]，編輯它不會重建索引。改了索引範圍後，要執行 `qmd update`；換了嵌入模型後，要執行 `qmd embed`。

### 2. 切塊：有分數的斷點

`qmd embed` 把每份文件切成[最多 900 token 的文件區塊，重疊設為 15%（135 token）][chunk-constants]。每個區塊都會記錄內容雜湊、在文件中的序號（從 0 開始），以及起始字元位置。

qmd 為 Markdown 的斷點評分，並在接近目標長度的地方選最好的斷點切開，讓同一節、同一段或同一個程式碼區塊盡量留在同一個文件區塊裡。[基礎分數][break-patterns]隨結構層級提高：

| 斷點 | 基礎分數 |
| --- | --- |
| `#` 標題 | 100 |
| `##` 標題 | 90 |
| `###` 標題、程式碼圍欄邊界 | 80 |
| `####` 標題 | 70 |
| `#####` 標題、水平分隔線 | 60 |
| `######` 標題 | 50 |
| 空白行（段落邊界） | 20 |
| 清單項目 | 5 |
| 換行 | 1 |

[嵌入路徑][token-chunking]分成兩個階段。第一階段依字元位置選擇邊界。它以每個 token 約 3 個字元，把 token 設定換算成字元，得到 2,700 字元的上限、405 字元的重疊，以及 600 字元的視窗：

1. 掃描文件，記錄每個斷點及其基礎分數。
2. 目前的區塊接近 2,700 字元時，在目標位置之前的 600 個字元（即視窗）中尋找斷點。
3. 依斷點與目標的距離折減分數：`finalScore = baseScore × (1 - (distance / window)² × 0.7)`，其中 distance 和 window 都以字元計算。
4. [在最終分數最高的斷點切開][best-cutoff]。

距離取平方，使得附近的斷點只會稍微被折減。在視窗最遠端，乘數是 0.3。往回 600 個字元的 `#` 標題（約 30 分）仍勝過目標位置的換行（1 分），而較近的標題也會勝過較遠的標題。

程式碼圍欄內的斷點會跳過，所以程式碼通常不會被切開。如果視窗內沒有可用的斷點，qmd 會[在目標位置切開][chunk-loop]。README 說，過大的程式碼區塊會[「盡可能保持完整」][readme-chunking]。但在程式碼中，如果視窗內所有斷點都落在圍欄裡，切點就會是目標位置，也就是在程式碼區塊內部。

第二階段用嵌入模型的斷詞器（tokenizer）檢查每個區塊。最多 900 token 的區塊會保留。更長的區塊會再切一次，上限依該區塊自己的字元與 token 比例計算，而且只使用正規表示式斷點，直到每一段都符合大小。仍然切不開的區塊會對半切，最後的手段則是截斷到 900 token。因此 900 token 是上限，重疊和視窗也不一定剛好是 135 和 200 token。程式碼註解估計，一般文字每個 token 約 4 個字元，程式碼約 2 個：2,700 字元的一般文字大約是 675 token，同樣長度的程式碼則會超過上限，需要再切一次。

```mermaid
flowchart LR
  A["掃描文件<br/>記錄斷點與基礎分數"] --> B["從上次切點計算字元<br/>每個 token 約 3 個"]
  B --> C{"接近 2,700 字元？"}
  C -->|"否"| B
  C -->|"是"| D["取目標前 600 字元的視窗<br/>跳過程式碼圍欄內的斷點"]
  D --> E["為每個斷點評分<br/>baseScore × (1 − (d/600)² × 0.7)"]
  E --> F["在最終分數最高處切開"]
  F --> G{"還有文字？"}
  G -->|"是"| B
  G -->|"否"| T["計算每個區塊的 token"]
  T --> K{"超過 900 tokens？"}
  K -->|"是"| RS["依該區塊自己的<br/>字元/token 比例再切"]
  RS --> T
  K -->|"否"| H["儲存每個區塊的 hash / seq / pos"]
```

對程式碼檔案，`--chunk-strategy auto` 會加入程式碼解析器 tree-sitter 找到的語法邊界，例如類別、函式和匯入，並[把它們與正規表示式的分數合併][ast-scores]。README 列出 `.ts`、`.tsx`、`.js`、`.jsx`、`.py`、`.go` 和 `.rs`；[副檔名對照表][ast-extensions]也接受 `.mts`、`.cts`、`.mjs` 和 `.cjs`。Markdown 一律使用預設的 `regex` 策略。

### 3. 嵌入：每個文件區塊都加上標題前綴

`qmd embed` 把每個文件區塊轉成向量，也就是一串數字，意義相近的文字在其中距離也相近。因此向量搜尋能找到用字不同、意思相同的段落。

產生嵌入之前，qmd 會以 `title: {title} | text: {content}` 的形式[在前面加上文件標題][embed-format]，讓每個區塊的向量都帶有文件標題。查詢時，問題會用同一個模型，以 `task: search result | query: {query}` 的形式產生嵌入。這些是預設模型 EmbeddingGemma 的格式。如果設定的是 Qwen3-Embedding 模型，qmd 會自動切換：文件變成 `{title}\n{content}`，查詢則加上指令前綴。

[預設嵌入模型][default-models]是 `embeddinggemma-300M-Q8_0`，根據 [README 的模型表][readme-models]約 300MB。它會在第一次使用時從 HuggingFace 下載，並在本地執行。README 建議多語言的 collection（包括 CJK 文字）使用 Qwen3-Embedding-0.6B。更換嵌入模型後，每份文件都要重新產生嵌入，因為不同模型的向量無法互相比較。

### 4. 查詢轉換：有類型的子查詢

`qmd query` 會先把問題轉成有類型的子查詢，再進行搜尋。每種類型會送往一種搜尋：

| 類型 | 搜尋 | 用途 |
| --- | --- | --- |
| `lex` | 關鍵字搜尋（BM25） | 比對完全相同的字詞。 |
| `vec` | 向量搜尋 | 找出意義相近的段落。 |
| `hyde` | 向量搜尋 | 用假設的答案與文件比較。 |

子查詢可以來自 qmd 的擴展模型，也可以來自使用者，但同一個查詢不能混用兩者。沒有類型前綴的單行文字，或以 `expand:` 開頭的文字，會送到擴展模型，由它寫出 `lex`、`vec` 和 `hyde` 子查詢。

擴展模型是 `qmd-query-expansion-1.7B-q4_k_m`，約 1.1GB，針對這項任務微調過。如果原始問題的 BM25 結果已經很明確，qmd 就會[略過擴展][strong-signal-check]，條件是：最高分至少 0.85、比第二名至少高 0.15，而且沒有提供意圖。只有在查詢的 collection 範圍內、並符合中繼資料篩選的文件，才會納入這項檢查。如果模型輸出中沒有可用的行，或模型呼叫失敗，qmd 會[退回][expansion-fallback]使用原始問題本身建立的子查詢。

使用者也可以撰寫查詢文件，跳過擴展模型，每行寫一個有類型的子查詢：

```
lex: rate limiter algorithm
vec: how does rate limiting work in the API
hyde: The API implements rate limiting using a token bucket algorithm...
```

[SYNTAX.md][syntax] 說明了 `lex` 的前綴、精確片語和排除語法，並要求 `hyde` 行以預期答案的寫法撰寫，長度為 50–100 個字。

查詢文件可以包含一行 `intent:`，說明問題在談什麼，但至少要搭配一行有類型的查詢。CLI 的 `--intent` 旗標和 MCP 的 `intent` 參數效果相同。在 [SYNTAX 的例子][syntax-intent]中，查詢「performance」加上意圖「web page load times」，應該會把網頁效能的內容排在前面。意圖會影響重排序、文件區塊的選擇和摘錄。它[不會送到擴展模型][expand-query]；[SDK 中的棄用說明][expand-intent-deprecated]指出，先前意圖文字會被原封不動地重現為子查詢。SYNTAX.md 仍說意圖會「引導查詢擴展」。在程式碼中，意圖只會間接影響擴展：帶有意圖的查詢永遠不會走強訊號捷徑，所以一定會執行擴展。

自動擴展時，每個 `lex` 子查詢產生一份 BM25 清單，每個 `vec` 或 `hyde` 子查詢產生一份向量清單。原始問題則兩種搜尋都做，而且融合時[它的兩份清單都有雙倍權重][hybrid-weights]。擴展產生的清單維持權重 1。

查詢文件的加權方式不同。qmd 先執行所有 `lex` 行，再執行 `vec` 和 `hyde` 行，並丟掉沒有結果的清單。[剩下的第一份清單得到雙倍權重][structured-weights]，通常就是第一個 `lex` 行的清單。

透過 MCP 時，[`query` 工具][mcp-query-schema]接受純文字的 `query`，由伺服器擴展；或接受 `searches` 陣列，內含 1–10 個有類型的子查詢。HTTP 的 `/query` 端點則[必須提供 `searches`][mcp-http-query]。兩種 `searches` 途徑都採用查詢文件的流程和加權方式。工具描述和 [README 的 MCP 表格][readme-mcp-params]說「First gets 2x weight」（第一個得到 2 倍權重）。但在程式碼中，雙倍權重會給依照先 `lex`、後 `vec`／`hyde` 的順序，第一個有搜尋結果的子查詢。列在最前面的 `vec` 項目，在沒有任何 `lex` 項目回傳結果時會保有雙倍權重；如果後面的 `lex` 項目有結果，就會失去它。

### 5. 檢索：BM25 與向量搜尋

每個子查詢透過一種搜尋，產生一份排名清單。自動擴展時，原始問題會產生兩份。`qmd query` 中的每次搜尋都要求 [20 筆結果][hybrid-query]。qmd 也提供只做單一搜尋的命令：`qmd search` 只執行 BM25；`qmd vsearch` 只執行向量搜尋，仍會做查詢擴展，但只保留 `vec` 和 `hyde` 子查詢。

兩種搜尋都可以套用以 frontmatter 為依據的中繼資料篩選。每筆結果都會符合篩選條件，而且篩選發生在融合和重排序之前。條件嚴格時，回傳的結果可能少於要求的數量。

BM25 搜尋讀取 `documents_fts`。一個詞在文件中越常出現、在整個 collection 中越少見，分數就越高，並依文件長度調整。qmd [為三個欄位加權][search-fts]：標題 4、路徑 1.5、內文 1，所以標題中的相符影響最大。FTS5 回傳負的 BM25 值，qmd 取絕對值 `|x|`，再轉換成 `|x| / (1 + |x|)`，也就是從 0 到 1（不含 1）的分數，越高越好。`lex` 的前綴、片語和排除語法只在這裡有效。查詢中的 CJK 詞會變成對建立索引時產生的字元 token 所做的精確片語比對。有篩選條件時，會先對完整的相符集合做篩選，再取前幾名。

向量搜尋用[精確的 top-k 餘弦掃描][knn-filter]，把查詢向量和每個區塊向量比較。中繼資料篩選在掃描過程中套用，所以即使篩選條件很嚴，仍能從符合條件的列中取得完整的 top-k。[結果會收斂][search-vec]成每份文件一筆，取距離最近的區塊，分數為 `1 - distance`，也就是餘弦相似度。`hyde` 子查詢也以同樣方式產生嵌入並比較。

### 6. 融合：RRF、清單權重與前段名次加分

qmd 用[倒數排名融合（reciprocal rank fusion，RRF）][rrf]合併排名清單，只用到每份文件在各清單中的名次：

1. 文件在某份清單中的名次為 rank 時，得分是 `weight / (60 + rank)`：第一名是 1/61，第二名是 1/62，依此類推。自動擴展時，原始問題的兩份清單權重為 2，其他為 1。
2. 把文件在所有清單中的分數相加。清單中沒有該文件，則貢獻 0。
3. 每份文件再依它在任一清單中的最佳名次，得到前段名次加分：第一名 +0.05，第二或第三名 +0.02。

以下是自動擴展時三份文件的假設例子：

| 文件 | 出現在哪裡 | 總和 | 最佳名次 | 加分 | 合計 |
| --- | --- | --- | --- | --- | --- |
| A | 原始問題的 BM25 清單第 1 名（權重 2） | 2/61 ≈ 0.0328 | 1 | +0.05 | 0.0828 |
| B | 原始問題的向量清單第 2 名（權重 2），一份 `lex` 清單第 4 名（權重 1） | 2/62 + 1/64 ≈ 0.0479 | 2 | +0.02 | 0.0679 |
| C | 四份清單的第 5 名（兩份權重 2，兩份權重 1） | 2/65 × 2 + 1/65 × 2 ≈ 0.0923 | 5 | 0 | 0.0923 |

加分讓 A 超過 B，但出現在許多清單中的 C 仍排第一。

[README 說明][readme-fusion]了雙倍權重和加分的理由：「如果擴展後的查詢沒有相符，單純的 RRF 可能會稀釋精確相符的結果。前段名次加分能保住在原始查詢中得分 #1 的文件。」權重為 1 時，只在一份清單排第一的文件得分是 1/61 ≈ 0.016，而在兩份清單排第五的文件得分是 2/65 ≈ 0.031。

融合後的清單會排序，前 40 名送去重排序。預設值由 [`RERANK_CANDIDATE_LIMIT`][strong-signal] 設定，可用 `--candidate-limit` 覆寫。README 的[融合步驟][readme-fusion]和這個 commit 的程式碼有三處不同：README 說會產生一個原始問題的 LLM 變體、每個查詢都搜尋兩種索引，以及把 30 個候選送去重排序。

`qmd query --explain` 會印出每筆結果的評分過程：後端分數、RRF 名次、權重、加分，以及每份清單的貢獻。在 [README 的例子][readme-explain]中，原始問題的 BM25 清單以權重 2 把某份文件排在第一，貢獻 2/61 ≈ 0.0328。該文件的 RRF 基礎分數是 0.123，加上 0.05 後為 0.173。

### 7. 重排序與分數混合

重排序器是 `qwen3-reranker-0.6b-q8_0`（約 640MB），屬於 cross-encoder。它同時讀取問題和一個候選，輸出相關性分數。它不會讀整份文件。對 40 個候選中的每一個，qmd 會[在查詢時重新切塊，並選出一個文件區塊][chunk-select]：含有最多問題詞的那一個。問題詞是以空白切開問題，並保留超過兩個字元的詞。意圖詞以[一半的權重][intent-weights]計算。如果沒有任何區塊含有問題詞，就用第一個區塊。只有這個區塊會送到重排序器；如果有提供意圖，會加在問題前面。

重排序器的分數會[快取在 `llm_cache`][rerank-cache]，鍵由重排序查詢（意圖加問題）、模型名稱和區塊文字組成。如果 qmd 無法建立重排序 context，每個候選都會[得到 0.5][rerank-fallback]，並在內部標記為 `fallback` 結果。快取程式碼不會檢查這個標記，所以 0.5 會以和真實分數相同的鍵寫入快取。依程式碼來看，等重排序器恢復後，如果再次查詢時的重排序查詢、模型和區塊都相同，就會讀到快取的 0.5，而不會呼叫模型。這一點沒有實際重現過。

最終分數[混合兩種分數][blend]。名次分數是融合清單中的 `1 / rank`：第一名是 1，第二名 0.5，第十名 0.1。另一個則是重排序器的分數。混合比例取決於融合後的名次：

| 融合後名次 | 名次分數的權重 | 重排序器的權重 |
| --- | --- | --- |
| 1–3 | 75% | 25% |
| 4–10 | 60% | 40% |
| 11 名以後 | 40% | 60% |

README 說，依名次混合可以[「避免重排序器毀掉高信心的檢索結果」][readme-fusion]。在它的 `--explain` 例子中，融合後第一名的最後得分是 0.89 = 0.75 × 1 + 0.25 × 重排序器分數，可見重排序器給了約 0.56。

重排序器分數在 0 到 1 之間時，融合後的第一名得分一定至少是 0.75 × 1 = 0.75。其他名次最高只有約 0.636，出現在第 11 名（0.4 × 1/11 + 0.6 × 1）。重排序會改變第 2 名以後的順序，但永遠不會動到第一名。README 的[分數對照表][readme-scores]把 0.8–1.0 解讀為「高度相關」，但即使重排序器給 0 分，融合後的第一名也有 0.75。

`--no-rerank` 會略過重排序器，以 `1 / rank` 為每個候選評分，在 CPU 上比較快。MCP 的 `query` 工具有 `rerank` 參數，預設為 true。

```mermaid
flowchart LR
  L1["原始問題的 BM25 清單"] --> RRF
  L2["原始問題的向量清單"] --> RRF
  L3["擴展子查詢的清單"] --> RRF
  RRF["RRF 融合<br/>weight / (60 + rank)<br/>原始問題的清單 ×2"] --> BON["前段名次加分<br/>最佳名次 1：+0.05<br/>最佳名次 2–3：+0.02"]
  BON --> TOP["前 40 名<br/>--candidate-limit"]
  TOP --> CH["每個候選一個區塊<br/>問題詞最多者"]
  CH --> RER["Cross-encoder 重排序<br/>Qwen3-Reranker-0.6B"]
  RER --> BL{"依融合後名次混合"}
  BL -->|"1–3"| M1["75% 名次 + 25% 重排序器"]
  BL -->|"4–10"| M2["60% 名次 + 40% 重排序器"]
  BL -->|"11+"| M3["40% 名次 + 60% 重排序器"]
  M1 --> OUT["最終順序"]
  M2 --> OUT
  M3 --> OUT
  TOP -.->|"--no-rerank"| OUT
```

### 8. 交接給代理人

qmd 決定回傳什麼、用什麼形式。代理人則組出提示詞並撰寫答案。

[README][readme-agents] 把 `--json`（結構化結果）和 `--files`（相關檔案清單）列為適合代理人的格式。`--full` 會回傳整份文件，而不是摘錄。JSON 結果包含路徑、docid、標題、context、分數，以及完整內文或相符處附近的摘錄。

context 是使用者用 `qmd context add` 附加到路徑上的描述，例如 `qmd context add qmd://notes "Personal notes and ideas"`。README 稱 context 是[「QMD 的關鍵功能」][readme-context]，因為它能幫助 LLM 判斷文件的用途。[把 context 附加到搜尋結果的程式碼][context-for-file]，會把全域 context 和每個相符的路徑前綴，從一般到具體串接起來。context 只在組裝結果時加入，擴展、搜尋和重排序都不會用到。

要閱讀全文時，代理人可以用 `qmd get` 依路徑或 docid 取得一份文件，也可以指定行號範圍；或用 `qmd multi-get` 搭配 glob 或以逗號分隔的清單。除非用 `--max-bytes` 提高上限，否則 `multi-get` 會[略過超過 64KB 的檔案][multi-get]。MCP 伺服器以工具形式提供相同的操作：`query`、`get`、`multi_get`、`status` 和 `metadata`。

## 經驗與取捨

### 融合權重、加分與混合

RRF 避開了直接比較 BM25 分數和餘弦相似度的問題。但單純的 RRF 偏好出現在許多清單中的文件，而查詢擴展會產生許多清單。qmd 用原始問題清單的雙倍權重和前段名次加分來抵銷這種偏好。融合例子中的文件 C，說明了這種保護能做到什麼程度。這兩個常數的作用都是相對於 `k = 60`，所以改變 `k` 或擴展清單的數量，就會改變保護的力道。

接著，混合步驟會完全保護融合後的第一名，如第 7 節的計算所示。如果代理人根據 `minScore` 停止，或把 0.8 解讀為「高度相關」，即使 collection 根本無法回答某個問題，它也可能接受排名第一的結果。

### 重排序器看到什麼

為了壓低 cross-encoder 的成本，qmd 只取 40 個候選，每個只用一個區塊，並依字面詞彙的重疊來選區塊，而不是用模型選。[選擇區塊的程式碼][chunk-select]中的註解說，重排序完整內文是「促成這次重構的關鍵效能教訓」。重排序器只評判它收到的區塊。如果答案在同一份文件的另一個區塊裡，重排序器評分的就是錯誤的文字。

### 快取的退回分數

退回分數 0.5 看起來像真實分數，也會進入同一個快取。因此，重排序器的暫時失敗可能持續影響後來的結果，而且不會有錯誤訊息。

## 課程連結

以下連結是貢獻者的解讀，不是課程或 qmd 的主張。

### 第 3 講：索引與排名

qmd 的切塊器使用了[課堂切塊表格](../lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found)中的兩種策略：依結構切分，以及讓相鄰區塊重疊。它的 900 token 上限大於投影片示例的 100–500 token 範圍，而課堂只把那個範圍當成例子。它的重疊設為 15%，落在投影片的 10–20% 之內，不過 qmd 是以字元估算。標題前綴和[上下文檢索](../lectures/03-rag-and-agents.md#give-isolated-chunks-enough-context)相似，都是在產生嵌入前加入識別文字，但沒有 LLM 撰寫描述：qmd 只加上標題，而 BM25 早已把標題當成獨立加權的欄位來建立索引。光靠標題能不能得到投影片量測到的部分增益，尚未測試。

在排名方面，qmd 實作了[混合搜尋投影片](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=49)的 RRF 公式 `1 / (60 + rank)`，並加入投影片沒有提到的清單權重和前段名次加分。它的重排序器符合 [cross-encoder 的取捨](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=50)：同時讀取問題和段落，而且只用於簡短的候選清單。依名次混合則是 qmd 自己的設計。

### 第 3 講：qmd 留給代理人的工作

[四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)提醒，增強階段「很容易被忽略：即使找到正確的段落，如果沒有放進生成器的上下文，或失去了來源資訊，也沒有幫助」。qmd 做了一半的增強工作：選擇摘錄或完整文件，並附上路徑、docid 和 context。哪些內容要進入提示詞，則由代理人決定。

[代理式 RAG](../lectures/03-rag-and-agents.md#who-decides-when-to-search) 列出三項決定：要不要檢索、送出什麼查詢，以及結果夠不夠好。qmd 把第一項留給代理人。第二項，在使用一般 `query` 時由 qmd 的擴展模型決定，使用 `searches` 時則由代理人決定。至於第三項，因為有 0.75 的下限，qmd 的分數無法決定結果夠不夠好。[第 5 部分的知識缺口案例](../lectures/03-rag-and-agents.md#what-the-categories-change-in-an-investigation)也說了同樣的事：「排名高，只表示『在這些候選中最好』。」[代理式檢索與停止的概念頁](../concepts/agentic-retrieval-and-stopping.md)說明了這項停止決策。第 5 部分的索引過期失敗在這裡也適用：編輯 `index.yml` 之後，要等執行 `qmd update` 或 `qmd embed` 才會有任何改變。

### 第 4 講：MCP 工具描述

MCP 用戶端透過 [`tools/list`](../lectures/04-tool-use.md#mcp-host-client-server) 讀取每個工具的描述。qmd 的 `query` 描述說「First gets 2x weight」，但實際上會先執行 `lex` 項目。如果代理人把最重要的 `vec` 子查詢放在最前面，後面接著一個有回傳結果的 `lex` 子查詢，雙倍權重反而會給 `lex` 清單。

## 限制與未解問題

### 範圍

這是對一個上游 commit 的閱讀。沒有評估逐一測試 qmd 的各個階段，所以各階段的召回率、延遲和答案品質都沒有量測。模型大小和分數對照表來自 README。有三種行為是從程式碼推論而來，沒有重現過：快取的退回分數、在過大程式碼區塊內切開，以及問題中沒有空格時的區塊選擇。摘錄的產生方式、中繼資料篩選語法、嵌入指紋改變時 qmd 的反應，以及個別 collection 的更新命令，都沒有追蹤。

### 未解問題

- BM25 會把 CJK 詞轉成精確的字元片語，而區塊選擇會以空白切開問題，所以沒有空格的中文問題，在這兩處都是一個很長的詞。這樣一來，BM25 會不會漏掉換句話說的中文問題？重排序器是否通常只會拿到第一個區塊？Qwen3-Embedding 能改變多少？
- 如果文件標題沒什麼資訊，標題前綴是有幫助，還是增加雜訊？
- 根據 `minScore` 停止的代理人，會不會因為 0.75 的下限，而在無法回答的問題上接受結果？
- 重排序器真的失敗後，快取的 0.5 會不會出現？後來的 qmd 版本會不會標記或略過它？

[readme]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md
[readme-context]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L45
[readme-agents]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L74-L87
[readme-mcp-params]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L186-L195
[readme-fusion]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L543-L558
[readme-scores]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L560-L567
[readme-models]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L580-L590
[readme-config]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L778-L794
[readme-metadata]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L940-L960
[readme-explain]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1261-L1291
[readme-chunking]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1471-L1513
[readme-fusion-diagram]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1514-L1551
[syntax]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/docs/SYNTAX.md
[syntax-intent]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/docs/SYNTAX.md#L105-L119
[chunk-constants]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L164-L173
[fingerprint]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L175-L184
[break-patterns]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L216-L235
[best-cutoff]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L300-L349
[token-chunking]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L3833-L3936
[chunk-loop]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L418-L470
[strong-signal]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L476-L482
[cjk]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L922-L950
[fts-ddl]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L1076-L1081
[tables]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L1255-L1310
[docid]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L2724-L2729
[context-for-file]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4142-L4222
[search-fts]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4710-L4800
[knn-filter]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4842-L4873
[search-vec]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4976-L5040
[expand-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5264-L5270
[rerank-cache]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5319-L5364
[rrf]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5371-L5413
[intent-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6024-L6028
[hybrid-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6247-L6249
[hybrid-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6251-L6403
[strong-signal-check]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6283-L6306
[chunk-select]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6406-L6431
[blend]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6496-L6512
[structured-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6726-L6789
[ast-extensions]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/ast.ts#L36-L48
[ast-scores]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/ast.ts#L153-L172
[embed-format]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L86-L121
[default-models]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L280-L285
[expansion-fallback]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L1706-L1721
[rerank-fallback]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L1733-L1748
[expand-intent-deprecated]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/index.ts#L267-L277
[mcp-query-schema]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/mcp/server.ts#L396-L430
[mcp-http-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/mcp/server.ts#L1191-L1215
[multi-get]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/cli/qmd.ts#L1389-L1485
