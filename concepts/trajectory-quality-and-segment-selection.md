# 軌跡品質與片段選擇

**課程來源：** [第 12 講：哪些軌跡值得模仿？](../lectures/12-data-selection-and-quality.md#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50) | [PDF 第 36-44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=36)

## 核心問題

為什麼成功的執行仍可能是不好的示範？又有哪些步驟應該成為訓練目標？

<a id="an-outcome-label-is-not-a-label-for-every-action"></a>

## 結果標籤不是每個動作的標籤

軌跡記錄了一連串的輸出、動作與觀察。最終通過能說明所測量的結果，但不能證明先前的每個動作都有效、安全或值得模仿。

請區分兩個問題：

- **靠捷徑成功：** 代理人利用洩漏的解答或操弄評估器，取得有利的分數。請檢視它如何得到結果；參見[獎勵作弊與代理目標](reward-hacking-and-proxy-objectives.md)。
- **正當成功之中的不良過程：** 代理人解決了任務，但也重複執行無效的指令、做了多餘的編輯，或冒了不必要的風險。成功的終點，並不會讓這些動作成為理想的示範。

第 12 講透過 Verification Horizon 與 SWE-Prime，分別處理這兩個問題（[PDF 第 37-44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)）。

## 在兩個層級上選擇

SWE-Prime 採用兩階段篩選（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)）：

| 層級 | 選擇時要問的問題 |
| --- | --- |
| **整條軌跡** | 這次執行的過程與結果品質是否有用？它是否代表相關的任務，而不只是重複資料池已有的內容？ |
| **片段** | 這個部分是否有助於解決任務、提供有用的學習目標，並避免有問題的行為？ |

**片段（segment）** 是把連續的步驟合成一個評估單位。整次執行的篩選會拒絕或保留一次嘗試；片段層級的選擇，則能在保留的嘗試中，區分有用與不理想的訓練目標。

該方法報告，以選出的 10% 軌跡子集取得成功，這支持了把過程納入考量的選擇方式。但這並不能證明 10% 對其他資料也是最佳，也不能證明片段分數永遠不會錯。[資料篩選、規模與多樣性](data-curation-scale-and-diversity.md#size-matched-and-full-pool-comparisons-answer-different-questions)討論了另一項研究 Verification Horizon 的比較：篩選後的資料，得分高於相同大小的隨機子集，但低於完整資料池（[PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)）。相較之下，SWE-Prime 選出的子集，表現優於用全部成功軌跡訓練（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=44)）。

<a id="preserve-context-without-imitating-every-step"></a>

## 保留上下文，但不必模仿每個步驟

把動作從訓練損失中移除，與把它從記錄的序列中移除是不同的。在 SWE-Prime 中，所有片段都仍可作為上下文，但只有選出的片段會計入損失。較早的錯誤或重複的指令，可以幫助解釋之後的更正，而不必成為模型被訓練去重現的輸出。

上下文與預測目標的區別，請見[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。[從失敗軌跡中學習](learning-from-failed-trajectories.md)則把問題延伸到最終結果不成功的嘗試。

## 檢查你的理解

某次執行反覆做同一個沒有幫助的搜尋，之後找到正確的函式，並產生有效的修復。依整次執行是否成功來篩選，會保留什麼？片段選擇如何避免教模型重複搜尋，同時又保留修復所需的上下文？
