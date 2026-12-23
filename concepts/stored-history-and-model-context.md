# 儲存的歷史與模型上下文

**課程來源：** [第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [PDF 第 56-75 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)

## 核心問題

如果代理人有一長串動作與觀察的紀錄，下一次的模型提示詞是否必須包含每一個位元組？

<a id="the-record-and-the-view"></a>

## 紀錄與檢視

**事件日誌**可以保留原始的動作、觀察與訊息。**模型上下文**則是為下一個決策建立的精選檢視。OpenHands 說明了這種區分：儲存的事件會轉成模型呼叫所用的訊息，所以保留事件，不代表每次都要送出完整內容（[PDF 第 62-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=62)）。Pi 的分支式工作階段歷史是另一個例子：下一個提示詞依循選定的分支，而不是所有可能的後續內容（[PDF 第 80-81 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=80)）。

有幾種模式會改變檢視，但不需要讓原始紀錄消失：

| 模式 | 現在送達模型的內容 | 之後必須仍能做到什麼 |
| --- | --- | --- |
| **記憶卸載** | 檢索出與目前任務相關的事實。 | 需要時能再次找到儲存的項目。 |
| **壓縮** | 以摘要取代部分較早的細節。 | 如果摘要遺漏關鍵限制與證據，仍能找回。 |
| **觀察遮罩** | 以簡短占位文字取代較早的冗長工具結果。 | 後續步驟需要時，能檢視原始結果。 |
| **上下文隔離** | 工作者只看到指派的子任務；上層代理人只看到選出的結果。 | 傳回足夠的發現與來歷，讓上層代理人做決定。 |

這些模式可以組合（[PDF 第 61-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)）。它們有兩個必須一起測試的目標：讓下一個決策保持聚焦，並維持連續性。提示詞變小可以節省 token，但也可能悄悄漏掉核准要求或先前的發現。涵蓋更廣的[上下文工程](context-engineering.md)概念談的是選擇、排序與評估；本頁則聚焦在*儲存的紀錄*與*下一個提示詞*之間的界線。

觀察遮罩與第 11 講監督式微調例子中的損失遮罩不同（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)）。損失遮罩在訓練期間仍把工具結果留在模型輸入中，只是不計入損失。請見[三種遮罩有何不同](agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

<a id="memory-tiers-keep-different-views-available"></a>

## 記憶分層，讓不同檢視都能取用

第 7 講的 [MemGPT 階層](../lectures/07-agent-memory-architectures.md#pattern-2-tiered-memory-hierarchy-pdf-pages-42-49)區分了可編輯的工作上下文、近期訊息佇列、可搜尋的回憶儲存區，以及封存儲存區（[PDF 第 43-46 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=43)）。訊息可以離開使用中的佇列，同時保留在回憶儲存區。更新目前的事實，不必改寫原始對話。

MemoryOS 也同樣從短期、中期與個人設定（persona）層級檢索（[PDF 第 48-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=48)）。兩者都說明了紀錄與檢視的區別：外部儲存擴大了長期可存取的內容，卻不會讓每次模型呼叫都看到全部。這些儲存安排為什麼與情節、語意與程序性角色不同，請見[記憶類型與表示方式](agent-memory-types-and-representations.md)。

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)描述了一種做法：以程式選出一個相符的 skill，並載入它完整的 Markdown 檔。選擇一個檔案可以縮小提示詞，但檔案本身仍可能很長。由程式碼帶入已知參數並執行檢查，可以減少依賴模型注意到每個細節。這是實務延伸，並不是說該系統使用事件日誌或壓縮。

[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md)以標示日期的封存作為紀錄，以由 LLM 合併的 120 行檔案作為檢視。檢視的上限並不約束封存，因此封存會重複收錄合併時已正確略過的條目；harness 也從未像設計假設的那樣，自動載入檢視。在可觀察的期間內，對話紀錄統計顯示，只有在觸發規劃指示時才會開啟它，在原本要服務的專案中則從未開啟。這篇筆記是貢獻者使用單一系統的經驗。

[較近的儲存區會勝出實務筆記](../field-notes/nearer-store-wins.md#lessons-and-trade-offs)描述一則較舊的記憶筆記，與一個剛驗證過的 wiki 頁面互相競爭：前者列在 harness 於工作階段開始時載入的 `MEMORY.md` 索引中，後者則要由代理人自己尋找。在未修改的設定下，50 次執行中有 32 次讀取舊筆記，6 次讀取較新的頁面；若把指向該頁的提示附加到舊筆記，只有讀到舊筆記時才有效；同樣的提示放在該筆記於 `MEMORY.md` 的條目下，則在全部 50 次執行中都有效。光是保留，很少能把較新的頁面帶進檢視；作者的經驗是，要把提示放在「代理人一定會看到的地方」。這篇筆記回報的是一位貢獻者針對一個問題所做的實驗。

## 檢查你的理解

某個代理人有 20,000 行的工具結果，同時必須保留使用者的核准要求。哪些資訊應該留在紀錄中？下一個提示詞可以遮罩什麼？又有哪項需求必須保持可見？
