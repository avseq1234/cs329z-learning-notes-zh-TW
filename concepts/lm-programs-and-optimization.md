# LM 程式與指標導向的最佳化

**課程來源：** [第 5 講：DSPy](../lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51) | [PDF 第 22-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)

**其他課程來源：** [第 9 講：最佳化](../lectures/09-optimization.md) | [條件，PDF 第 7-11 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=7) | [選擇策略，PDF 第 117-124 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=117)

## 核心問題

如何描述一次模型呼叫應該完成什麼、選擇執行方式，並利用範例加以改進，而不把單一提示詞當成整個程式？

<a id="separate-the-contract-execution-and-objective"></a>

## 把契約、執行與目標分開

課堂用 DSPy 展示三項可以分開的決策（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)）：

| 決策 | 課堂用語 | 例子 |
| --- | --- | --- |
| 輸入與輸出是什麼？ | **簽章（Signature）** | `email -> event details`，並具有命名欄位。 |
| 如何嘗試任務？ | **模組（Module）** | 直接預測、使用思維鏈，或用 Python 邏輯組合多次模型呼叫。 |
| 應該改進什麼？ | **最佳化器（Optimizer）加指標** | 把擷取的日期、開始時間與持續時間，與有標籤的範例比較。 |

程式可以把模型呼叫與確定性分支及工具呼叫結合起來。在行事曆範例中，由 Python 決定擷取後要停止，還是繼續執行表情符號選擇器與寫入行事曆（[PDF 第 32-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=32)）。有型別的輸出描述的是答案的*形狀*，不能證明數值正確，也不能授權寫入。請見[結構化輸出與驗證](structured-output-and-validation.md)與[工作流程與代理人](workflows-vs-agents.md)。

<a id="optimize-what-the-metric-measures"></a>

## 指標測量什麼，最佳化的就是什麼

課堂的指標檢查三個擷取欄位，但不檢查活動名稱（[PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=39)）。最佳化器可以提升在該指標上的表現，卻偵測不到錯誤的活動名稱或不安全的行事曆動作。經過 GEPA 最佳化後，圖中的測試分數在 20 個範例的集合上從 55% 提高到 100%（[PDF 第 40-43 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=40)）；這是該示範與測試集的結果，不是普遍的保證。在主張有所改進之前，請先檢視指標、資料切分與產生的產物。在這個示範中，所檢視的產物是修改後的指令（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=44)）。

<a id="what-changes-during-optimization"></a>

## 最佳化期間會改變什麼？

第 9 講要求具備相關的**資料**、可編輯的**系統／模型**，以及能表達何謂改進的**評估／指標**（[PDF 第 8-11 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=8)）。最佳化是針對特定場景的最後一哩調適，不一定是權重訓練。

| 做法 | 改變什麼？ | 參考 |
| --- | --- | --- |
| **上下文最佳化** | 指令、示範或其組合，目標模型的權重維持固定。 | [少樣本 bootstrapping](few-shot-demonstrations-and-bootstrapping.md)；[反思式提示詞最佳化](reflective-prompt-optimization.md)。 |
| **權重最佳化** | 使用示範、獎勵或教師指引，改變學生模型學到的參數。 | [訓練階段](training-stages.md)；[蒸餾](distillation-and-on-policy-learning.md)；[相對優勢](rewards-and-relative-advantages.md)。 |
| **代理人驅動的實驗** | 由代理人對最佳化目標提出、執行並評估改動。 | [代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md)。 |

第三列描述的是由誰執行實驗，並不是與上下文或權重最佳化互斥的選項。

<a id="choose-and-combine-strategies"></a>

## 選擇並結合策略

如果無法存取權重、要求經常改變，或環境互動成本高，課堂傾向採用上下文最佳化（[PDF 第 121 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=121)）。如果提示詞不夠用、教師模型可以支援更便宜的學生模型，或上下文的複雜度持續增加，就值得考慮權重最佳化（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=122)）。這些是需要調查的條件，不保證訓練會有幫助。

BetterTogether 示範了交替進行提示詞與權重最佳化（[PDF 第 118 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=118)）。更新權重後，效果最好的提示詞可能會改變。同樣地，樣本效率高的提示詞搜尋，與從大型示範資料集學習，回答的是不同的資源問題。

**實務延伸：** 比較保留測試集上的任務品質、搜尋／訓練的總成本，以及持續發生的服務成本。rollout 較少，並不能反映每次模型呼叫或訓練的花費；最佳化後變長的提示詞，推論時也可能更昂貴。有必要時，讓驗證與授權留在訓練目標之外。

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)提議把人類回饋轉化為評估案例，分別針對證據、查詢參數與最終分析。與只看最終答案是否流暢相比，這些分開的檢查，能為未來的最佳化迴圈提供更有意義的目標。這是規劃中的改進，不是實測結果，也不是主張該警報工作流程使用 DSPy。

[Tax AI 公開案例研究](../field-notes/tax-ai-feedback-driven-improvement.md)檢視一個已公開的「從回饋到評估」工程迴圈。它以有文件記載的產品例子，以及關於回饋裁定與評分器改動的問題，補充了上述提議的警報工作流程。該實務筆記把資料來源的說法與我們的詮釋分開，並未獨立驗證其結果。

## 檢查你的理解

如果活動擷取器的指標忽略活動名稱，即使分數提高，最佳化器可能漏掉什麼？行事曆工作流程的哪些部分，仍然需要在模型程式之外驗證？
