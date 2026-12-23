# 反思式提示詞最佳化

**課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [PDF 第 23-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=23)；[第 5 講：DSPy](../lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51)

## 核心問題

量測結果和模型產生的回饋，如何改善可重複使用的提示詞，而不只是修改一個答案？

<a id="propose-evaluate-and-select"></a>

## 提議、評估、選擇

反思式提示詞最佳化（reflective prompt optimization）利用先前嘗試的資訊提出候選指令，再執行任務來評估它們。目標模型的權重可以保持固定。對提議的提示詞做出令人信服的解釋，並不能證明它有效；提供這項訊號的是評估。請見[LM 程式與指標導向的最佳化](lm-programs-and-optimization.md)。

本講比較了幾種機制：

| 方法 | 如何提議或選擇變更 |
| --- | --- |
| **OPRO** | 模型看到先前的指令和量測分數，再提出另一條指令（[第 24-25 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=24)）。 |
| **MIPROv2** | 提出有依據的指令，並搜尋它們與自助產生示範的組合（[第 26-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=26)）。 |
| **TextGrad** | 讓文字回饋沿著系統往回傳，直到促成輸出的那些提示詞（[第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=64)）。 |
| **GEPA** | 利用執行回饋修訂候選、保留在不同任務上互補的長處，並能合併各模組的改進（[第 65-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=65)）。 |

TextGrad 的文字梯度是以語言表達的回饋，不是穿過任意工具的數值導數。GEPA 圖示的 Pareto 選擇關乎各任務上的表現，不一定是指成本與品質之間的前緣。

<a id="grounding-and-search-beliefs-in-miprov2"></a>

## MIPROv2 中的依據與搜尋信念

**提供依據**（grounding）是指給負責提議指令的模型相關的任務背景：程式與資料摘要、成功的執行紀錄，以及撰寫提示詞的訣竅。提議模型負責寫指令；之後任務模型會收到選定的指令、示範和任務輸入。即使背後使用同一個 LLM，兩者仍是不同的角色。

**指令**描述期望的行為。**示範集**則展示該行為的完成範例。搜尋評估的是兩者的組合，而不只是單獨評估每條指令或每個範例。請見[少樣本示範與 bootstrapping](few-shot-demonstrations-and-bootstrapping.md)。

**搜尋信念**（search beliefs）是最佳化器根據觀察到的分數，目前對哪些設定有希望的估計。MIPROv2 的貝氏代理模型（surrogate model）引導接下來的實驗，並隨評估結果到來而更新。這些估計不是任務 LLM 的權重，也不是它對答案的信心。小批次評估可以減少每次試驗的工作量；定期的完整評估則提供更廣泛的比較。

## 限定改進主張的範圍

本講的基準測試結果，是針對所示設定的證據，不是通用排名。**實務延伸：** 把用來提議和選擇的案例，與最終評估分開；除了平均分數，也檢查失敗類別；並把搜尋成本和每次都要付出的提示詞長度納入考量。最佳化器無法確認指標中遺漏的要求。

關於「重試一項任務」與「改善可重複使用的設定」之間的差別，請見[以回饋為依據的修訂](feedback-grounded-revision.md)。關於編輯程式碼的實驗迴圈，請見[由代理人驅動的最佳化](agent-driven-optimization-loops.md)。

## 檢查你的理解

負責提議指令的模型寫出了流暢的修訂版，任務分數卻下降了。該用什麼證據決定是否保留它？搜尋在那次試驗後更新信念時，任務模型的權重有改變嗎？
