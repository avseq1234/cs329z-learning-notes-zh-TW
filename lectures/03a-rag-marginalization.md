# 對檢索到的段落做邊際化

**貢獻者：** [@Lung-Yu](https://github.com/Lung-Yu)
**課程連結：** [第 3 講，PDF 第 16-17 頁][lecture-slides]；[第 3 講：原始 RAG 公式多了什麼](03-rag-and-agents.md#what-the-original-rag-formulation-adds)。
**主要論文：** Lewis et al., [*Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*][rag-paper], NeurIPS 2020。

以下投影片編號使用 PDF 頁碼。

**閱讀時間：** 約 5 分鐘。

## 核心問題

原始 RAG 模型會對檢索到的前 K 個段落求和（[PDF 第 16 頁][p16]），並以最小化正確答案的負邊際對數概似來訓練（[PDF 第 17 頁][p17]）。沒有任何訓練範例說明哪個段落才是正確的。這個目標如何仍能教會檢索器哪些段落有幫助？如果系統改為把前 K 個段落全部放進一個提示詞，又放棄了什麼？

## 把段落加總消去

第 16 張投影片把檢索器 `p(z | x)` 與生成器 `p(y | x, z)` 結合如下：

```text
p(y | x) ≈ Σ_{z ∈ top-K} p(z | x) · p(y | x, z)
```

用投影片的話說：「依檢索器認為該段落有多可能，為每個段落的答案加權。」

**實務延伸：完整範例。** 以課堂的辦公時間問題為例（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=10)），假設 K = 3，每格存放兩個候選答案的 `p(z | x) · p(y | x, z)`。為了簡化，段落 2 給「Wednesday」的機率為零，段落 3 給「Thursday 9am」的機率為零。

| 段落 `z`（權重 `p(z \| x)`） | 「Thursday 9am」 | 「Wednesday」 |
| --- | --- | --- |
| 段落 1（0.6） | 0.6 × 0.7 = 0.42 | 0.6 × 0.3 = 0.18 |
| 段落 2（0.3） | 0.3 × 0.5 = 0.15 | 0 |
| 段落 3（0.1） | 0 | 0.1 × 0.9 = 0.09 |
| **邊際：`p(y \| x)`** | **0.57** | **0.27** |

每一欄的總和寫在表格的邊緣，就是該答案的總機率。段落經加總消去，只留下答案。剩下的 0.16 屬於未列出的答案。**硬選擇**（hard selection）只會根據段落 1 回答；邊際化（marginalization）則把段落 3 對「Wednesday」的支持保留在總和中。

## 為什麼沒有段落標籤，檢索器仍能學習

論文使用問答配對訓練，「對於應該檢索哪份文件，沒有任何直接監督」（[Lewis et al., 第 2.4 節][rag-paper-pdf]）。它也限制了訓練的對象：重建索引成本很高，所以段落編碼器與索引保持固定，只微調問題編碼器與 BART 生成器。檢索器是透過改變問題的編碼方式來學習，而不是移動段落。

**實務延伸：訊號從哪裡來。** 這項推導不在投影片中。把 `p(z | x)` 視為檢索器分數 `s_z` 在 K 個段落上的 softmax。對損失 `L = −log p(y | x)`：

```text
∂L / ∂s_z = p(z | x) − p(z | x, y)，   其中 p(z | x, y) = p(z | x) · p(y | x, z) / p(y | x)
```

第二項是**後驗機率（posterior）**：知道正確答案之後，段落 `z` 能解釋該答案多少。梯度下降會提高後驗機率超過檢索器權重的段落，並降低其他段落。

假設範例中的訓練標籤是「Wednesday」，也就是模型目前答錯。此時 `p(y | x) = 0.27`，後驗機率約為 0.67、0 與 0.33。對照 0.6、0.3 與 0.1 的權重，段落 3 上升最多，段落 2 下降，段落 1 幾乎不動。答案揭示了哪些段落支持它。如果採硬選擇，損失只會包含段落 1，也就沒有任何力量把段落 3 往上推。

同一個公式也設下限制：只有檢索到的段落，才會從這個範例得到直接的學習訊號，所以漏掉的證據無法直接教檢索器它為什麼會有幫助。問題編碼器是共用的，因此更新仍會改變前 K 名以外段落的分數，而那些段落之後可能進入檢索結果。論文從預訓練的 DPR 檢索器開始（[第 2.2 節][rag-paper-pdf]）。它的消融支持學習式檢索：凍結檢索器後，Natural Questions 開發集的完全相符率，在 RAG-Sequence 從 44.0 降到 41.2，在 RAG-Token 從 43.5 降到 37.8（[表 6][rag-paper-pdf]）。

## RAG-Sequence 與 RAG-Token

第 16 張投影片列出兩種變體。論文中的公式，差別只在求和與連乘的順序（[第 2.1 節][rag-paper-pdf]）：

```text
RAG-Sequence:  p(y | x) ≈ Σ_z p(z | x) · Π_i p(y_i | x, z, y_<i)
RAG-Token:     p(y | x) ≈ Π_i Σ_z p(z | x) · p(y_i | x, z, y_<i)
```

| | RAG-Sequence | RAG-Token |
| --- | --- | --- |
| **段落使用方式** | 一個段落支持整個答案，再為 K 個答案加權。 | 每個 token 可以取用不同的段落。 |
| **解碼** | 每個段落做一次集束搜尋（beam search），再跨段落計分（[第 2.5 節][rag-paper-pdf]）。 | 一次標準的集束搜尋。 |

## 實務延伸：使用託管模型時有什麼不同

精確的邊際化需要每個段落的 `p(y | x, z)`：每個段落各執行一次生成器，還要能為整個答案計分。許多託管的聊天 API 只傳回生成的文字，最多再加上所生成 token 的對數機率，所以往往做不到。常見的設計是把前 K 個段落全部放進一個提示詞，只呼叫模型一次。這會改變三件事：

- 模型一起閱讀所有段落，而不是分別依每個段落作答。
- 檢索器的機率不再為結果加權，改由段落的順序與位置影響結果；在很長的提示詞中，有用的段落可能遭到忽略（[第 3 講：迷失在中間](03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)）。
- 檢索器與生成器不再一起訓練，所以上述訊號永遠不會到達檢索器。

為每個段落各呼叫一次模型，再用檢索分數為答案加權，可以找回部分效果。這需要呼叫生成器 K 次；總成本取決於輸入與輸出長度及計價方式。

## 檢查你的理解

1. 訓練標籤為「Wednesday」時，在只選第一名的硬選擇（top-1）與邊際化之下，段落 3 分別會收到什麼訊號？
2. 某個系統把前 5 個段落放進一個提示詞。它不再使用第 16 張投影片公式中的哪個量？改由什麼決定每個段落的影響？

## 資料來源

- [第 3 講投影片][lecture-slides]，PDF 第 10 與 16-17 頁。
- Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., and Kiela, D., "[Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks][rag-paper]," NeurIPS 2020. 第 2.1-2.5 節與表 6 引自 [arXiv v4][rag-paper-pdf]。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=16
[p16]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=16
[p17]: https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=17
[rag-paper]: https://arxiv.org/abs/2005.11401
[rag-paper-pdf]: https://arxiv.org/pdf/2005.11401v4
