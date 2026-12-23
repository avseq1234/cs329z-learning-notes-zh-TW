# 代理人驅動的最佳化迴圈

**課程來源：** [第 9 講：以代理人進行最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116) | [PDF 第 105-116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=105)

## 核心問題

代理人如何執行改進實驗，同時可靠地區分「更好的系統」與「只是看起來更好的分數」？

<a id="separate-the-optimizer-from-its-target"></a>

## 把最佳化器與它的目標分開

代理人可以檢視先前的結果、提出改動、執行實驗並記錄結果。目標可能是提示詞設定、harness 程式碼或訓練程式。負責最佳化的代理人，自身的 LLM 權重不必改變。編輯訓練腳本可以讓另一個模型的權重得到訓練，而不必重新訓練編輯它的代理人。[LM 程式與以指標驅動的最佳化](lm-programs-and-optimization.md#what-changes-during-optimization)把代理人驅動的實驗與上下文最佳化、權重最佳化並列；這描述的是由誰進行實驗，並不是與另外兩者互斥的選項。

共通的結構是**檢視 -> 提議 -> 執行 -> 評估 -> 記錄 -> 選擇下一個實驗**。不同系統整理候選歷史的方式不同：

| 課堂範例 | 改變什麼？ | 如何使用歷史 |
| --- | --- | --- |
| **Darwin Godel Machine** | 選出的父代程式開發代理人修改自己的實作。 | 封存庫保存各版本；搜尋可以從較早的父代分支，而不是只能從最新版本開始（[第 107-109 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=107)）。 |
| **Meta-Harness** | 後設代理人（meta-agent）為解題的 LLM 提議 harness 程式碼。 | 提議的程式碼、執行紀錄與分數都會儲存，供未來提議使用（[第 110-111 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=110)）。 |
| **Auto-Research** | 實驗代理人編輯 repo 程式碼並執行實驗。 | 保留經測量確有改進的結果；捨棄的嘗試仍會記錄（[第 112-115 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=112)）。 |

父代／子代關係描述的是候選版本，不一定是互相合作的多代理人團隊。可以存取儲存的實驗歷史，也不表示整段歷史必須放進每個提示詞。請見[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

<a id="activity-is-not-improvement"></a>

## 有活動不等於有改進

程式碼 diff、完成的實驗或具說服力的解釋，都不能確立有所改進。結果必須符合既定的評估。因當機而缺少指標，不算通過。課堂的摘要把評估當作核心控制（[PDF 第 116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=116)）。

[第 10 講](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#agents-continue-the-progression)把同樣的標準套用到一般的代理人式程式開發。它引用 François Chollet 的看法：產生的程式碼「最好視為黑箱產物，其行為與泛化應該透過實證評估來管理，就像任何 ML 模型一樣」（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=21)）。在它描繪的模型、代理人與軟體開發生命週期圖中，評估先於任何實驗，並有一個迭代箭頭從最佳化指回評估（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)）。

保留舊的候選與保留失敗的實驗日誌，目的不同：舊的候選可以作為分支點；失敗的結果則能避免重複不好的想法，或揭露某項改動在哪些條件下會失敗。兩者都不表示要部署每個候選。

<a id="practical-extension-preserve-evaluation-authority"></a>

## 實務延伸：保全評估權限

以下是由評估疑慮引申出的工程預防措施，並不是主張每個引用的系統都有實作：

- 限制可編輯的產物，並保護用來決定是否接受改動的檢查。刪除失敗的測試可以提高分數，卻會削弱系統。
- 保留獨立的最終評估案例；在搜尋中反覆使用的案例是回饋，不是泛化能力的新證據。
- 為運算、時間、工具存取與停止條件設定界限。
- 在隔離的工作區保存候選版本、設定與日誌，這樣否決某項實驗時，不會毀掉無關的工作。

最佳化的權限與正式環境的執行權限是分開的。獲准提議並測試改動的迴圈，並不會自動獲得部署的許可。請見[代理人 harness 設計](agent-harness-design.md)與[結構化輸出與驗證](structured-output-and-validation.md)。

關於「自我改進」在這些系統中代表什麼、不代表什麼，請見[自我改進系統](self-improving-systems.md)。只搜尋提示詞的做法，請見[反思式提示詞最佳化](reflective-prompt-optimization.md)。如果要修訂的是目前的任務嘗試，而不是可重複使用的系統，請見[以回饋為依據的修訂](feedback-grounded-revision.md)。

## 已發表的案例研究

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md)把經過審查的從業人員更正與正式環境的執行紀錄，連結到範圍明確的工程變更。它的分析探討如何驗證回饋、審查評分器的改動，以及區分「候選通過」與「有權部署」。它以一篇已發表的文章為依據，不是實作稽核，也沒有主張 Tax AI 使用 Meta-Harness。

## 檢查你的理解

某個實驗代理人移除了一項困難的測試，因而提高了分數。是哪個邊界失守了？即使程式碼已經捨棄，保留失敗實驗的日誌為什麼仍然有用？
