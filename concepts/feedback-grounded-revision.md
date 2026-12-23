# 以回饋為依據的修訂

**課程來源：** [第 6 講：Reflexion 與 CRITIC](../lectures/06-agent-design-patterns-and-scaffolds.md#reflexion-use-feedback-on-the-next-attempt) | [PDF 第 37-42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=37)

**其他課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69)和[用代理人做最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116)

## 核心問題

什麼時候再試一次能改善代理人的答案或動作？又是什麼讓回饋值得信任？

<a id="a-revision-needs-a-signal"></a>

## 修訂需要訊號

在 **Reflexion** 中，行動者嘗試任務，評估者提供回饋，反思步驟則為下一次嘗試記下簡短的教訓（[PDF 第 37-40 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=37)）。這個教訓會放進代理人的上下文；每次嘗試後並不會更新模型的權重。只要評估者能找出下一次嘗試可以處理的真實失敗，這個迴圈就有用。

沒有新證據，只要求模型重新考慮自己的答案，效果較弱。課堂關於自我修正的提醒顯示，在所引用的研究中，這種第二意見可能讓結果更差（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=41)）。**CRITIC** 使用搜尋或計算機等外部檢查，讓批評有所依據，再進行修訂（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=42)）。經過檢查的結果可以指出具體的錯誤；單憑一段流暢的批評，無法確立錯誤真的存在。

加入修訂迴圈之前，先指明它的**訊號**（什麼證據顯示有問題）、**範圍**（可以改變什麼）和**停止條件**（何時接受、升級處理或結束）。如果迴圈反覆評判自己的輸出，卻沒有獨立的訊號，就可能強化錯誤，並花費更多 token 而沒有改善任務。[LM 程式與指標導向的最佳化](lm-programs-and-optimization.md)中關於指標的提醒在此同樣適用：回饋只能針對它實際檢查的內容引導改進。

## 教訓可以變成可重複使用的記憶

第 7 講把 Reflexion 重新解讀為[反思式記憶整併](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56)：一次嘗試的回饋產生反思文字，供之後的嘗試使用（[PDF 第 51-52 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=51)）。Generative Agents 也會把較高層次的反思，與觀察和計畫一起儲存（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=54)）。

重複使用教訓，會讓它的影響超出單次修訂，所以要把教訓和它的證據區分開來。對失敗嘗試的解釋即使聽起來合理，也可能是錯的。[觀察與推論出的記憶](observations-and-inferred-memories.md)說明了這項區分，以及保留沒有依據的結論有什麼風險。

## 要修訂一次嘗試，還是最佳化可重複使用的系統？

回饋可以在不同範圍影響不同的產物：

| 範圍 | 修訂的是什麼？ | 需要什麼證據？ |
| --- | --- | --- |
| **目前的任務嘗試** | 這項任務的答案、計畫或下一次嘗試。 | 能揭露下一次嘗試可處理之問題的回饋，如 Reflexion 或 CRITIC。 |
| **可重複使用的提示詞設定** | 跨任務使用的指示或示範。 | 在任務範例上對候選做的評估；見[反思式提示詞最佳化](reflective-prompt-optimization.md)。 |
| **可重複使用的實作** | Harness 程式碼或其他實驗目標。 | 實際執行過的實驗、保留下來的版本，以及有意義的結果檢查；見[代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md)。 |

這些範圍可能重疊：從一次失敗得到的教訓，可能提示某項可重複使用的變更。**實務延伸：** 修好那個案例，是關於那個案例的證據，不足以確立廣泛套用的變更對其他任務也有幫助。請保留原始證據、測試相關的回歸項目，並把用來選擇候選的案例和最終評估分開。這些修訂範圍，本質上都不需要更新代理人 LLM 的權重。

## 與實務的連結

[警示調查實務筆記](../field-notes/alert-investigation.md)描述了一項計畫：把人的回饋轉成案例，用來檢查必要的證據、參數和最終分析。比起籠統地要求再試一次，這能提供更具體的訊號。這個評估迴圈是提議中的工作，不是測量結果，也不代表該系統實作了 Reflexion。

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)檢視了一個已發表的迴圈：它把從業人員的更正和正式環境的執行紀錄，轉成經過審查的發現、有針對性的評估、回歸檢查和候選程式碼變更，所以回饋修訂的是可重複使用的實作，而不是單次任務嘗試。作者主張，在系統依回饋做最佳化之前，應該先裁定回饋，因為「判定原本的輸出有誤，需要背景資訊和合適的審查者」。作者也建議另外保留評估案例，用來判斷反覆最佳化之後的泛化能力，這和本頁實務延伸所做的區分相同。該筆記依據的是已發表的文章，不是實作稽核；它提議的檢查是作者的問題，不是在實作中查證過的控制措施。

還有更多實務筆記在問：什麼證據支撐一項更正？

- 在[推論歸屬實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#approach-and-evidence)中，代理人在一次批次更正時重讀了會議逐字稿，把推論出的行動者從一個組織改到另一個組織。代理人「有時間戳記，也有在文法上站得住腳的解讀」，但作者的第一手知識補上了新解讀漏掉的指涉對象：一個聯合團隊。
- 在[遮蔽實務筆記](../field-notes/redaction-rules-and-downstream-extraction.md#approach-and-evidence)中，一位工程師回報，某項修正讓作者的小型樣本集中一些必要的機構地址變得可讀，但結構類似的頁面仍有部分遭到遮蔽。作者把仍然失敗的頁面視為「比保證提示詞已更新更有用的回饋」，並會把改善的頁面和失敗的頁面一起保留為回歸案例。

這些是貢獻者的經驗，不是課程範例。

## 檢查你的理解

代理人呼叫規定的工具之後，給出自信的建議。第二次模型呼叫說這項建議看起來不錯，但有人發現證據支撐的是另一個結論。什麼樣的回饋會讓重試更有用？
