# 資料策展、規模與多樣性

**課程來源：** [第 12 講：更多資料，還是更好的資料？](../lectures/12-data-selection-and-quality.md#part-4-more-data-or-better-data-pdf-pages-51-67)和[重點整理](../lectures/12-data-selection-and-quality.md#part-5-takeaways-pdf-pages-68-70) | [PDF 第 51-68 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=51)

## 核心問題

如何區分進步是來自更好的挑選、更多範例，還是更廣的涵蓋範圍？

## 三個面向可以各自改變

| 面向 | 改變了什麼？ | 只看數量會漏掉什麼 |
| --- | --- | --- |
| **策展（Curation）** | 保留哪些範例，以及如何檢查或標註它們的行為。 | 成功的執行紀錄仍可能包含不理想的步驟。 |
| **規模（Scale）** | 使用多少訓練範例。 | 更多範例可能只是重複既有行為，或加入誤導訊號。 |
| **多樣性（Diversity）** | 任務、環境、儲存庫和行為的涵蓋範圍。 | 大小相同的資料集，可以讓學習者接觸到非常不同的情境。 |

挑選可以提升品質，同時縮小涵蓋範圍。增加數量可能引入新情境，也可能大多只是加入近似重複的內容。有用的比較會指出實際改變了哪些面向。

## 看清每個實驗固定了什麼

課堂的研究回答不同的問題：

- **LIMI：** 展示了一個規模小、經過密集策展的資料集，但基準測試（benchmark）和環境都有重要的限定條件。範例少，不代表策展工作少（[PDF 第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=53)）。
- **Orchard：** 固定模型、SFT（監督式微調）配方和 harness（代理人執行框架），改變數量和挑選策略。比較各列，可以看固定數量下不同挑選方式的影響；比較各欄，則可以看同一種策略下規模的影響（[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=58)）。
- **AgentRefine：** 用多樣的合成環境，以及犯錯再修正的行為，研究遷移能力和穩健性（[PDF 第 61-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)）。
- **SWE-smith：** 把軌跡數固定為 700，改變儲存庫涵蓋範圍。這測試的是多樣性，而不只是增加執行紀錄的數量（[PDF 第 65-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=65)）。

這些發現並不表示名為「多樣」的挑選器總是勝出，也不表示小型策展資料集或大型資料池在所有情況下都最好。候選資料池、模型、配方和評估目標都會影響比較結果。

<a id="size-matched-and-full-pool-comparisons-answer-different-questions"></a>

## 數量相同的比較和完整資料池的比較，回答不同問題

[PDF 第 68 頁的最後比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)回報：隨機選出的 9,139 筆範例得分 21.61，篩選過的 9,139 筆得分 23.52，完整的 19,050 筆則得分 24.75。

在數量相同時，篩選有幫助，但完整資料池的分數更高。篩選可能移除了低價值範例，同時也丟掉有用的資訊，就會出現這種結果。這既不表示篩選沒有意義，也不能證明所有可疑資料都應該保留。

## 泛化取決於評估目標

**分布內（held-in）** 評估涵蓋熟悉的環境分布；**分布外（held-out）** 評估測試能否遷移到那些設定之外。分布內不一定表示評估範例本身用在訓練中。專精於某個儲存庫，可能提升在那裡的表現，卻降低在其他地方的表現。

**實務延伸：** 評估挑選方式的變更時，請記錄候選資料池、規則、保留數量、模型、配方和評估設定。可以的話，固定其他變數。如果在沒有改變的目標上有所提升，這是關於該目標的證據，不會自動成為泛化更廣的證據。

行為品質請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)；如何依照目前的模型選擇練習，請見[任務難度與自適應課程](task-difficulty-and-adaptive-curricula.md)。

## 檢查你的理解

一個小型的篩選集合，勝過同樣大小的隨機子集，但輸給完整資料池。每項比較分別證明了什麼？你會如何測試，在執行紀錄數量不變的情況下，更廣的儲存庫組合本身有沒有幫助？
