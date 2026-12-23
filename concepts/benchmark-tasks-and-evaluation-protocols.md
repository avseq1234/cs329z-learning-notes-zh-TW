# 基準測試任務與評估協定

**課程來源：** [第 13 講：代理人基準測試](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [PDF 第 29-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=29)

## 核心問題

基準測試（benchmark）定義了什麼？預算、工具、嘗試次數和停止規則又會如何改變比較？

## 區分任務和嘗試條件

代理人基準測試結合了**任務設計（task formulation）** 和**評估協定（evaluation protocol）**。只知道任務集合，無法得知系統可以用什麼方式解題。

| 層 | 指定什麼 | 例子 |
| --- | --- | --- |
| **問題陳述** | 目標、限制和預期交付物。 | 修正 issue 中描述的 bug。 |
| **環境** | 初始狀態、素材、可用動作和觀察。 | 儲存庫快照、相依套件和終端機存取。 |
| **驗證** | 什麼算成功，或可以得到部分分數。 | 針對修正和既有行為的測試。 |
| **評估協定** | 系統如何嘗試任務，以及結果如何彙總。 | 每個 issue 的嘗試次數、時間限制、模型設定、工具存取和回報規則。 |

前三層定義任務設計（[PDF 第 32-36 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)）。協定則提供實驗條件（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。如何建構可執行的練習，請見[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

[第 18 講對程式碼基準測試的比較](../lectures/18-coding-and-software-agents.md#compare-benchmarks-by-the-work-they-ask-agents-to-do)說明，問題陳述如何改變分數的意義。SWE-bench 給代理人一個已回報的 issue。SWE-sweep 則給它一個儲存庫，要求它找出並修正沒有指明的 bug。第二種設定同時衡量發現和修正。比較分數時，要考慮任務提供了哪些線索，以及驗證器把什麼算成成功的修正。[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46) · [PDF 第 82 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=82)

## 依任務要求的證據評分

文字回應評估可以為回傳的答案評分。互動式評估可能還需要提交的檔案、最終環境狀態或軌跡（[PDF 第 30-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。最後聲稱訂單已更改，並不能證明資料庫真的改了。

代理人的交付物仍然可以是文字，例如 BrowseComp。也不是每個驗證器都必須檢查每個動作：需要哪些證據，取決於任務要求。[評估工具使用](evaluating-tool-use.md)區分了呼叫、執行紀錄、結果和可重複性的檢查。

<a id="a-stopping-rule-is-not-a-success-rule"></a>

## 停止規則不是成功規則

一次執行可能因為代理人提交、達到回合上限，或耗盡時間或運算預算而結束。這些條件決定嘗試何時停止，驗證器則決定如何為產出的工作評分。

同樣地，一次完整試驗可以包含幾次工具重試。重複整個試驗，和在試驗中重試某項活動，是不同的操作；請見[評估長時間執行的代理人](evaluating-long-running-agents.md)。

<a id="state-which-system-is-being-compared"></a>

## 說明比較的是哪個系統

固定 harness（代理人執行框架）的比較，和自備 harness 的比較，回答的是不同問題。後者可以刻意比較使用不同鷹架（scaffold）的完整系統。但兩者都不允許在沒有說明的情況下，更改已宣告的資源或存取規則。

**實務延伸：** 如果一個系統只嘗試一次，另一個可以嘗試五次，還有挑選提交結果的機制，較高的分數衡量的是這個擴充程序下的表現，並不能單獨證明基礎模型進步。請把挑選方式和資源使用，視為受評估系統的一部分來回報。請見[代理人 harness 設計](agent-harness-design.md)、[可重現且誠實的評估](reproducible-and-honest-evaluation.md)和[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

## 與實務的連結

[參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#course-connections)把第 13 講的任務設計，應用到一項依客戶提供的參考表評分的文件擷取評估。審查發現，預期值中有些是從文件複製，有一個來自業務慣例，還有一些地址存在後台紀錄中，文件裡卻沒有。作者把請求、環境和驗證規則，解讀為「決定某個值應該直接讀取、推導，還是從其他來源取得」的選擇，並指出，不論有沒有約定好的填寫規則，為任務評分都「需要先確立這項區分」。這是貢獻者的經驗，不是課程例子。

## 檢查你的理解

兩個系統使用相同的 issue 集合和測試，但只有其中一個可以瀏覽網際網路，並重試整個任務。它們的任務設計有哪些部分相同？哪些協定條件不同？比較兩者的分數，能支持什麼主張？
