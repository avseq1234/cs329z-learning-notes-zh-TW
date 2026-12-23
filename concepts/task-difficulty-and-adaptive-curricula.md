# 任務難度與自適應課程

**課程來源：** [第 12 講：哪些任務值得用來訓練？](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34) | [PDF 第 25-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)

## 核心問題

哪些任務能為目前的模型提供有用的學習訊號？什麼時候該更新它的練習內容？

## 有效性和難度是兩項不同的檢查

有效的任務具有連貫的指示、可以執行的環境，以及可信的成功檢查。但對特定訓練方法來說，它仍可能太簡單或太難，無法提供有用的回饋。解讀解題率之前，請先驗證任務；壞掉的檢查器可能讓任務看起來很難，原因卻不是任務本身。請見[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

難度是相對的，取決於目前的**策略（policy）**，也就是模型選擇動作的行為，以及可用的工具和環境。四次嘗試都沒有成功，只是篩選時的觀察，不能證明任務不可能完成。

## 為什麼在群組相對的強化學習中，混合的結果很重要

DAPO 的例子針對同一個提示詞取樣多次嘗試，再從獎勵計算優勢（[PDF 第 25-27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)）。如果所有獎勵都相同，群組內就沒有獎勵對比。全部成功和全部失敗的群組都有這個問題。獎勵變異數為零時，正規化的優勢公式也需要特別做數值處理；請見[獎勵與相對優勢](rewards-and-relative-advantages.md)。

DAPO 會持續取樣，直到有足夠的混合獎勵群組可以組成批次。增加取樣可以減少需要的訓練更新次數，但更新次數較少，本身不能證明總運算成本較低。這個理由適用於圖中所示的群組相對目標，不是所有學習方法。

LEGO-RL 採用相關的篩選方式，只保留四次嘗試中解出一到三次的任務（[PDF 第 28-30 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)）。這是在有效性檢查之後，選出有學習價值的練習。觀察到的通過次數範圍，是該方法特有的標準，不是通用的目標難度。

<a id="a-curriculum-must-change-with-the-learner"></a>

## 課程必須隨學習者改變

**課程式學習（curriculum）** 是在訓練過程中選擇或安排練習。模型進步後，任務可能變成每次都成功，使原本有用的題庫失去對比（[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=31)）。

有兩種不同層次的因應方式：

- **重新篩選既有題庫：** 用目前的策略重新計算結果，改變哪些任務進入訓練。
- **產生新的練習：** WebRL 用失敗的嘗試產生新任務，作為自我演化課程的一部分（[PDF 第 32-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=32)）。它的獎勵模型和經驗重播是額外的元件，所以整體進步不能單獨當成課程生成的證據。

這裡談的是選擇在哪裡練習。之後哪些記錄下來的行為會成為示範，則是[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)的主題。

## 檢查你的理解

一項有效的任務，在幾輪訓練後，每次取樣的嘗試都能解出。為什麼它可能不再為群組相對的強化學習提供有用的對比？什麼證據能支持更新課程？為什麼新任務仍然需要做有效性檢查？
