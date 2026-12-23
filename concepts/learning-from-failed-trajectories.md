# 從失敗軌跡中學習

**課程來源：** [第 12 講：NAT 與 EEF](../lectures/12-data-selection-and-quality.md#nat-retain-failures-with-an-explicit-outcome-label)與 [AgentRefine](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [PDF 第 45-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=45)與[第 61-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)

## 核心問題

失敗的嘗試如何提供有用的訓練資料，而不把其中的錯誤當成成功示範？

## 即使結果是整體的，失敗也可能是局部的

最後失敗的一次執行，仍可能含有有用的觀察、正確的子步驟，或讓後續進展成為可能的動作。只保留成功案例的過濾方式，會把這些連同錯誤一起丟掉。如果專家很少能完成較難的任務，示範就可能因此偏向較簡單的任務。正如失敗的執行可能含有有用的步驟，成功的執行也可能含有不值得模仿的步驟；請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md#an-outcome-label-is-not-a-label-for-every-action)。

學習目標很重要。世界模型可以從失敗中學到動作的後果；代理人的模仿目標，則需要區分有用的行為與不該重現的動作。第 12 講的 [CWM 例子](../lectures/12-data-selection-and-quality.md#cwm-why-keep-failed-attempts)說明了前者；以下方法則處理行為訓練。

<a id="three-ways-to-use-the-record"></a>

## 使用紀錄的三種方式

| 做法 | 如何處理失敗 | 使用的證據或標注 |
| --- | --- | --- |
| **NAT：結果標籤** | 同時保留成功和失敗的軌跡，並以明確的前綴或後綴標示結果。 | 整次執行層級的成功／失敗標籤。 |
| **EEF：選出有益的動作** | 讓學習者從中間狀態接續執行，藉此找出失敗嘗試中有用的專家動作。 | 從檢查點進行新模擬的結果。 |
| **AgentRefine：復原示範** | 保留錯誤和回饋作為上下文，用正確動作和更正來訓練，並遮罩錯誤的目標。 | 環境回饋、動作檢查，以及錯誤／改進標注。 |

這些機制各不相同。整次執行層級的標籤，無法定位每個錯誤。從中間狀態接續而成功，提供了更具體的證據，但單一一次取樣的接續執行，並不是完美的因果量測。遮罩錯誤輸出改變的是 SFT（監督式微調）的目標，並不會讓模型看不到上下文中的這些輸出。

## 解讀 EEF 的中間狀態

在 [PDF 第 49 頁的 EEF 圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=49)中，專家的整次執行失敗了。接著，學習者從那次執行經過的各個狀態嘗試接續。如果它從較早的檢查點接續時失敗，從較後的檢查點接續時卻成功，就有證據顯示，兩者之間的專家動作對學習者帶來了有用的進展。

下方的分支是學習者的新模擬，不是專家原本的結果。目的是找出一次執行中有益的部分，而不是把最後的失敗歸咎於每個動作。

## 復原需要回饋，而不只是再猜一次

AgentRefine 展示了，在無效或沒有效果的動作之後，回饋如何帶來更正。這與要求模型在沒有指引的情況下自我更正不同：環境提供了關於錯誤的證據。它也不同於只在推論時反思，因為改進微調（refinement tuning）會用選定的示範目標來更新模型權重。請見[以回饋為依據的修訂](feedback-grounded-revision.md)和[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。

## 檢查你的理解

一次失敗的執行找到了正確的檔案、改錯了函式、觀察到測試失敗，然後停止。結果標籤能證明什麼？要選出有用的動作，或建立更正示範，還需要哪些證據？
