# 注意力與可用的上下文

**課程來源：** [第 2 講：語言模型架構](../lectures/02-llms-for-builders.md#part-2-language-model-architecture-slides-24-91) | [PDF 第 28-91 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)

## 核心問題

語言模型如何使用先前的文字？某個細節明明放得進上下文視窗，為什麼模型仍可能難以掌握？

<a id="the-idea"></a>

## 概念

僅含解碼器的 Transformer 把 token 轉成向量、加入位置資訊，再送過重複堆疊的區塊。在每個區塊中，**因果自注意力**（causal self-attention）讓每個位置使用自己與較早位置的資訊，但不能使用未來的。課堂的注意力圖以因果注意力遮罩呈現這項限制（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37)）；課程還用*遮罩*（mask）一詞指稱另外兩種機制，比較請見[三種遮罩有何不同](agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。目前位置的**查詢**（query）會與先前的**鍵**（key）比較，得到的權重決定如何組合它們的**值（value）**。模型再用最後的表示預測下一個 token（[PDF 第 28-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)）。

文字變長時會發生什麼，取決於架構：

| 設計 | 如何使用先前的 token | 主要取捨 |
| --- | --- | --- |
| 完整 softmax 注意力 | 可以把新位置直接與先前 token 的表示比較。 | 處理整個序列時，注意力運算量大致隨長度的平方成長；生成時的 KV cache 也會隨上下文變大。 |
| 線性注意力 | 使用壓縮過的滾動狀態，而不是直接回頭查看每個先前的 token。 | 可以減少注意力運算並使用固定大小的狀態，但在長歷史中可能失去細節。 |

課堂也展示了混用兩種做法的**混合**（hybrid）模型（[PDF 第 83-90 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=83)）。模型宣稱的上下文視窗，告訴你它能接受多少輸入，而不是它能多可靠地在輸入中找到並使用某項特定事實。位置的處理方式、訓練與架構，全都有影響。

## 為什麼對代理人重要

代理人可能累積工具結果、日誌與先前的決策。增加上下文，可以讓相關細節可供使用，但也可能提高延遲，並埋沒該細節。選擇模型時，應同時考慮上下文容量，以及模型在代理人實際執行的那類長歷史任務上的表現。至於該把什麼納入歷史，則是另一項選擇，請見[上下文工程](context-engineering.md)。

## 檢查你的理解

如果模型接受了一份很長的日誌，卻漏掉靠近開頭的一行重要內容，在斷定上下文視窗太小之前，你會先測試什麼？
