# 獎勵與相對優勢

**課程來源：** [第 9 講：強化學習](../lectures/09-optimization.md#reinforcement-learning-learn-from-the-students-attempts) | [PDF 第 80-95 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=80)

**其他課程來源：** [第 12 講：DAPO 與難度選擇](../lectures/12-data-selection-and-quality.md#dapo-why-equal-rewards-give-no-within-group-learning-signal) | [PDF 第 25-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)

## 核心問題

學生模型一次嘗試的分數，如何變成訓練權重的訊號？GRPO 又為什麼要比較成組的嘗試？

## 獎勵與優勢回答不同的問題

在強化學習中，學生模型產生一次嘗試，並依結果獲得**獎勵（reward）**。訓練會調整它的策略，以提高期望獎勵（[PDF 第 81-82 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=81)）。獎勵可能來自學習而得的模型；結果可以驗證時，也可能來自以程式實作的檢查器。

**優勢（advantage）** 表示相對於基準線的表現：這次取樣到的行為，比預期更好還是更差？獎勵是分數；優勢則協助決定策略更新的方向。兩者都不保證檢查器掌握了真正想要的任務。

<a id="ppo-use-a-learned-value-baseline"></a>

## PPO：使用學習而得的價值基準線

圖中的 PPO 設定使用策略、凍結的參考模型、凍結的獎勵模型，以及訓練中的價值模型（[PDF 第 83-87 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=83)）。價值模型會在中間的各個前綴估計預期的未來報酬。獎勵與價值估計再用來計算廣義優勢估計（generalized advantage estimation）。

課堂指出，這些角色與 token 層級的計算會帶來記憶體與運算負擔。它所說的四個模型，描述的是圖中設定，並非所有實作都必須如此。

<a id="grpo-derive-the-baseline-from-a-group"></a>

## GRPO：從一組嘗試得出基準線

GRPO 為同一任務取樣多個回應並評分，不需要另外訓練價值模型，就能計算相對優勢（[PDF 第 88-92 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=88)）。圖中的序列層級公式是：

```text
優勢 = (回應獎勵 - 組平均獎勵) / 組標準差
```

**實務延伸：示意的一組資料。** 獎勵 `0, 0, 1, 1` 的平均值是 0.5。獎勵較高的回應得到正的優勢，較低的得到負的優勢。如果獎勵全部相同，就沒有組內對比；標準差為零時也需要特別的數值處理。這是相對比較，不是新的獨立正確性測試。

拿掉價值模型可以省下它的負擔，但取樣並評估多次嘗試仍要耗費資源。在圖中的版本裡，回應層級的優勢會套用到其中所有 token 位置；token 機率仍然會參與更新。

## 受控更新的兩個錨點

[PDF 第 93 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=93)的目標函數區分：

- **舊策略：** 取樣出這些回應的策略。機率比與截斷（clipping）會限制更新相對於它的幅度。
- **參考策略：** KL 懲罰所使用的比較分布，用來避免過度偏移。

序列層級的獎勵，並不代表不再需要 token 層級的機率計算。課堂的 PPO/GRPO 圖標明出自 [DeepSeekMath](https://arxiv.org/abs/2402.03300)；其後的基準測試比較，只涉及所展示的模型與任務，不涵蓋所有強化學習應用。

## 獎勵定義了所衡量的目標

**實務延伸：** 只根據不完整測試給予的程式碼獎勵，可能偏袒漏掉迴歸問題的改動。只根據參數是否有效給予的調查獎勵，則可能漏掉沒有依據的建議。在把分數當成學習目標之前，要先評估檢查器與重要的失敗案例。請見[評估工具使用](evaluating-tool-use.md)、[結構化輸出與驗證](structured-output-and-validation.md)，以及[LM 程式與最佳化](lm-programs-and-optimization.md)。

## 相對分數較好，仍可能偏向捷徑

[第 11 講的獎勵作弊例子](../lectures/11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score)說明，如何透過外洩的修正或操弄執行來取得高分，而不是完成預期的修復（[PDF 第 60-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)）。相對優勢是依所選訊號比較各次嘗試，並不會獨立驗證該訊號。因此，即使優勢計算完全按設計運作，被鑽漏洞的檢查器仍可能偏袒錯誤行為。

改善任務與改善其代理指標的區別，以及為什麼針對監控器最佳化可能讓失敗更難偵測，請見[獎勵作弊與代理目標](reward-hacking-and-proxy-objectives.md)。

<a id="relative-advantages-make-task-selection-policy-dependent"></a>

## 相對優勢讓任務選擇取決於策略

第 12 講的 DAPO 例子把獎勵變化與批次建構連結起來。全部成功或全部失敗的組，都沒有組內獎勵對比，所以動態取樣會捨棄它們並繼續取樣，直到有足夠多能提供資訊的組（[PDF 第 25-27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)）。這談的是圖中組內相對方法的獎勵驅動更新，不是所有可能的強化學習損失。

LEGO-RL 同樣會篩選模型有時能解出的任務。隨著策略進步，獎勵分布會改變，同一個任務池可能產生更多沒有變異的組（[PDF 第 28-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)）。數學上再正確的優勢計算，也無法找回取樣獎勵中不存在的對比。取樣成本與何時更新練習任務，請見[任務難度與自適應課程](task-difficulty-and-adaptive-curricula.md)。

## 檢查你的理解

如果 GRPO 一組中的每個回應都得到相同獎勵，缺少了什麼有用的對比？如果獎勵忽略安全需求，正的相對優勢能證明該需求已滿足嗎？
