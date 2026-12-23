# 第 2 講延伸閱讀：從輸入 token 到下一個 token

**實務延伸。** 句子取自第 2 講。Token 嵌入、位置向量與投影規則都是為這次手算而編造的。所有得出的分數與機率都屬於這個玩具模型。我們在一個區塊中，追蹤一個注意力頭與它的殘差步驟。[句子，PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=8) · [Transformer 區塊，PDF 第 50–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)

**閱讀時間：** 約 5 分鐘。

## 1. 從課堂的一個句子開始

取 **「The class was about agents.」** 這個句子，給模型 **`The class was about`**。把每個單字與句點都當作一個 token。

## 2. 把 token 向量與位置向量相加

把 token 嵌入與位置向量逐元素相加，得到輸入列。[第 2 講，PDF 第 28–31 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28) · [Transformer 原始論文，§3.5](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=5)

| 位置與 token | Token 嵌入 | 位置向量 | 總和 |
| --- | ---: | ---: | ---: |
| 1 · `The` | `[0, 1]` | `[0, 0]` | `[0, 1]` |
| 2 · `class` | `[1, 0]` | `[1, 0]` | `[2, 0]` |
| 3 · `was` | `[-1, 1]` | `[1, 1]` | `[0, 2]` |
| 4 · `about` | `[1, -1]` | `[0, 2]` | `[1, 1]` |

## 3. 用 Q、K、V 讀取前綴

在這個範例中，Q 是第二個座標，K 是第一個座標，V 是整列。最後一個 token `about` 的 **Q = 1**，可以讀取全部四個位置。把它的 Q 乘上每個 K，再對分數套用 softmax。這裡的點積縮放因子是 `sqrt(1) = 1`。[第 2 講，PDF 第 33–40 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=33)

| `about` 可以讀取的位置 | K | 分數（`Q × K`） | 權重 | V |
| --- | ---: | ---: | ---: | ---: |
| `The` | 0 | 0 | 8.26% | `[0, 1]` |
| `class` | 2 | 2 | 61.03% | `[2, 0]` |
| `was` | 0 | 0 | 8.26% | `[0, 2]` |
| `about` | 1 | 1 | 22.45% | `[1, 1]` |

把每個 V 乘上它的權重，再把結果相加：

```text
0.0826 × [0, 1] + 0.6103 × [2, 0] + 0.0826 × [0, 2] + 0.2245 × [1, 1]
≈ [1.445, 0.472]
```

再加上原本的 `about` 列 `[1, 1]`，得到 **`[2.445, 1.472]`**。這次相加就是殘差步驟。

## 4. 預測下一個 token

在輸出層，以第一個數字作為 `agents` 的 logit，第二個數字作為 `.` 的 logit，其他四個 token 各為 0。以溫度 1 套用 softmax。

| 詞彙表候選 | Logit | 下一個 token 的機率 |
| --- | ---: | ---: |
| `agents` | 2.445 | 58.0% |
| `.` | 1.472 | 21.9% |
| `The`、`class`、`was`、`about` | 各為 0 | 各 5.0% |

貪婪解碼選擇 **`agents`**。第一次 softmax 把權重分配到**可見的位置**，這第二次則把機率分配到**詞彙表候選**。[第 2 講，PDF 第 18–22 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18) · [第 2 講，PDF 第 50–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)

## 5. 重複使用快取的鍵與值

**Prefill** 會保存提示詞的四組 K 與 V。選出 `agents` 之後，它的嵌入 `[-1, 2]` 與位置向量 `[1, 2]` 相加得到 `[0, 4]`。這個新的一列得出 **Q = 4**、K = 0、V = `[0, 4]`。

`agents` 對 `class` 使用同一個快取的 K，得到分數 `4 × 2 = 8`。用四組快取的鍵值與新的一組計算注意力，再把新的一組存起來供下一步使用。重複第 4 步，得到的 logit 約為 **`.` 的 4.020** 與 **`agents` 的 1.980**，因此貪婪解碼選擇句點。

**為什麼第一個 token 可能比較久？** 在選出 `agents` 之前，四個未快取的提示詞 token 全都要通過模型。建立 KV cache 是這一輪計算的一部分，此外還有注意力與每個區塊的其餘運算。[Prefill 與 decode，PDF 第 123 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123) · [KV cache 與延遲，PDF 第 133–135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133) · [Prefill、decode 與 KV cache](../concepts/prefill-decode-and-kv-cache.md)

**檢查你的理解。** 附加 `agents` 之後，要預測句點時用的是誰的 Q？哪些 K 與 V 可以從快取讀取？
