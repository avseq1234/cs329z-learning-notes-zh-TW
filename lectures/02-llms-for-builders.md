# 第 2 講：寫給開發者的 LLM

**課程教材：** [第 2 講投影片][lecture-slides] | [課堂影片](https://youtu.be/Vr1NzH8bT44) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** 不需要。本頁會從語言模型是什麼開始講起。

這堂課有五個部分：語言模型是什麼、語言模型架構、訓練、推論，以及代理人使用的 LLM。五個部分的草稿都已收錄在下方；本頁仍在審查中。

篇幅較短的概念指南：[注意力與可用的上下文](../concepts/attention-and-usable-context.md)；[訓練階段](../concepts/training-stages.md)；[前向傳播與反向傳播](../concepts/forward-and-backward-pass.md)；[Prefill、decode 與 KV cache](../concepts/prefill-decode-and-kv-cache.md)；[推論期擴展](../concepts/inference-time-scaling.md)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[上下文工程](../concepts/context-engineering.md)；[編碼器－解碼器架構史](../concepts/encoder-decoder-architecture-history.md)；[解碼策略史](../concepts/decoding-strategy-history.md)。

<details>
<summary>本頁如何引用資料來源</summary>

下方的投影片參照使用 PDF 頁碼，並連結到所引用的頁面。

有些內容來自講者的口頭說明，而不是投影片。這些內容會引用[課堂影片](https://youtu.be/Vr1NzH8bT44)並附上時間戳記連結，例如「課堂影片，52:13」。時間戳記來自影片的自動字幕，每行字幕的起始時間相隔約 8 秒（絕不超過 15 秒），因此所引用的內容會在連結時間之後的 15 秒內開始。由於字幕是機器產生的，含有辨識錯誤，口頭內容都經過改寫，只有簡短且不會誤解的片語才直接引用。

</details>

## LLM 技術堆疊

CS 329Z 雖然聚焦在 LLM 技術堆疊中應用層的代理人，但了解下面幾層，能幫助我們選擇模型，並配合模型的長處與限制來設計代理人系統。

![LLM 技術堆疊：應用（代理人、聊天機器人、RAG）建立在調適（微調、蒸餾、上下文學習、LoRA、從回饋中學習）之上；調適又建立在工程（分詞器、架構、預訓練、後訓練、強化學習、擴展定律、GPU kernel、分散式運算）之上。](../resources/llm-stack.svg)

<a id="part-1-what-are-language-models-slides-6-23"></a>

## 第 1 部分：語言模型是什麼？（投影片第 6-23 張）

### 對 token 序列建立的機率模型

語言模型會為一串 **token** 指派機率。依照機率的連鎖律，完整序列的機率，等於每個下一個 token 的機率相乘，而每個機率都以前面的 token 為條件（[投影片第 7-9 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=7)）：

```text
P(x1, x2, ..., xn) = P(x1) * P(x2 | x1) * ... * P(xn | x1, ..., x(n-1))
```

以投影片中的句子「The class was about agents.」為例，模型會根據已經看到的前綴，依序為每個 token 評分。把許多很小的機率相乘，會得到極小的數字，所以實作上通常改為把**對數機率**相加。這個恆等式很重要：即使應用程式要求的是答案、計畫或工具呼叫，模型當下預測的都是「下一個可能 token 的分布」。

### 為什麼有了模型就能生成

課堂對比了兩種模型：**判別式（discriminative）** 模型用來區分類別，**生成式（generative）** 模型則學習資料的分布（[投影片第 10-13 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=10)）。既然語言模型會提供下一個 token 的分布，我們就可以反覆選出一個 token、附加到前綴，再請模型給出下一個分布。這個迴圈就會生成文字（[投影片第 14-19 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=14)）。選出的 token 改變了前綴，因此也會改變後續所有預測。

<a id="decoding-is-a-design-choice"></a>

### 解碼是一項設計選擇

**機率分布如何變成文字？** 我們選擇一種**解碼方法**來挑出下一個 token，把它附加到文字後面，然後重複。例如，貪婪解碼（greedy decoding）總是選擇最可能的下一個 token，而取樣可能選到機率較低的。第一次的選擇改變了前綴，所以也會改變之後的所有預測。這就是為什麼從同一段起始文字出發，兩種方法可能產生不同的續寫。

最可能的下一個 token，不一定能產生最好的*完整序列*。課堂介紹了幾種把下一個 token 的機率轉成輸出的方式（[投影片第 18-22 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18)）：

| 方法 | 基本概念 | 要注意的取捨 |
| --- | --- | --- |
| 貪婪解碼 | 每一步都選最可能的 token。 | 簡單又快，但局部最好的 token 可能導向較差的續寫。 |
| 溫度（temperature） | 在選擇之前，調整下一個 token 分布的形狀。 | 數值較低時，機率集中在可能的 token；數值較高時，多樣性增加。 |
| Top-k 取樣 | 只從機率最高的 `k` 個 token 中取樣。 | 去除長尾，但即使分布特別尖銳或平坦，候選數量仍固定。 |
| Nucleus（top-p）取樣 | 從累積機率達到 `p` 的最小 token 集合中取樣。 | 候選集合的大小會隨分布調整。 |
| 束搜尋（beam search） | 保留多條高分的部分序列，並一起擴展。 | 能看得比單一局部最佳選擇更遠，但耗費更多時間與記憶體。 |

溫度改變的是方法偏好高機率 token 的程度，它本身並不會選出 token。**技術補充：** 溫度那張投影片說的是把機率除以 `T` 再重新正規化。在標準的解碼中，溫度是在 softmax 之前套用在 *logits* 上（等同於把機率取 `1/T` 次方，再重新正規化）。這就是為什麼降低 `T` 會讓分布變尖銳，而不是維持不變。

**實務延伸：溫度與 top-p。** 在一個簡化的分布中，A 與 B 一開始是 80% 與 20%。在 `T = 0.5` 時，把兩個機率平方，再把 0.64 與 0.04 除以總和 0.68，得到 A 約 94.1%、B 約 5.9%。

在 `top-p = 0.9` 時，A 的 94.1% 單獨就超過門檻，因此篩選後 A 占 100% 的機率。在 `T = 1` 或 `T = 2` 時，必須保留 B 才能達到門檻。圖中顯示的是篩選前的機率。

![top-p 門檻固定為 90% 時，T = 0.5 只保留 A；T = 1 與 T = 2 則同時保留 A 與 B。](../resources/lecture-02/temperature-and-top-p.svg)

在問答中，講者補充了幾點關於溫度的說明。投影片上顯示的數值並不是通用的界線：溫度是一個縮放因子，用來分散或集中分布，所以 5 這樣的特定數值沒有直接的意義（[課堂影片，11:51](https://youtu.be/Vr1NzH8bT44?t=711)）。被問到能不能在生成過程中改變溫度時，講者表示不太常見到這種做法，而且「一時之間」想不出它會讓 KV cache 失效的理由（[課堂影片，13:28](https://youtu.be/Vr1NzH8bT44?t=808)）。講者說，溫度通常不是學出來的：訓練時不會用到，一般是在之後使用模型時才設定，其中也包括強化學習，因為 rollout 是從模型取樣而來。講者給的理由是，溫度主要用於推論，所以沒有對應的梯度訊號（[課堂影片，14:29](https://youtu.be/Vr1NzH8bT44?t=869)）。它也會影響推理模型，為推理模型調整溫度是另一項設計決策（[課堂影片，15:37](https://youtu.be/Vr1NzH8bT44?t=937)）。

**技術補充：** 這兩項說法描述的是標準設定，不是數學上的限制。標準的 softmax 溫度要求 `T > 0`，當 `T` 趨近 0 時，極限就是貪婪解碼，所以缺少的是通用的上界。在標準的語言模型訓練中，取樣溫度是推論階段選定的超參數，不是被最佳化的參數。但它也可以是：`softmax(logits / T)` 對 `T` 可微，而溫度縮放（temperature scaling）這種校準方法會在驗證集上擬合單一的 `T`，就是既有的例子（[Guo et al., 2017, 第 4.2 節](https://proceedings.mlr.press/v70/guo17a/guo17a.pdf#page=6)）。

有人問，如果沒有要搜尋的目標，束搜尋要如何在各條路徑之間選擇。講者說這取決於任務：可以用外部驗證器或價值函數來引導選擇，例如數學題；也可以由語言模型自己往前看幾個 token，判斷某個序列的機率是否較高（[課堂影片，13:44](https://youtu.be/Vr1NzH8bT44?t=824)）。

[這部分的結尾投影片（第 22 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=22)從任務與預算的角度看待這些選擇：程式碼或數學這類可預測的輸出，通常適合較低的多樣性；創意寫作則可能受益於較高的多樣性。束搜尋也會花費更多運算與記憶體。這些是有待測試的傾向，不保證正確。

**這些方法是怎麼來的？** 課堂把這張表當作目前狀態的快照，並沒有解釋這個領域為什麼從一種方法轉向下一種。相關歷史請見[編碼器－解碼器架構史](../concepts/encoder-decoder-architecture-history.md)（從 1948 年的 Shannon 到 GPT-1，編碼與解碼為何會成為分開的步驟）與[解碼策略史](../concepts/decoding-strategy-history.md)（大約從 2016 年起，束搜尋為何讓位給 top-k 與 top-p）。

**實務延伸：** [推論與訓練演練](02b-inference-and-training-dry-run.md#2-inference-predict-then-select)用示意的 token 機率，逐步演算貪婪選擇、取樣、top-k、top-p 與溫度。

### 這對打造代理人的人有什麼啟示

這部分說明了，為什麼同樣的提示詞每次執行不一定產生相同的動作文字：生成取決於分布與解碼程序。但光是降低取樣的多樣性，並不能證明某個動作、參數或說明是正確的。這是從課堂所講的機制推導出的系統設計啟示；後面的部分會談到結構化 I/O 與上下文工程，屆時可以檢視更強的控制手段。

**學習檢核：** 如果代理人對同一個提示詞執行兩次，卻提出不同的工具呼叫，生成迴圈中的哪個環節可以解釋這個差異？如果改用貪婪解碼，兩次執行都回傳相同的呼叫，這是否表示該呼叫是正確的？

<a id="part-2-language-model-architecture-slides-24-91"></a>

## 第 2 部分：語言模型架構（投影片第 24-91 張）

<a id="transformer-and-decoder-in-plain-language"></a>

### 用白話解釋 Transformer 與解碼器

**Transformer** 是一種處理 token 及其關係的模型架構。它的核心機制是**注意力（attention）**，讓某個 token 的表示可以取用其他相關 token 的資訊。**純解碼器 Transformer（decoder-only Transformer）** 用這種架構來生成下一個 token：它讀取目前的文字，預測下一個 token 的分布，選出 token 後再重複。它的**因果（causal）** 注意力可以使用較早的 token，但不能往前偷看未來的 token。

這裡的*解碼器*一詞，指的是模型架構的一部分。*解碼方法*（第 1 部分）則是另一回事，是從模型輸出機率中選出 token 的規則。模型產生機率；解碼方法把機率變成文字。

<a id="from-tokens-to-a-next-token-distribution"></a>

### 從 token 到下一個 token 的分布

課堂簡短回顧了語言模型的發展：從 n-gram、循環神經網路與 LSTM，一路到 Transformer（[投影片第 25-27 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=25)）。接著逐步建構一個**純解碼器 Transformer**（[投影片第 28-60 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)）。過程中，輸入 token 轉換為 token 與位置資訊，通過重複的 Transformer 區塊，最後到達語言模型頭（language-model head），輸出下一個 token 的機率。下方注意力範例之後的圖呈現了整個迴圈。

每個 token 會轉換成一個向量，稱為**嵌入（embedding）**。模型還需要位置資訊：如果沒有，同樣的 token 向量無法告訴它某個詞是否出現在另一個詞之前。投影片的做法是把位置嵌入加到 token 嵌入上（[投影片第 28-31 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=28)、[Transformer 原始論文 §3.5](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=5)）。接著，一疊 Transformer 區塊會轉換這些向量。最後，語言模型頭為可能的下一個 token 產生分數，再由 softmax 轉成機率（[投影片第 50-60 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)）。這就是第 1 部分所討論的機率。

**實務延伸。** 跟著 `The class was about` 走一遍 token 與位置向量、注意力、下一個 token 的預測，以及第一個重複使用快取鍵與值的步驟。[Transformer 完整演算範例](02a-transformer-worked-example.md)

<a id="what-attention-does"></a>

### 注意力做了什麼

看這句話：「The worker crashed because it ran out of memory.」（這個 worker 因為記憶體用盡而當掉。）要解讀「it」，前面「worker」的資訊就很有用。**自注意力（self-attention）** 讓某個位置的表示，可以納入同一序列中其他位置的資訊。它不提供字典定義，也不保證解讀正確，只是給模型一種結合上下文的方法。

投影片用輸入向量的三種學習而得的投影來建構注意力：**查詢（query，Q）**、**鍵（key，K）** 與**值（value，V）**（[投影片第 33-40 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=33)）。查詢會與各個鍵比較，產生相關性分數；這些分數再變成注意力權重，決定如何組合各個值向量。大致上就是在問：*前面哪些資訊與這裡相關？各該貢獻多少？*

**完整範例：** 以「The worker crashed because it ran out of memory」為例，看「it」所在的位置。它的查詢會與到「it」為止、所有可用位置的鍵比較（因果遮罩會排除「it」之後的內容）。假設得到的原始分數是：「The」0.5、「worker」4.0、「crashed」1.0、「because」0.3，以及「it」本身 1.2。**這就是 softmax 上場的地方：** 它對每個分數取指數（`e^0.5 ≈ 1.65`、`e^4.0 ≈ 54.6`、`e^1.0 ≈ 2.72`、`e^0.3 ≈ 1.35`、`e^1.2 ≈ 3.32`，總和約為 `63.6`），再把每個指數值除以總和，讓五個原始分數變成總和為 1 的權重，約為 0.03、0.86、0.04、0.02 與 0.05。取指數會放大分數之間的差異，所以「worker」原始分數上的小幅領先（4.0，次高為 1.2），就變成占有主導地位的權重。接著，「it」的新表示就是用這些權重對五個值向量做加權總和，所以最後主要帶有「worker」的資訊。**這項注意力計算發生在堆疊中的每一個 Transformer 區塊內，而不是在進入區塊之前只做一次**：每個區塊都有自己學到的 Q/K/V 投影，因此「it」的表示會隨著每一層逐步精煉。通過最後一個區塊之後，語言模型頭只取用最後位置得到的向量，也就是單一向量，而不是上面比較的那幾個候選位置；再把它與詞彙表中的每個詞比較，產生下一個 token 的分數。

![生成迴圈：前綴轉為 token 嵌入加上位置，通過重複的 Transformer 區塊，語言模型頭再為最後位置的向量評分，得出下一個 token 的機率。模型外部的解碼方法選出一個 token，附加到前綴後，迴圈再次重複。](../resources/next-token-loop.svg)

**因果遮罩**讓某個位置無法注意到在它之後的 token（[第 37 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37)）。預測下一個 token 時，模型不能偷看未來的 token。課程中還有另外兩種機制也用到*遮罩*這個詞：第 6 講的觀察遮罩與第 11 講的損失遮罩，它們的作用不同。請見[三種遮罩的差異](../concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

被問到為什麼需要遮罩時，講者解釋：訓練時整個序列都是已知的，但推論時，模型不能以尚未生成的 token 為條件。如果沒有遮罩，預測「The」之後的 token 時，就已經以「class」為條件了；遮罩讓訓練與生成保持一致（[課堂影片，23:27](https://youtu.be/Vr1NzH8bT44?t=1407)）。接著有人追問，既然遮罩已經依照 token 順序，為什麼還需要位置嵌入。講者回答，如果沒有位置嵌入，模型就不會知道「was」出現在「class」之前（[課堂影片，24:18](https://youtu.be/Vr1NzH8bT44?t=1458)）。現場另一位參與者補充：沒有位置嵌入時，遮罩是順序資訊進入網路的唯一途徑，但資訊量非常少，網路通常學不到；模型得在序列中用類似計數的方式推算每個 token 的位置，而位置嵌入則直接提供位置（[課堂影片，25:24](https://youtu.be/Vr1NzH8bT44?t=1524)）。

**多頭注意力（multi-head attention）** 使用不同的學習投影重複注意力計算，再結合各自的輸出（[投影片第 44-49 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=44)）。這讓模型有多種方式把 token 關聯起來，而不需要我們規定每個頭該學什麼。

Transformer 區塊還包含前饋網路、層正規化與殘差連接；課堂把這些區塊堆疊多次，最後才接上語言模型頭（[投影片第 50-59 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=50)）。注意力是核心，但不是模型的全部。

### softmax 在注意力中做了什麼

**softmax** 把分數轉成總和為 1 的正權重。例如，分數 `2`、`1` 與 `0` 會變成約 `0.67`、`0.24` 與 `0.09` 的權重。在注意力中，這些權重控制要從每個可用的 token 取用多少資訊。語言模型頭也會用到同樣的數學運算，但在那裡是把*詞彙表分數*轉成*下一個 token 的機率*。注意力權重與下一個 token 的機率，回答的是不同的問題。

### 為什麼上下文長度會改變成本

對於有 `n` 個 token 的序列，**完整 softmax 注意力（full softmax attention）** 會比較整個序列中的各個位置。處理整個序列時，注意力的計算量會隨序列長度呈平方成長，即 `O(n^2)`（[投影片第 61 與 87 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=61)）。與循環模型不同，它在訓練時跨位置的運算可以在 GPU 上有效率地平行處理（[第 61 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=61)）。自迴歸生成期間，實作可以在 **KV cache** 中重複使用先前算好的鍵與值；這個快取會隨上下文長度而成長（[第 87 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=87)）。

課堂接著介紹**線性注意力（linear attention）**（[投影片第 63-83 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=63)）。它為什麼要改變 softmax？在標準注意力中，某個查詢的 softmax 權重取決於它與所有可用鍵的比較。這使我們無法用簡單的重新分組，把先前所有的鍵與值一次摘要成固定大小的狀態。線性注意力方法改用不同的權重計算方式，讓運算可以重新分組：較早的 token 更新一個持續累積的狀態，新的 token 則讀取這個狀態，而不是直接與先前每個 token 比較。這樣可以讓注意力的計算量隨序列長度線性成長，並讓狀態維持固定大小，不像完整注意力的 KV cache 會不斷變大（[投影片第 83 與 87 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=83)）。投影片把這稱為「拿掉 softmax」，但可行的線性注意力設計需要自己的權重與正規化規則；只是把 softmax 從 Transformer 中刪掉，並不是可以直接套用的最佳化。

這種壓縮有代價。使用完整注意力時，新的 token 可以直接參照較早的 token；使用線性注意力時，讀到的則是它們壓縮後的表示。課堂先展示了長上下文下的表現差距（[第 84 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=84)），再介紹結合完整與線性注意力的**混合**設計（[投影片第 86-90 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=86)）。重點在於這是一項取捨，並不是某種架構永遠勝出。

<a id="context-windows-are-not-the-same-as-usable-memory"></a>

### 上下文視窗不等於可用的記憶

[關於上下文長度的說明（第 85 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=85)強調，位置的處理方式與訓練，會影響模型運用長輸入的能力。系統在技術上也許能接受很長的上下文，卻仍然難以找出或運用埋在其中的細節。實際的上下文限制，也取決於模型的設定與服務部署方式。這對代理人很重要，因為工具結果、日誌與先前的步驟可能讓輸入變得很長；**容量**、**成本**與**有效運用資訊**是三個不同的問題。

架構上的關鍵對比如下：

| | 完整 softmax 注意力 | 線性注意力 |
| --- | --- | --- |
| 較早的上下文 | 直接存取先前 token 的表示 | 透過壓縮後持續累積的狀態存取 |
| 整個序列的注意力計算量 | 對序列長度為 `O(n^2)` | 對序列長度為 `O(n)` |
| 投影片比較中，生成時的記憶體 | KV cache 隨上下文成長 | 狀態大小維持固定 |
| 主要矛盾 | 上下文越長越昂貴 | 壓縮可能讓遠處的細節更難運用 |

### 這些基礎為什麼對代理人重要

代理人位於 LLM 技術堆疊的上層，但它們的設計仍然取決於底下的模型。[第 91 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=91)把這些基礎連結到四項考量：

- **長上下文：** 代理人的歷史可能變得極長，因此上下文的處理成為架構上的問題。
- **推論效率：** 設計代理式系統時，處理上下文與生成 token 的成本很重要。
- **模型選擇：** 了解架構，有助於選出適合應用的模型。
- **harness 設計：** 配合所選模型的長處與弱點，打造外圍的工具、上下文管理與控制流。

因此，第 1-2 部分為選擇模型、並圍繞模型設計系統打下了基礎。

**學習檢核：** 如果代理人要讀取很長的工具結果歷史，為什麼既要在意模型的上下文視窗大小，也要在意它的注意力架構？

<a id="part-3-language-model-training-slides-92-118"></a>

## 第 3 部分：語言模型訓練（投影片第 92-118 張）

### 模型如何從文字中學習？

第 1 部分說明了**生成**：模型預測下一個 token 的機率，再由解碼方法選出 token。在基本的語言模型**訓練**中，我們已經從訓練文字知道下一個 token 是什麼。我們拿模型對這個實際 token 的預測機率，與實際出現的結果比較，再調整模型的權重，讓預測變得更好。投影片以「The class was about how agents work...」為例：在「The class was about」之後，實際的下一個 token 是「how」（[投影片第 93-100 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=93)）。

衡量誤差的量稱為**損失（loss）**。對於單一正確的下一個 token，它的交叉熵損失就是模型指派給該 token 之機率的負對數。機率高表示損失小；機率低表示損失大。訓練就是在許多 token 位置與範例上把這個損失降到最低。與生成不同，這個學習步驟以已知文字作為目標，不需要取樣續寫內容，也能知道接下來是哪個 token。

**計算說明：** [第 99 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=99)寫的是 `-log(0.0124) = 1.907`。這個數字用的是以 10 為底的對數。交叉熵通常以自然對數報告，此時 `-ln(0.0124)` 約為 `4.39`。兩者的道理相同：為實際的下一個 token 指派的機率越小，損失就越大。

**實務延伸：** 接著可以看[訓練演練](02b-inference-and-training-dry-run.md#3-training-where-do-those-probabilities-come-from)，先了解位移後的目標與因果遮罩，再用一個小型教學網路，手算兩輪損失、反向傳播與參數更新。

### 預訓練：從廣泛的資料組合中學習

**預訓練（pretraining）** 把上述的預測任務，大規模套用在廣泛的文字組合上（[投影片第 101-107 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=101)）。課堂強調，原始素材並不是直接倒進模型。它的[資料管線（第 102 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=102)會擷取文字、辨識語言、套用規則與品質過濾，並移除重複內容，最後才產生訓練資料。[資料範例（第 105 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=105)說明來源可以有多麼多樣。

**資料混合（data mixing）** 要決定的是，每個來源或領域該放入多少（[第 107 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=107)）。這項選擇會影響模型有哪些內容看得夠多、足以學會。模型架構與訓練演算法固然重要，但資料的組成與品質也是設計決策。

被問到預訓練的好資料會不會用完時，講者指出，現今開放模型的預訓練量通常不超過大約 36 兆個 token，而每天生成的 token 就有數兆，因此以合成方式產生全部預訓練資料已經可行（[課堂影片，51:14](https://youtu.be/Vr1NzH8bT44?t=3074)）。講者並不建議這麼做，因為網際網路的長處就在於多樣性；講者也認為，我們終究會用盡網際網路所能提供的內容，改靠強化學習等方法進一步推進模型，這是有可能的（[課堂影片，51:31](https://youtu.be/Vr1NzH8bT44?t=3091)）。

### 中期訓練：轉向目標領域

課堂用**中期訓練（midtraining）** 來指稱較後面的一個階段：把訓練資料的組合轉向程式碼或數學等目標領域（[投影片第 108-111 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=108)）。它仍然類似持續進行的語言模型預訓練，但範例更刻意配合我們想要的能力。投影片主張，在以指令為主的後訓練之前，先在這個階段加入目標領域的素材會有幫助。可以把它想成改變*模型練習的內容*，還不是教它遵循聊天指令格式。

### 後訓練：塑造有用的行為

**後訓練（posttraining）** 從廣泛的文字預測，轉向我們希望助理具備的行為（[投影片第 112-116 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=112)）：

| 方法 | 給初學者的解釋 | 投影片強調什麼 |
| --- | --- | --- |
| [指令微調（PDF 第 113 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=113) | 用「指令搭配有用回應」的範例來訓練。 | 幫助模型回應請求，而不只是續寫任意文字。 |
| [從人類偏好中學習（PDF 第 114 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=114) | 請人比較不同回應，再用這些判斷改進模型。 | 範例管線用比較結果訓練獎勵模型，再用強化學習最佳化策略。 |
| [使用可驗證獎勵的強化學習（PDF 第 116 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=116) | 獎勵通過明確檢查的輸出。 | 單元測試、形式證明、完全相符與系統狀態都可以作為檢查，尤其適用於程式碼或數學。 |

回饋品質是實質的限制，不是可以一筆帶過的小事。[人類回饋投影片（第 115 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=115)指出幾個問題：標註者前後不一致、偏好各不相同、誘使模型迎合使用者或展現沒有根據的權威，以及取得資料時的倫理問題。可驗證的獎勵可以避免部分模糊之處，但**驗證器**必須檢查我們真正在意的東西。通過薄弱的測試，不等於解決了真正的任務。

講者以自己做過的個人化研究來說明第一個問題：某人選了其中一個回應，認為比較好；幾週後被問到同樣的問題，卻偏好另一個（[課堂影片，45:31](https://youtu.be/Vr1NzH8bT44?t=2731)）。關於資料來源，講者說，極低收入地區的標註者以微薄的報酬觀看令人不安的資料，而且有些資料工作者的工時至今仍然不太理想（[課堂影片，46:25](https://youtu.be/Vr1NzH8bT44?t=2785)）。

被問到預訓練、中期訓練與後訓練有何不同時，講者說這「很憑感覺」：學習率的降溫方式可能會變，但主要是資料分布改變（[課堂影片，51:54](https://youtu.be/Vr1NzH8bT44?t=3114)）。講者轉述自己聽來的說法：各階段的差別在於你有多了解資料。預訓練時，你並不真正知道裡面有什麼。中期訓練時，你有大致的概念（例如知道裡面有一些不錯的數學內容），也會看看樣本，但資料量仍然重要。後訓練時，你完全清楚自己用什麼在訓練（[課堂影片，52:13](https://youtu.be/Vr1NzH8bT44?t=3133)）。

![三個訓練階段：預訓練使用廣泛、經過過濾並去除重複的文字組合；中期訓練把組合轉向程式碼或數學等目標領域；後訓練以指令微調、人類偏好與可驗證的獎勵塑造行為。下方的長條表示你對資料的了解程度，從「不太了解」到「完全了解」。](../resources/lecture-02/training-stages.svg)

*本指南依據[投影片第 101-116 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=101)與講者的上述回答繪製。*

### 為代理人任務進行訓練

課堂以 [SWE-Smith（投影片第 117-118 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)為這一段作結，這是從真實 repo 與測試產生軟體工程任務實例的例子。[管線圖（第 117 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)呈現環境建立、任務產生與經過驗證的測試。訓練代理人時，範例與檢查必須反映與環境的互動，而不只是一份修飾過的最終答案。這是課堂上代理人專屬訓練的例子，並不表示每個打造代理人的人都需要訓練模型。

[![SWE-smith 管線：從真實 repo 開始，經過環境建立與任務產生，得到經過驗證的任務實例](../resources/lecture-02/swe-smith-figure-2.png)](../resources/lecture-02/swe-smith-figure-2.png)

*圖 2 取自 John Yang et al. 的 [SWE-smith](https://arxiv.org/abs/2504.21798)，也出現在[第 117 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)。從論文裁切；[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。*

講者在回答學生問題時，補充了兩點與訓練有關的內容。第一是**長上下文擴展**：模型以某個序列長度做預訓練，之後再擴展到較長的文件，因為位置嵌入必須針對長上下文加以訓練（[課堂影片，49:25](https://youtu.be/Vr1NzH8bT44?t=2965)；可對照[上下文視窗與可用的記憶](#context-windows-are-not-the-same-as-usable-memory)）。第二是**強化學習環境**：許多公司現在會製作類似第 117 張投影片的環境，做法是聘請人員，或從 repo 建立高品質的合成資料；成果可以用來評估模型，也可以用來訓練模型。講者說這是非常賺錢的生意（[課堂影片，49:50](https://youtu.be/Vr1NzH8bT44?t=2990)）。目前程式碼是最容易、也最常見的領域，遠勝其他（[課堂影片，50:31](https://youtu.be/Vr1NzH8bT44?t=3031)）。

**學習檢核：** 把已知的下一個 token 當作訓練目標，與在生成時選擇下一個 token，有什麼不同？預訓練、中期訓練與後訓練，如何改變模型用來學習的資料或回饋？

<a id="part-4-language-model-inference-slides-119-148"></a>

## 第 4 部分：語言模型推論（投影片第 119-148 張）

### 請模型回應時，發生了什麼事？

**推論（inference）** 是指使用訓練好的模型產生輸出，過程中不會為這次請求更新權重。課堂把一次請求分成兩個階段（[投影片第 120-135 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=120)）：

| 階段 | 發生什麼事 | 使用者會注意到什麼 |
| --- | --- | --- |
| **Prefill** | 模型處理輸入的提示詞，並準備生成所需的資訊，包括供 KV cache 使用的注意力鍵與值。提示詞中的各個 token 位置可以一起處理。 | 提示詞很長時，等待第一個輸出 token 的時間可能會增加。 |
| **Decode** | 模型使用較早的 token 與快取，逐一產生輸出 token。每個新 token 都取決於已經生成的 token。 | 回應開始之後，內容出現的速度。 |

[時間軸（第 123 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)顯示提示詞在 prefill 中處理，接著是一連串的 decode 步驟。[KV cache 圖（第 133 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)顯示儲存的鍵與值。[指標投影片（第 135 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)列出**第一個 token 的時間（time to first token）** 與**每個輸出 token 的時間（time per output token）**。它們衡量的是體驗的不同面向：模型可能啟動很慢但串流很快，也可能很快就開始，卻生成得很慢。

![Prefill 一起處理提示詞 token The、quick、brown、fox，並快取它們的鍵與值，產生第一個 token：jumps。接著 decode 每一步把一個新 token 送回去，產生 over，依此類推。在時間軸上，prefill 是一整段連續區間，以第一個 token 的時間衡量；後面接著 decode 步驟，以每個輸出 token 的時間衡量。](../resources/lecture-02/prefill-and-decode.svg)

*依[第 123 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)的 prefill 與 decode 圖，以及[第 135 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)的指標時間軸重繪。*

現在有三個相似的名詞，各自負責不同的事：**純解碼器 Transformer** 是一種模型架構（第 2 部分）；**解碼方法**從機率中選出 token（第 1 部分）；**decode 階段**則是推論中逐一產生 token 的部分。

### 為什麼兩個階段有不同的效能瓶頸

[Roofline 投影片（第 122 與 134 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=122)把運算量與記憶體資料搬移的成本相比較。在課堂的簡化說明中，prefill 通常能善用 GPU 的平行運算，因此可能**受限於運算能力（compute-bound）**；一次一個 token 的 decode，則通常花費相對更多時間搬移模型資料，可能**受限於記憶體頻寬（memory-bandwidth-bound）**。兩者的平衡取決於模型、硬體、批次大小與請求的形態。這就是為什麼縮短提示詞與降低輸出 token 的成本雖然相關，卻是不同的最佳化。

[KV cache 圖（第 133 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)把這點連結到第 2 部分：保留先前的鍵與值，就不必為每個新 token 重新計算。快取節省了計算量，但上下文越長，消耗的記憶體也越多。

### 更快輸出 token：推測解碼

在**推測解碼（speculative decoding）** 中，由較小或較快的*草稿模型*提出多個 token，再由*目標模型*一起檢查（[投影片第 136-137 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)）。被接受的草稿 token，讓系統用較少次的目標模型循序呼叫，就能推進多個位置。如果提案經常被拒絕，草擬與檢查的額外負擔可能會抵銷加速效果。課堂顯示，接受率會因領域而異；較可預測的續寫，草擬起來可能比較容易成功。只要採用適當的接受程序，這項加速技術就能保持目標模型的輸出分布；它並不是讓目標模型推理得更好的方法。

![草稿模型在 Once 之後，逐一提出 upon、a、time、there。目標模型一次檢查全部四個，接受 upon、a 與 time，拒絕 there。](../resources/lecture-02/speculative-decoding.svg)

*依[第 136 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)的圖重繪。*

### 在答案上投入更多運算

這一段其餘內容談的是**推論階段（測試階段）擴展（inference-time / test-time scaling）**：在不改變模型權重的情況下，*在請求期間*使用更多運算（[投影片第 138-148 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=138)）。課堂提出幾種做法：

- **思維鏈與推理模型：** 在最終答案之前，保留進行中間推理的空間（[投影片第 139-144 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=139)）。[第 140 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=140)的夾克例子，展示一段推理如何更正「漲價 25% 與打折 25% 會互相抵銷」這個錯誤想法：`$80 * 1.25 * 0.75 = $75`。較高的推理力度（reasoning effort）設定可能使用更多 token 與時間；這是預算上的選擇，不保證正確。
- **搭配驗證器的重複取樣：** 產生多個候選答案，再用單元測試或證明檢查器之類的檢查選出有效的一個（[投影片第 145-146 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=145)）。這裡有兩道不同的關卡：至少產生一個好的候選，然後可靠地認出它。
- **沒有外部驗證器的自我一致性（self-consistency）：** 取樣多條推理路徑，再彙整它們的最終答案（[投影片第 147-148 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=147)）。答案一致可能有幫助，但多條路徑可能犯同樣的錯；多數決並不是來自外部世界的獨立證據。

推理力度的設定是怎麼訓練出來的？[第 144 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=144)展示兩種方案。關於 Inkling（Thinking Machines），講者解釋，模型以可驗證的獎勵訓練，並針對低、中、高三種力度，對使用的 token 數給予不同的懲罰，因此設定為低時，模型會學到少生成一些（[課堂影片，1:02:34](https://youtu.be/Vr1NzH8bT44?t=3754)）。關於 Kimi K3（Moonshot），投影片列出的獎勵是：答對為 1，答錯為 0，答錯又超出預算則為 -1（[課堂影片，1:03:09](https://youtu.be/Vr1NzH8bT44?t=3789)）。講者的解讀是：如果模型會答對，稍微超出預算沒關係；如果會答錯，就最好別超出（[課堂影片，1:03:26](https://youtu.be/Vr1NzH8bT44?t=3806)）。Kimi K3 接著訓練九個教師模型，也就是三個領域（一般任務、一般代理人與程式開發代理人）各自的每種力度各一個，再把它們蒸餾成最後釋出的單一學生模型（[課堂影片，1:03:34](https://youtu.be/Vr1NzH8bT44?t=3814)）。

**實務延伸：自我一致性並不是對推理路徑做注意力計算。** 兩者都把多個訊號結合成一個輸出，容易讓人如此類比，但它們作用的對象與機制都不同。[自注意力](#what-attention-does)在模型每一次[前向傳播](../concepts/forward-and-backward-pass.md)內運作，也就是上圖迴圈中每個預測下一個 token 的步驟之內：學習而得的查詢、鍵、值投影，把 *token 位置*之間的相關性分數轉成權重，該位置的新向量就是值向量的加權總和。在權重與輸入固定時，它是確定性的，在每個區塊中重複，並且是模型的一部分。自我一致性則彙整多次完整取樣生成的最終答案：對同一個模型取樣數次，每個樣本都是由許多上述步驟組成的完整推理路徑，而且只比較最終答案，通常採多數決。它是隨機的，不改變任何模型權重，而且是在解碼時從外部加上去的。它帶來的是降低同一模型不同樣本之間的變異；正如上面的條列所說，各條路徑仍可能犯同樣的錯，所以一致並不是獨立證據。注意力中的 softmax 是把權重正規化，讓較早 token 的資訊依比例混合，而不是計算候選答案的票數，因此注意力本身並未包含投票。對代理人來說，兩者處理的是不同的失敗模式：注意力與[可用的上下文](../concepts/attention-and-usable-context.md)決定相關證據到底能不能影響決策；自我一致性則決定在上下文固定之後，決策的變動有多大。兩者都無法提供代理人原本沒有的觀察，這正是它們與工具呼叫的不同之處。以上是把課堂的兩個段落並排後所做的詮釋，不是投影片的主張。

對代理人來說，這些選擇會同時影響**延遲**與**品質**。很長的工具結果歷史會提高 prefill 與快取的成本；很長的回應或許多代理人步驟，則會讓 decode 時間倍增。額外推理或重複嘗試可以幫助困難的決策，但每次呼叫都會增加時間與成本。這些是從課堂內容推導出的設計啟示，並不是主張同一種設定適用於所有代理人任務。

**學習檢核：** 如果代理人很慢才產生第一個 token，你會先調查哪個階段？如果開始得很快但生成得很慢，你會調查哪個階段？為什麼取樣五個答案，與讓一個答案生成得更快是不同的事？

<a id="part-5-llms-for-agents-slides-149-173"></a>

## 第 5 部分：代理人使用的 LLM（投影片第 149-173 張）

<a id="structured-io-a-contract-between-components"></a>

### 結構化 I/O：元件之間的契約

代理人把模型連接到工具、資料與其他軟體。這些元件需要一份**共同的契約**來交換資訊（[投影片第 151-152 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=151)）。如果工具需要 `service_id` 與 `time_range`，自由書寫的句子就比具名且有型別的欄位更難可靠使用。結構讓程式碼更容易解析與驗證輸出，但結構本身並不會讓數值變正確。

課堂展示了幾種縮小模型輸出範圍的方式：

| 做法 | 限制什麼 | 投影片中的例子 |
| --- | --- | --- |
| **受限解碼（constrained decoding）** | 接下來可以輸出哪些 token，讓結果符合要求的格式或文法。 | SGLang 使用有限狀態機引導結構化生成（[PDF 第 153-154 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=153)）。 |
| **有型別的輸入／輸出簽章（signature）** | 要求模型填寫的欄位名稱與型別。 | 一個 DSPy 簽章要求 `name`、選填的 `email`，以及從指定選項中選出的 `intent`（[PDF 第 155-156 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=155)）。 |
| **分類** | 可以從一組已定義的選項中，選出哪個標籤或動作。 | 分類器把輸入表示對應到標籤；「system one」的例子則為可調整的動作候選評分（[PDF 第 157-158 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=157)）。 |

關於 System One 的例子，講者提醒：近來這類模型引起關注，但背後的公司對自己的方法諱莫如深，第 158 張投影片展示的公開例子，與該公司的實際做法可能相似，也可能不相似（[課堂影片，1:08:28](https://youtu.be/Vr1NzH8bT44?t=4108)）。

這些是不同層級的控制。有型別的提示詞告訴模型要產生什麼形狀；受限解碼直接把生成限制在有效的形狀內；分類器則從候選中選擇，而不是撰寫任意文字。[工具呼叫範例（第 159 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=159)說明，當模型的輸出是要求執行某項操作時，這為什麼重要。即使工具呼叫的格式完全正確，也可能選錯工具或填錯參數，所以外圍系統仍然需要驗證。

<a id="context-engineering-choosing-what-the-model-sees"></a>

### 上下文工程：選擇模型看到什麼

**上下文（context）** 是隨請求送出的資訊。對代理人來說，可以包含系統提示詞、訊息歷史、記憶、工具結果與附加檔案（[投影片第 160-162 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=160)）。上下文工程就是持續選擇：要放入*哪些*項目、*何時*放入，以及隨著任務推進，*如何*讓它們保持可用。[第 161 張投影片的圖](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=161)對比了單回合提示詞，與由許多可能來源組成的代理人上下文。

為什麼不全部放進去？[context rot（上下文腐化）投影片（第 163-164 張）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)說明，輸入越長，模型可能越難找出並結合相關細節，即使這些細節都在宣稱的上下文視窗之內。講者舉的例子是 OOLONG，這是一個長上下文基準測試；例如，模型必須翻閱許多新聞文章並計數，才能回答九月還是八月有較多關於經濟的文章（[課堂影片，1:11:42](https://youtu.be/Vr1NzH8bT44?t=4302)）。在[第 164 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=164)上，講者指出 Gemini（gemini-2.5-pro）在上下文短、文件少時得分接近 0.9，但隨著文件增加，降到大約 0.1；講者的結論是，我們不會想把所有東西都放進上下文（[課堂影片，1:12:20](https://youtu.be/Vr1NzH8bT44?t=4340)）。素材越多，也越耗費時間與 token。課堂提出幾種實務上的管理方式（[投影片第 165-171 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=165)）：

- **避免膨脹：** 只給模型這項任務需要的工具與指令；檢索相關的檔案或記憶，而不是全部載入（[投影片第 166-167 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=166)）。第 166 張投影片的 harness 比較，在第 5 講的[Harness 可能改變結果](05-frameworks-and-orchestration.md#the-harness-can-change-the-result)一節中也有討論：只有 read、write、edit 與 bash 的 Pi，在圖中除了 Claude Fable 5 以外的每個模型上，成功率都是最高或並列最高。講者認為，這是「聚焦的上下文可能就已足夠」的證據（[課堂影片，1:12:55](https://youtu.be/Vr1NzH8bT44?t=4375)）。
- **依序加入上下文：** 盡可能保持前綴不變，讓服務系統可以重複使用快取的計算。在投影片的例子中，把文字插入先前已快取的 token 之前，會改變它們的位置，使快取失效（[投影片第 168-169 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。這是效能上的考量，不是省略任務所需資訊的理由。
- **評估你的選擇：** 測試上下文的改動是否真的改善任務結果，而不是假設較長或較短的提示詞比較好（[第 170 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=170)）。
- **謹慎壓縮：** 歷史變得太長時，要決定哪些內容必須留在較小的上下文中。留太多，很快又得再次壓縮；丟掉關鍵要求，則可能改變代理人的行為（[第 171 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=171)）。講者補充了第 1 講提過的例子：壓縮時丟掉了「刪除電子郵件前要先確認」的指令，代理人接著就把郵件刪了（[課堂影片，1:15:32](https://youtu.be/Vr1NzH8bT44?t=4532)；請見[第 1 講的說明](01-introduction-to-agentic-systems.md#agent-memory)）。

![上：在 The class was about 之後附加一個 token，位置 1 到 4 不變，因此可以重複使用它們快取的鍵與值，只需計算新的 token。下：在開頭插入 Actually，之後每個 token 都移到新的位置，因此全部必須重新計算。](../resources/lecture-02/kv-cache-append-vs-insert.svg)

*依[投影片第 168-169 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)的「Add sequentially」（依序加入）圖重繪。*

課堂也介紹了**遞迴語言模型（recursive language models）**，這是處理超大量素材的另一種方式：把素材留在外部環境中，檢視其中的部分內容，並把子問題委派出去，而不是把所有東西放進一次模型呼叫（[投影片第 172-173 張](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=172)）。所展示的結果只是一個基準測試的例子，不保證遞迴對每項任務都是最好的。

**學習檢核：** 受限解碼與有型別的簽章有什麼不同？為什麼格式正確的工具呼叫仍可能是錯的？如果代理人在歷史太長時進行壓縮，可能出什麼問題？你要如何知道壓縮有沒有幫助？

<a id="connection-to-the-alert-investigation-agent"></a>

## 實務連結

**實務延伸：** 這些案例把課堂談到的上下文選擇連結到特定系統，並未建立通用的提示詞配方。

| 課程概念 | 案例與證據 | 可以帶回自己系統思考的問題 |
| --- | --- | --- |
| 檢查模型實際收到的輸入。 | [繼承而來的 CLI 設定](../field-notes/cli-calls-inherit-user-config.md)：在一個私有的開發環境中，加入了應用程式自身提示詞日誌看不到的個人設定。 | 你會去哪裡找主機端加入的上下文？移除之前，你會測量什麼？ |
| 選擇有用的上下文，而不是全部載入。 | [OpenWrt 目錄選擇](../field-notes/openwrt-directory-selection.md)：親身使用「讀取／略過」指示的經驗，沒有對照比較。 | 一份固定的略過清單，會不會排除另一類問題所需的證據？ |

接著閱讀[上下文與記憶](../STUDY_GUIDE.md#context-and-memory)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture02.pdf
