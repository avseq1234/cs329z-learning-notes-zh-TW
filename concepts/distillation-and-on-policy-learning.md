# 蒸餾與 on-policy 學習

**課程來源：** [第 9 講：權重最佳化](../lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [PDF 第 74-79 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=74)與[第 96-104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=96)

## 核心問題

模仿教師示範的解答，與在學生自己的嘗試上接受教師指引，有什麼不同？

<a id="sft-and-distillation-overlap"></a>

## SFT 與蒸餾有重疊

**監督式微調**（SFT）以示範中的參考 token 或動作來訓練。**蒸餾**（distillation）把教師模型的行為轉移到學生。因此，以教師產生的解答做 SFT，就是一種序列層級的蒸餾。SFT 也可以使用人類撰寫的範例，所以並非所有 SFT 都必然是模型對模型的蒸餾。

OpenThoughts-Agent 與 FireAct 說明了如何蒐集與篩選教師軌跡，用來微調學生（[PDF 第 74-79 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=74)）。它們的範例可以包含推理與工具使用的序列。如果改把同樣的紀錄當成提示詞中的少樣本範例，就不會更新權重；請見[示範與 bootstrapping](few-shot-demonstrations-and-bootstrapping.md)。

## 訓練上下文來自誰的軌跡？

**策略**（policy）根據上下文選擇下一個 token 或動作。**On-policy** 學習從學生目前的策略取樣嘗試。**Off-policy** 的示範訓練則使用其他來源的軌跡，例如教師的，而不是目前學生的。

| 課堂展示的設定 | 軌跡來源 | 回饋 |
| --- | --- | --- |
| **教師產生的 SFT** | 蒐集來的教師解答。 | 要模仿的參考 token。 |
| **強化學習** | 學生的嘗試。 | 任務獎勵；請見[獎勵與相對優勢](rewards-and-relative-advantages.md)。 |
| **On-policy 蒸餾** | 學生的嘗試。 | 教師在學生產生的前綴處給出的 token 機率。 |

**前綴**（prefix）是某個 token 之前已產生的歷史。在 on-policy 蒸餾中，教師以學生的歷史為條件來評估 token，其中包括教師自己解題時可能不會犯的錯誤（[PDF 第 97-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=97)）。這樣就能在學生實際走到的狀態上提供指引。

圖中的損失在學生取樣的回應上，以學生對教師的 KL 散度比較學生與教師的機率，並更新學生的權重。教師只以文字給出的評論，與這種設定使用的 token 機率是不同的訊號。

## 為什麼這個區別很重要

**實務延伸：以學習作比喻。** 教師產生的 SFT 像是研讀專家寫好的解題過程；on-policy 蒸餾像是專家在你自己的作答上給予指引。兩者都會轉移知識，但在這項比較中，只有後者以學生目前的嘗試作為軌跡來源。

課堂的算術範例對照了強化學習的單一最終獎勵，與教師在許多 token 位置給出的指引（[PDF 第 98-99 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=98)）。密集的指引可以區分局部決策，但教師給出的機率並不是事實正確性的獨立證明。課堂回報的效率比較只適用於其實驗，不是普遍的排名。

[課堂引用的說明文章](https://thinkingmachines.ai/blog/on-policy-distillation/)進一步闡述了這個機制。訓練階段的背景請見[訓練階段](training-stages.md)；如何選擇方法請見 [LM 程式與最佳化](lm-programs-and-optimization.md)。

## 教師的表現與教學價值是兩回事

[第 11 講的教師消融實驗](../lectures/11-what-data-do-agents-need.md#training-trends-specialization-collapse-and-teacher-choice)比較了以不同教師的軌跡訓練出的學生（[PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=74)）。在該設定中，GPT-5.3-Codex 的示範得到的學生結果，比 GLM-4.7 的示範更差，儘管前者的解題表現更強。表格衡量的是下游學生的行為，不只是教師的準確率。

因此，選擇教師時必須衡量學生從示範中學到了什麼。回報的排序並未確立普遍最佳的教師，也未確立差異的原因。請把這一點與 on-policy／off-policy 的區別分開看：選擇哪個教師，與訓練前綴來自何處，回答的是不同的問題。範例與標註如何產生，請見[合成示範與資料出處](synthetic-demonstrations-and-data-provenance.md)。

## 檢查你的理解

某個教師在學生開始訓練之前產生了 10,000 份解答。以這些解答做 SFT，會只因為它是蒸餾就變成 on-policy 嗎？如果教師改為在目前學生產生的前綴處為 token 評分，有什麼改變？
