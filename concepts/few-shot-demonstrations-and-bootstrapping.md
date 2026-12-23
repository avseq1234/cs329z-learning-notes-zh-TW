# 少樣本示範與 bootstrapping

**課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [PDF 第 13-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=13)和[第 27-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=27)

## 核心問題

如何為模型選擇有用的詳解範例？如果資料集只有最終答案，這些範例又能從哪裡來？

## 示範是上下文，不是權重更新

一個 **shot** 就是提示詞中一個完整的範例。一組輸入與答案，能展示任務和回應格式；詳解範例還可能包含模型產生的推理。要回答的新問題並不算另一個示範。少樣本提示（few-shot prompting）在生成過程中使用這些範例，不改變目標模型的權重（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=14)）。

範例的選擇和排序都是設計選擇。同樣的示範換個順序，可能產生不同的預測。課堂介紹的排序研究，使用探測集比較候選的順序，而不是假設所有排列的效果都一樣好（[PDF 第 15-18 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=15)）。

這項研究區分了**全域熵**（global entropy）和**局部熵**（local entropy）：前者是預測標籤在各個探測輸入之間的分散程度；後者是針對個別輸入，模型在各標籤之間的不確定性，再對整個集合取平均。它選擇排序的訊號，並沒有把探測標籤當成正確答案使用。這些以預測為基礎的訊號並不等於準確率：有信心的答案可能是錯的，多樣的預測也不一定正確。例子見[課堂導讀](../lectures/09-optimization.md#global-versus-local-entropy-without-the-formulas)。

## 自助產生候選的詳解範例

DSPy/MIPROv2 的模式會產生推理和輸出，再用任務指標過濾各次嘗試（[PDF 第 21-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=21)、[第 27-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=27)）；這就是 bootstrapping：

1. 讓輸入通過 [LM 程式](lm-programs-and-optimization.md)。
2. 依任務要求為產生的輸出評分。
3. 把通過的輸入、推理說明和答案保留為候選示範。
4. 搜尋示範的各種組合，並評估得到的程式。

例如，Iris 的逐步說明中，保留了一筆包含花朵測量值、模型產生的推理說明和品種答案的紀錄。原始標籤用來評估這次嘗試；產生的推理說明，則補上了只有標籤的資料集所缺少的解題過程。

通過只能確立指標所檢查的內容。品種答案正確，並不能驗證推理說明中的每個陳述。也要區分放在提示詞中閱讀的示範，和用來為設定好的程式評分的評估輸入。

<a id="what-happens-to-a-retained-trace"></a>

## 保留下來的紀錄會怎麼用？

成功的紀錄可以成為提示詞上下文，也可以成為訓練資料。DSPy 只把它用作上下文，模型權重保持固定。[PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=20)介紹的 STaR，則還把收集到的範例用於微調。這項區別見[蒸餾與 on-policy 學習](distillation-and-on-policy-learning.md)；如何在搜尋示範的同時也搜尋指示，見[反思式提示詞最佳化](reflective-prompt-optimization.md)。

**實務延伸：** 請保留獨立的評估案例，不要把每個案例都用來產生或選擇示範。在反覆用於選擇的案例上表現較好，並不能確立泛化能力。

## 檢查你的理解

模型產生的解釋，經由一個錯誤的中間主張得到正確的最終答案。只看答案的指標會保留它嗎？把這筆保留下來的紀錄放進提示詞，和用於 SFT，會有什麼不同？
