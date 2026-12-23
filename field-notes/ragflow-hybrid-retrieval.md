# RAGFlow：追蹤混合檢索

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 開源實作研究，不是個人部署經驗。

**證據依據：** 檢視固定版本的原始碼與檢索測試文件。操作範例與評估案例都是提案；撰寫本筆記時沒有執行 RAGFlow。

**上游快照：** [RAGFlow commit `2400ca8`](https://github.com/infiniflow/ragflow/tree/2400ca8eb51432b1d304266d0de9ca232d9b53fa)（2026 年 10 月 3 日）。以下程式碼連結都使用這個 commit，避免所描述的路徑在不知不覺中改變。

**課程連結：** [第 3 講：索引](../lectures/03-rag-and-agents.md#part-2-indexing---what-can-the-retriever-search-pdf-pages-23-38)、[檢索與評估](../lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54)，以及 [RAG 在哪裡失敗](../lectures/03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)。另請參考[詞彙、密集與混合檢索](../concepts/lexical-dense-and-hybrid-retrieval.md)。

## 案例與背景

### 這份實作有助於回答的問題

知識庫中可能有精確的識別碼，也可能用不同的字詞描述同一個問題。檢索器如何把正確的文件區塊（chunk）放進候選集合？我們又如何判斷，糟糕的答案是從檢索開始出錯，還是從模型讀取結果時開始？

RAGFlow 的 [RAG 概覽][rag-overview]描述了關鍵字（BM25）與向量的混合檢索。它的[檢索測試指南][retrieval-testing]建議，在對聊天模型除錯之前，先檢查回傳的區塊。這是實務上有用的區分：生成器無法引用從未收到的證據，但找到相關區塊，也不保證答案會正確使用它。

## 做法與證據

<a id="what-the-code-does"></a>

### 程式碼做了什麼

以下追蹤固定版本 Go 實作中的一般搜尋路徑；引擎與設定的選擇可能改變細節。

| 階段 | 從固定版本原始碼觀察到的內容 |
| --- | --- |
| 範圍 | [Search][search] 套用資料集與請求篩選條件，包括可用性篩選。中繼資料篩選可能在考量相關性之前，就把某個區塊移除。 |
| 候選檢索 | 有嵌入模型時，[Search][search] 會建立文字比對運算式、為問題產生嵌入以做密集比對，再把兩者連同融合運算式送到文件引擎。它也可以只做關鍵字搜尋或只做向量搜尋。 |
| 空結果處理 | [Search][search] 可能以較寬鬆的比對，或只用密集檢索的後備方式重試。重試會改變納入考量的證據；評估失敗的查詢時，值得把這一點記錄下來。 |
| 最終排序 | [Retrieval][retrieval] 蒐集候選、呼叫 [scoreSearchResult][scoring]、依分數排序、套用門檻，並回傳一頁區塊。設定了重排序模型時，會走與預設不同的評分路徑。 |

檢索測試的主要路徑如下；選用的重試與依設定而定的分支，請見上表：

```mermaid
flowchart LR
  Q["查詢 + 測試設定"] --> S["資料集與中繼資料範圍"]
  D["已解析、已啟用的區塊"] --> S
  S --> M["文字比對 + 密集比對（若有設定）"]
  M --> C["各引擎專屬的候選融合"]
  C --> R["為候選評分或重排序"]
  R --> T["套用門檻與 Top"]
  T --> V["在 Retrieval Testing 檢視回傳的區塊"]
```

把程式碼與 UI 的 **Vector similarity weight** 對照時，有一個細節很重要。對 Infinity 而言，[候選融合運算式][fusion]使用請求指定的詞彙／向量權重。對這條路徑中的其他引擎，候選融合使用固定的 `0.001,1` 組合，以偏重向量召回；請求指定的權重則在之後評分時才套用。[標準重排序器][reranker]把詞彙與向量相似度合併；[以模型為基礎的重排序][model-reranker]則把詞彙相似度與重排序模型的分數合併。因此，UI 上的權重不一定就是第一次引擎查詢所用的權重。RAGFlow 的[測試指南][retrieval-testing]以 `0.3` 的向量權重與 `0.7` 的關鍵字權重為例，並沒有說這是預設值。

### 實際使用 Retrieval Testing

RAGFlow 的 [Retrieval Testing 指南][retrieval-testing]描述了對已解析、已啟用資料集的互動式測試。輸入貼近真實的查詢、選擇設定，再按 **Run**。**Results** 面板會依排名顯示回傳的區塊、相關性資訊與來源文件，以及結果數量。**File** 篩選可以讓你檢視來自單一文件的結果；它篩選的是顯示的結果，**Metadata** 設定限制的則是檢索範圍。

指南列出以下控制項及其診斷用途：

| 設定 | 變更時要檢查什麼 |
| --- | --- |
| **Similarity threshold** | 低於門檻的區塊會被排除。提高門檻可能移除不相關的區塊，但也可能移除需要的那一個；指南說明預設值為 `0.2`。 |
| **Vector similarity weight** | 在受測設定中調整向量與文字相關性之間的平衡；如上所述，引擎與重排序器會影響權重在哪裡套用。請以精確識別碼的查詢與換句話說的查詢互相比較，不要假設單一權重適用於兩者。 |
| **Rerank model** | 正確的區塊有出現但排名不佳時，重新排序檢索到的候選；指南指出可能增加延遲。 |
| **Top** | 限制回傳結果的數量。有用的區塊如果落在這個截止點之後，就不會進入下一個階段。 |
| **Metadata／cross-language search** | 檢查篩選條件是否排除了正確的文件，或所選語言是否涵蓋查詢與來源內容。 |

### 操作範例：找出一個事件區塊

這是假想的範例，不是 RAGFlow 的實測結果。假設某份已解析、已啟用的操作手冊中，事件 `INC-4821` 底下有一個區塊：「資料庫連線池滿載後，結帳請求逾時。變更連線池上限之前，先檢查使用中的連線。」以下兩個查詢預期的證據都是這同一個區塊，而不只是操作手冊中的任何結果。

| 查詢 | Top 5 的示意結果 | 接下來檢查什麼 |
| --- | --- | --- |
| `INC-4821 checkout timeout` | 預期的區塊排在第一。 | 確認它的文字確實包含原因與檢查步驟；只有識別碼相符並不足夠。 |
| `Why did checkout requests start timing out when database connections were busy?` | 沒有出現預期的區塊。 | 先確認區塊存在且已啟用，再檢查中繼資料篩選與目前的門檻，之後才變更排序設定。 |

針對第二個查詢，假設在其他設定不變的情況下降低相似度門檻，該區塊就出現在第四名。這表示測試在較寬鬆的門檻下能回傳這個區塊；但並不能確立是單靠向量檢索找到的，也不能確立原本的門檻就是唯一的問題。另外四個結果也要檢視：降低門檻可能放進不相關的區塊。如果目標有回傳，但排名對應用程式來說太低，就用*兩個*查詢比較向量權重或重排序模型。每次執行都要記錄設定與排名。如果在更寬鬆的測試下目標仍未出現，先檢查解析與區塊邊界，再對 BM25 或嵌入下結論。

## 經驗與取捨

### 如何評估改動

準備一小組附有預期來源區塊的查詢：一個精確的事件代碼、對同一事件的換句話說、一個需要跨區塊資訊的問題，以及一個沒有依據可回答的問題。每次執行後，記錄需要的區塊是否出現、來源與排名，以及回傳的文字是否含有足以作答的證據。一次只改變一項設定，並重新執行整組查詢；改善一個查詢，可能傷害另一個。指南建議，目標區塊缺少時，先檢查解析、產生的區塊與中繼資料，再調校檢索參數。如果正確的區塊已經出現，但最終答案仍是錯的，就檢查生成，以及引用是否支持主張。

UI 支援檢視個別結果與比較設定；指南並未提到這個流程有自動化、附標註的召回率或精確率分數。要得到這些測量值，需要另外一組預期區塊，以及把它們與回傳排名比較的方法。

根據[指南][retrieval-testing]，Retrieval Testing 的設定**不會**自動帶到 Chat 或 Agent 的設定。因此，測試成功所確立的是該測試設定中發生了什麼，而不是每個已部署流程中的情況。

## 課程連結

### 與第 3 講的連結

[第 3 講的混合搜尋投影片](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=49)說明了**倒數排名融合（reciprocal rank fusion，RRF）**，它把各結果清單中的名次合併。上述 RAGFlow 的路徑使用加權分數，以及依後端而異的候選融合。兩者都使用詞彙與語意證據，但分數、調校參數與失敗模式都不同。我們不應該推論 RAGFlow 實作了投影片上的 RRF 公式。上述測試依循第 3 講對檢索測量與答案依據的區分，把證據缺失、排序不佳，以及答案錯誤處理檢索證據這幾種情況分開。

## 限制與未解問題

### 界線

這是對單一上游快照及其文件的解讀。我們沒有在語料庫上執行 RAGFlow、測量 BM25 與向量的召回率差異，或驗證每種文件引擎的行為。提議的測試案例與重點都是我們的分析，不是專案對效能的主張。

[rag-overview]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/docs/basics/rag.md
[retrieval-testing]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/docs/guides/dataset/retrieval_testing.md
[retrieval]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L94
[scoring]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L450
[fusion]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L601
[search]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/retrieval.go#L671
[reranker]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/reranker.go#L913
[model-reranker]: https://github.com/infiniflow/ragflow/blob/2400ca8eb51432b1d304266d0de9ca232d9b53fa/internal/service/nlp/reranker.go#L92
