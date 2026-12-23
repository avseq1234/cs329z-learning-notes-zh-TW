# 預訓練、中訓練與後訓練

**課程來源：** [第 2 講：語言模型訓練](../lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118) | [PDF 第 92-118 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=92)

**其他課程來源：** [第 9 講：權重最佳化](../lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [PDF 第 70-104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=70)

## 核心問題

語言模型從廣泛的文字學習，走向遵循指示與解決專門任務，這個過程中改變了什麼？

## 各個階段

在基本的語言模型訓練中，文字裡的下一個 token 是已知的。模型預測它的機率；如果給實際 token 的機率太低，就更新權重以降低**損失**（loss）（[PDF 第 93-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=93)）。後面的階段改變的，是這種學習所用的資料或回饋：

| 階段 | 改變什麼 | 主要目的 |
| --- | --- | --- |
| **預訓練**（pretraining） | 擷取、篩選、去重並混合大量而廣泛的資料。 | 從多種文字中學習一般模式。 |
| **中訓練**（midtraining） | 資料組合轉向目標領域，例如程式碼或數學。 | 在以指示為主的訓練之前，加強這些領域的能力。 |
| **後訓練**（posttraining） | 範例與回饋著重於理想的回應與任務結果。 | 塑造模型遵循指示與解決任務的方式。 |

後訓練可以包括以範例請求與回應進行的**指示微調**、**人類偏好**比較，以及使用測試或完全比對等的**可驗證獎勵的強化學習**（[PDF 第 112-116 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=112)）。這些方法並不會讓回饋變得絕對可靠。人的判斷可能不一致，驗證器也可能獎勵一個通過薄弱檢查、卻沒有達成真正目標的輸出。課堂的 SWE-Smith 範例會建立以 repo 為基礎的任務與測試，供代理人專屬的訓練使用（[PDF 第 117-118 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)）。

## 不同的後訓練方法使用不同的訊號

第 9 講比較了三種設定（[PDF 第 104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=104)）：

| 方法 | 軌跡從哪裡來 | 什麼引導權重更新 |
| --- | --- | --- |
| **SFT** | 蒐集來的示範。 | 要模仿的參考 token／動作。 |
| **強化學習** | 在圖解的設定中，由學生產生的嘗試。 | 任務獎勵。 |
| **On-policy 蒸餾** | 目前學生的嘗試。 | 教師在學生產生的前綴處給出的 token 機率。 |

SFT 描述的是訓練方法；蒸餾描述的是從教師轉移知識。以教師產生的示範做 SFT，本身就是蒸餾。它與圖中 on-policy 方法的差別，在於訓練軌跡的來源與提供的回饋。請見[蒸餾與 on-policy 學習](distillation-and-on-policy-learning.md)與[獎勵與相對優勢](rewards-and-relative-advantages.md)。

訓練階段是模型開發各時期的名稱；這些方法可以在同一個時期內搭配使用。如果只把同樣的示範當成提示詞上下文重複使用，並不會更新模型權重。請見[少樣本示範](few-shot-demonstrations-and-bootstrapping.md)與[選擇最佳化策略](lm-programs-and-optimization.md#choose-and-combine-strategies)。

## 代理人資料把環境與訓練方法連結起來

[第 11 講：代理人資料的類型](../lectures/11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18)說明同一個環境如何提供許多 rollout（[PDF 第 13-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=13)）。把其中的軌跡精選成示範輸出，可以用於 SFT；為嘗試評分，則為強化學習提供獎勵。環境是用來進行嘗試的設置，本身並不是有紀錄的解答。

在圖解的 SFT 設定中，代理人輸出的 token 是預測目標，指示與工具結果則是這些預測的條件。損失遮罩讓僅作為上下文的 token 不直接計入預測損失，但不會讓模型讀不到它們。請見[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。如何建構練習環境，請見[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

## 為什麼對代理人重要

打造代理人的人應該知道，哪些行為可能來自模型訓練，哪些必須由周邊系統提供：工具、上下文、驗證與核准。打造代理人不需要訓練新模型。訓練階段可以解釋模型的部分長處與限制，但不能取代應用程式層級的評估。

## 檢查你的理解

如果某個模型能寫出流暢的文章，卻難以遵守工具呼叫的契約，哪個訓練階段與遵循指示的行為最直接相關？你仍會把哪些檢查留在模型之外？
