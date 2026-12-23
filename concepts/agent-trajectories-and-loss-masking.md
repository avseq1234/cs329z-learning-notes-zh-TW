# 代理人軌跡與損失遮罩

**課程來源：** [第 11 講：代理人資料的類型](../lectures/11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18) | [PDF 第 13-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=13)

**其他課程來源：** [第 12 講：SWE-Prime](../lectures/12-data-selection-and-quality.md#swe-prime-select-trajectories-then-select-segments)與 [AgentRefine](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)與[第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)

## 核心問題

代理人的執行紀錄包含什麼？在監督式微調中，哪些部分會成為預測目標？

<a id="a-trajectory-records-an-attempt"></a>

## 軌跡記錄一次嘗試

**rollout** 是讓代理人執行一項任務所做的一次嘗試。它的**軌跡（trajectory）**，也稱為執行紀錄（trace），記錄代理人的輸出、動作，以及環境傳回的觀察。同一項任務執行兩次，可能產生不同的軌跡。任務／環境讓嘗試得以進行，軌跡則記錄其中一次嘗試。

[第 10 講的共同詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)定義的是同一種紀錄：**試驗**（trial）是對任務的一次嘗試，而軌跡（也稱為 trace 或 transcript）是「一次試驗的完整紀錄」（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。課堂的[結果投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#results-with-receipts)要求排行榜的每一列都要有憑據；它為某次 Terminal-Bench 試驗展示的憑據，包括一條 112 個步驟的軌跡，以及該次試驗的日誌、產物與獎勵（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。

在第 11 講[圖示的程式開發執行紀錄](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)中，各種訊息在訓練中的角色不同：

| 內容 | 在圖示 SFT 設定中的角色 |
| --- | --- |
| 系統指示與使用者任務 | 代理人決策的上下文。 |
| 代理人輸出，包括動作，以及有記錄下來的推理 | 預測目標。較早的輸出也會成為後續步驟的上下文。 |
| 工具結果 | 影響下一個代理人輸出的觀察。 |

動作要表示成命令、函式呼叫還是程式碼，由周邊的 harness（代理人執行框架）決定。請見[代理人 harness 設計](agent-harness-design.md)。

<a id="a-loss-mask-selects-targets-not-readable-context"></a>

## 損失遮罩選擇的是目標，不是可讀的上下文

**損失遮罩**（loss mask）選出哪些 token 位置會計入訓練目標。在這個例子中，代理人輸出的 token 會計入預測損失；系統、使用者與工具的 token 則不直接作為目標。

模型仍會讀取工具結果。例如，失敗的測試提供上下文，讓模型預測示範中的修復動作。遮住測試輸出，表示我們不直接訓練模型把那段輸出當成自己的回應來重現。這並不會把輸出從輸入中移除，也不會阻止它影響學到的回應。

在目標位置上，SFT 會降低示範 token 的負對數機率。損失越低，表示模型賦予示範輸出的機率越高；它本身並不代表示範是正確的。其他訓練做法可能選擇不同的遮罩。

## 一份執行紀錄可以有不同用途

[從環境到 rollout 的圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=17)分成兩條路：供 SFT 使用的精選示範，以及供強化學習使用的已評分嘗試。SFT 提供可模仿的輸出；強化學習則提供引導策略更新的獎勵。保留下來的執行紀錄，也可以當成提示詞上下文，而不必訓練權重。請見[訓練階段](training-stages.md)與[少樣本示範](few-shot-demonstrations-and-bootstrapping.md)。

<a id="select-among-agent-outputs-too"></a>

## 代理人輸出之中也要篩選

損失遮罩不必只以訊息角色為界。第 12 講提供兩個更細緻的例子：

- **SWE-Prime：** 保留完整序列作為上下文，但只對判斷為值得學習的選定區段計算損失。成功的執行可能包含無效或有風險的步驟，不該成為模仿目標（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)）。請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)。
- **AgentRefine：** 把錯誤的動作從損失中遮掉，同時保留正確動作與更正作為目標。錯誤與環境回饋仍是恢復過程的上下文（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)）。請見[從失敗軌跡中學習](learning-from-failed-trajectories.md)。

這些遮罩選出直接的預測目標。它們不會把遮住的文字從輸入中移除，也不保證模型學不到與之相關的關聯。要選擇哪些行為是理想的，仍取決於產生遮罩的檢查與標註。

<a id="three-masks-do-different-jobs"></a>

## 三種遮罩，各有不同工作

課程投影片用*遮罩*（mask）一詞指稱三種不同的機制，分別出現在不同講次。本頁前面談的遮罩全都是損失遮罩。投影片是分開介紹每種機制的；這裡的比較是本 wiki 的綜合整理。

| 遮罩 | 控制什麼 | 作用在哪裡 | 課程來源 |
| --- | --- | --- | --- |
| **因果注意力遮罩** | 每個 token 可以注意哪些位置：自己與較早的位置，絕不包括之後的位置。 | 模型內部，是注意力計算中的一個步驟。 | [第 2 講](../lectures/02-llms-for-builders.md#what-attention-does)，[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37) |
| **觀察遮罩** | 舊的工具結果，是否仍完整出現在下一個提示詞中。 | 在 harness 中，於代理人執行期間組建每個提示詞時。不涉及訓練。 | [第 6 講](../lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns)，[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)與[第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=67) |
| **損失遮罩** | 哪些 token 計入訓練損失。 | 在訓練中計算損失時（本頁指的是對代理人執行紀錄做監督式微調）。 | [第 11 講](../lectures/11-what-data-do-agents-need.md#anatomy-of-a-trajectory-what-is-the-model-learning-to-predict)，[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)；[第 12 講](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery)，[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63) |

以一份程式開發執行紀錄為例，其中測試失敗，接著代理人編輯程式碼：

- **因果注意力遮罩：** 編輯的 token 可以[注意](attention-and-usable-context.md)到先前的測試輸出。測試輸出的 token 則不能注意到編輯。
- **觀察遮罩：** 幾個步驟之後，下一個提示詞可以用簡短的佔位文字，取代舊的、很長的測試輸出。完整輸出仍可以保留在[事件日誌](stored-history-and-model-context.md#the-record-and-the-view)中（[PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=71)）。
- **損失遮罩：** 用這份執行紀錄做 SFT 時，編輯的 token 是目標，除非[更細緻的損失遮罩](#select-among-agent-outputs-too)把它們排除。測試輸出會當成上下文讀取，但不是目標，如[上文所述](#a-loss-mask-selects-targets-not-readable-context)。

觀察遮罩與損失遮罩都可以套用在工具輸出上，但只有觀察遮罩會在模型讀取的內容中隱藏或縮短它，而且只影響之後的提示詞。

## 檢查你的理解

某份執行紀錄包含一次工具回報的測試失敗，以及代理人隨後的程式碼編輯。為什麼要把失敗保留在訓練上下文中，同時把它的 token 從預測損失中遮掉？模仿損失很低，能證明那次編輯修好了錯誤嗎？

一位隊友說，因為日誌被遮住了，模型從未看過失敗測試的日誌。對三種遮罩分別來說，模型是否可能讀過那份日誌？在什麼時候？
