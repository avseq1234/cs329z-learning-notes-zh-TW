# 檢索評估與答案依據

**課程來源：** [第 3 講：檢索與衡量](../lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54) | [PDF 第 45-46 與 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=45)

## 核心問題

對的證據有沒有送到模型手上？那份證據是否真的支持答案？

<a id="evaluate-the-stages-separately"></a>

## 分階段評估

先準備測試問題，並標註預期的一個或多個來源，以及預期的行為：回答、承認證據不足，或升級處理。題目要包含確切的詞彙、換句話說、答案散布在多個段落、最近的更新，以及超出文件集範圍的問題。

| 檢查 | 它告訴你什麼 |
| --- | --- |
| **Hit@k / Failed@k** | 前 `k` 名中，是否至少出現一個所需的段落，或一個都沒有。 |
| **Recall@k** | 所有需要的段落中，有多少比例進入前 `k` 名；答案需要多個來源時很重要。 |
| **MRR 或 nDCG** | 相關段落的排名是否夠前面，能派上用場；nDCG 可以納入分級的相關性。 |
| **答案與引用審查** | 最終的主張是否正確、完整，並有所引段落支持。 |

這些檢查回答的是不同的問題。正確的段落可能出現在前幾名，卻沒有用到。答案可能引用了那個段落，提出的主張卻不受它支持。文件集裡**根本沒有答案**時，檢索器仍可能回傳現有段落中排名最高的那個。排名是相對於其他候選而言，不能證明問題有答案。請測試無法回答的案例，並定義退路，而不是硬擠出看似合理的答案。

[第 4 講開場的兩項實驗](../lectures/04-tool-use.md#what-rag-still-cannot-guarantee)說明了為什麼這些檢查必須分開。隨著檢索的段落增加，檢索器的召回率持續上升，答案準確率卻在大約 10-20 個段落之後趨於平緩（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=7)）。在引用研究中，YouChat 的主觀實用性與流暢度評分最高，但它產生的句子只有 11.1% 完全受到引用來源支持（[PDF 第 8-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=8)）。

比較改動時，請使用相同的來源文件、問題與答案要求。把排名最前的結果、來源識別碼、提示詞上下文與最終引用都保留在執行紀錄（trace）中；否則答案出錯時，很難判斷是檢索、上下文組裝還是生成的問題。如果工作流程使用固定的工具查詢而不是文件搜尋，對應的評估則要檢查必要的證據、查詢參數、最終分析，以及缺少證據時的行為。

<a id="memory-adds-retention-and-downstream-action"></a>

## 記憶多了保留與下游動作

第 7 講的[記憶評估](../lectures/07-agent-memory-architectures.md#part-4-evaluating-agent-memory-pdf-pages-67-94)把這些問題延伸到跨工作階段的情況。LoCoMo 把檢索召回率與答案品質分開（[PDF 第 73 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=73)）；MemoryArena 評估任務是否完成，同時提醒最終的失敗可能源自記憶之外（[PDF 第 88-92 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=88)）。

**實務延伸：** 使用者偏好改變時，可以分四個階段診斷：系統有沒有保留或更新它？它有沒有進入提示詞？模型有沒有正確解讀？最後的動作有沒有滿足任務？檢索成功，並不能確立後面的階段。請記錄相關的中間證據，並在相同的模型與任務設定下比較不同配置。保留階段請見[記憶更新與遺忘](memory-updates-and-forgetting.md)；事實正確性之外的相關性與揭露檢查，請見[個人記憶的適當使用](appropriate-use-of-personal-memory.md)。

## 檢查你的理解

正確的政策段落排在第 2 名，但答案引用了排名第 1 的運送段落，並給出錯誤的退款時間。哪一項檢索指標可能仍然好看？還需要什麼檢查才能揭露這個失敗？
