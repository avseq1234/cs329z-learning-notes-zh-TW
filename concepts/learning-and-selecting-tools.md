# 學習與選擇工具

**課程來源：** [第 4 講：學習呼叫工具](../lectures/04-tool-use.md#part-2-learning-to-call-tools-pdf-pages-22-35)與[擴展到許多工具](../lectures/04-tool-use.md#part-3-scaling-to-many-tools-pdf-pages-37-45) | [PDF 第 22-45 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=22)

## 核心問題

模型如何學會何時該請求工具？系統又如何幫助它在許多可能的工具中做選擇？

<a id="two-problems-several-approaches"></a>

## 兩個問題，數種做法

**學習何時呼叫**關乎模型的行為。Toolformer 會取樣候選呼叫並執行，再保留那些回傳結果能降低真實後續文字損失的呼叫。ToolkenGPT 為每個工具學習一個特殊 token；預測出該 token，就會讓系統切換到填入引數並執行工具的模式。這些都是訓練方法，只是呼叫的表示方式不同。兩者都不會免除主機應用程式在執行前檢查請求的責任。

**找到該呼叫什麼**會隨著目錄變大或 API 改變而更困難。ToolLLM 使用 API 檢索器，把龐大的目錄縮小到相關候選，再產生工具使用的執行紀錄。Gorilla 在訓練中使用 API 文件，推論時也可以選用，以協助產生對真實介面的呼叫。檢索減少了模型一次要檢視的內容，但漏掉或過時的文件仍可能導致錯誤的呼叫。課堂也使用抽象語法樹（AST）比對，區分捏造的 API 與對真實 API 的錯誤呼叫。那是結構檢查，不能證明具有權限或任務成功。

| 決策 | 有用的問題 |
| --- | --- |
| 是否要呼叫 | 任務需要外部資訊、計算或動作嗎？ |
| 要呼叫哪個工具 | 需要的操作是否在實際可用的工具之中？ |
| 要送出什麼 | 引數是否同時符合 schema 與這個任務的真實值？ |
| 是否要執行 | 主機的政策現在允許這次呼叫嗎？ |

如果應用程式的程式碼已經知道正確的工具與引數，就可以用確定性的方式做這個選擇，把解讀留給模型。請見[工作流程與代理人](workflows-vs-agents.md)。各論文的具體範例、訓練細節與回報的規模，留在[第 4 講筆記](../lectures/04-tool-use.md#part-2-learning-to-call-tools-pdf-pages-22-35)中。

[第 1 講的工具使用一節](../lectures/01-introduction-to-agentic-systems.md#tool-use)預告了這兩個問題。Toolformer 訓練模型決定要呼叫哪個 API、何時呼叫、用什麼引數，以及如何使用結果（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=51)）。在 Gorilla 的設定中，資訊檢索器可以從 API 資料庫取出參考 API，加入模型的輸入（[PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=52)）。

## 與實務的連結

[兩階段路由的實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#dynamic-toolset-injection)縮小了旗艦模型可以選擇的工具範圍：程式碼把每則訊息分類出的意圖，對應到一組工具 schema，對話性質的回合則完全不提供工具。它的第一個版本在每則訊息都送出全部六個工具，結果使用者說「我想我不想去淺草寺了」時，「模型有時會呼叫 `add_itinerary_item`，而不是 `remove_itinerary_item`」。在已部署的版本中，搜尋類訊息仍會得到全部六個工具，「作為對『搜尋並加入』複合使用者旅程的務實通融」。這是貢獻者的系統，不是課程範例。

## 檢查你的理解

檢索器向模型展示了三個 API 描述，卻漏掉唯一能執行所請求動作的 API。這是哪一種失敗？為檢索到的三個 API 產生更好的引數，能解決問題嗎？
