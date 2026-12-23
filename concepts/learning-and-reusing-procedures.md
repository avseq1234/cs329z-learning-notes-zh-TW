# 學習與重用程序

**課程來源：** [第 7 講：從經驗中學習程序](../lectures/07-agent-memory-architectures.md#pattern-1-learning-procedures-from-experience-pdf-pages-30-41) | [PDF 第 30-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=30)

## 核心問題

代理人如何把過去一次成功的執行，變成對另一項任務有用的程序？

<a id="from-an-episode-to-a-reusable-method"></a>

## 從一段情節到可重用的方法

**軌跡**（trajectory）記錄一次執行中的動作與觀察。可重用的程序留下的是方法，而不只是那段情節的結果或確切動作。課堂說明了幾種表示方式：

| 表示方式 | 課堂中的例子 | 重用機制 |
| --- | --- | --- |
| **可執行的程式碼** | Voyager 的技能庫 | 透過描述檢索技能，再用程式碼協助組出動作（[PDF 第 31-32 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=31)） |
| **一般化的動作序列** | Agent Workflow Memory（AWM） | 萃取反覆出現的步驟、替換會變動的細節，並把工作流程放進提示詞（[PDF 第 35-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=35)） |
| **指示與資源** | 技能目錄 | 從簡短描述開始，再載入相關指示與輔助檔案（[PDF 第 39-40 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=39)） |

**一般化**（generalization）會移除應隨任務改變的細節，同時保留重要的條件與步驟。AWM 的歸納提示詞明確要求，以有描述性的變數取代不固定的元素。技能檔包裝了一個程序，但不代表代理人是自主學會它的。

AWM 也點出一個用語陷阱。記在提示詞裡的「工作流程」可以引導模型決策，而不必由程式碼決定每個下一步。請對照[工作流程與代理人](workflows-vs-agents.md)。

## 重用是有條件的

課堂提醒，程序儲存區在改變中的環境裡可能失效（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=41)）。檢索找到的是候選程序，並不代表該程序仍然適用。報告的 Voyager 與 AWM 結果描述的是特定實驗，並不保證能轉移到每項任務。

**實務延伸：** 訂位程序應把航班與旅客設為參數，而不是保留某個舊的航班 ID。如果網站改版，檢查目前的控制項與動作結果，比重播舊的點擊更重要。請區分「有用的做法」與「它這次成功的證據」。條件改變時如何維護程序與事實，請見[記憶更新與遺忘](memory-updates-and-forgetting.md)。

## 與實務的連結

[從觀察到規則的實務筆記](../field-notes/observation-to-rule-promotion.md)描述了一些規則：它們從系統自己的日誌提升而來，並像技能一樣包裝；工作階段開始時只讀取一行索引，需要時才讀完整檔案。這些程序來自經驗，而不是手寫的，而且大多數在 30 天的期間內從未打開過。這是一位貢獻者的系統，不是課堂的模式。

## 檢查你的理解

代理人儲存了一串成功點擊的確切序列。哪些部分必須一般化？哪些條件應該繼續附帶著？你如何偵測該程序已不再適用？
