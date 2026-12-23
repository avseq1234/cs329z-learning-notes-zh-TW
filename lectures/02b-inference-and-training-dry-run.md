# LLM 推論與訓練：手算演練

**實務延伸：** 候選機率、小型網路與兩次訓練更新，都是貢獻者自行設計的教學範例。

**課程連結：** [第 2 講：寫給開發者的 LLM](02-llms-for-builders.md)，特別是解碼與預測下一個 token 的訓練。請見[課堂投影片](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf)，以及較短的概念指南[前向傳播與反向傳播](../concepts/forward-and-backward-pass.md)。

**閱讀時間：** 約 15 分鐘。

## 1. 推論與訓練有什麼不同？

- **推論（inference）**：用現有的參數預測下一個 token，再選出一個接上去。

- **訓練（training）**：用資料中的目標計算誤差，再調整參數。

| 比較 | 推論 | 本例中的訓練 |
|---|---|---|
| 主要目的 | 產生接續的內容 | 改善預測 |
| 計算下一個 token 的機率？ | 是 | 是 |
| 需要資料中的目標 token？ | 生成時不需要 | 是 |
| 需要選出一個 token？ | 生成時需要 | 計算這個損失時不需要 |
| 更新模型參數？ | 一般生成時不會 | 是 |

<a id="2-inference-predict-then-select"></a>

## 2. 推論：先預測，再選擇

假設輸入是：

> The class was about to

### 文字如何變成預測？

```text
文字：The class was about to
        ↓
[前處理 | 在模型之外]
  Tokenizer：把文字切成 token，並對應到 ID
        ↓
  token ID 序列
        ↓
[LLM 本體 | 以 logit 作為輸出邊界]
  嵌入：為每個 ID 查出一個可學習的向量
        ↓
  向量表示與位置資訊
  （兩者的結合方式依模型而定）
        ↓
  多層 Transformer
    · 因果自注意力：納入允許看到的上下文
    · 前饋網路：轉換每個位置的特徵
    （省略殘差連接、正規化與其他細節）
        ↓
  每個位置的上下文表示
        ↓
  輸出投影（語言模型頭）
        ↓
  詞彙表中各 token 的 logit
        ↓ 取目前序列最後一個位置的 logit
[生成控制 | 通常由模型外的程式碼處理]
  Softmax：把 logit 轉成下一個 token 的機率
        ↓
  解碼策略：選出下一個 token
  （例如貪婪解碼或取樣）
        ↓
  把選出的 token ID 接到序列後面
        ├─ 未達停止條件：回到模型，再次預測
        └─ 顯示輸出：tokenizer 把 ID 序列解碼成文字
```

**邊界：**

1. tokenizer 負責在文字與 token ID 之間轉換。

2. 嵌入（embedding）把離散的 token ID 轉成向量；模型產生 logit。

3. 生成控制依解碼策略選出 token。

### 2.1 模型預測下一個 token

token 是模型處理文字的單位。文字會先轉成 token ID。模型根據上下文，為下一個 token 的各個候選計算原始分數，稱為 **logit**。softmax 再把這些分數轉成機率：

$$
p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}
$$

其中：

- $z_i$ 是候選 token $i$ 的 logit。

- $p_i$ 是它的預測機率。

- 分母是所有候選分數取指數後的總和。

課堂把序列的機率，拆解成各個 token 在其前綴條件下的機率連乘。這就是根據上下文預測下一個 token 的基礎；下面的候選與機率則是這份補充教材自己的例子。[第 2 講，PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=7)。

假設我們得到：

| 候選 token | 機率 |
|---|---|
| ` start` | 50% |
| ` begin` | 30% |
| ` end` | 15% |
| 其他所有候選合計 | 5% |

為了說明，假設表中每個單字都是一個 token，並包含所示的前導空格。**此時我們有的是機率分布，還沒有選出任何輸出 token。**

### 2.2 貪婪解碼：選機率最高的

貪婪解碼（greedy decoding）每一步都選擇機率最高的候選。請見 [Hugging Face: Greedy search](https://huggingface.co/docs/transformers/generation_strategies#greedy-search)。

在我們的例子中，`start` 的機率最高，因此產生：

> The class was about to start

### 2.3 取樣：依機率抽選

取樣（sampling）從機率分布中抽選，所以不一定每次都選到機率最高的 token。請見 [Hugging Face: Sampling](https://huggingface.co/docs/transformers/generation_strategies#sampling)。

假設在 0 到 1 之間均勻抽出一個隨機數 $r$：

| $r$ 的範圍 | 選出的 token |
|---|---|
| $0 \le r < 0.50$ | ` start` |
| $0.50 \le r < 0.80$ | ` begin` |
| $0.80 \le r < 0.95$ | ` end` |
| $0.95 \le r < 1$ | 其他候選，各有自己的區間 |

如果 $r=0.72$，就選出 ` begin`：

> The class was about to begin

因此，即使預測的機率完全相同，取樣也可能產生不同的結果。

### 2.4 Top-k、top-p 與溫度

這些設定會調整候選集合或取樣權重。參數定義請見 [PDF 第 18-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18)與 [Hugging Face: GenerationConfig](https://huggingface.co/docs/transformers/main_classes/text_generation#transformers.GenerationConfig)。

| 設定 | 效果 | 例子 |
|---|---|---|
| Top-k | 只保留機率最高的 $k$ 個候選 | $k=2$ 時，保留 start 與 begin |
| Top-p | 依機率由高到低保留候選，直到累積機率達到門檻 | $p=0.9$ 時，保留前三個，合計 95% |
| 溫度 | 調整分布的集中程度 | 較低的正溫度讓分布更尖銳；較高的溫度讓分布更平坦 |

移除候選之後，要把留下來的機率重新正規化。例如，把 top-k 設為 2 時：

$$
P(\text{start})=\frac{0.5}{0.5+0.3}=0.625
$$

$$
P(\text{begin})=\frac{0.3}{0.5+0.3}=0.375
$$

#### 溫度範例：先調整 logit，再計算機率

溫度（temperature）不會直接修改模型權重。生成時，把每個候選的 logit 除以同一個正溫度 $T$，再套用 softmax：

$$
p_i(T)=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}\qquad(T>0)
$$

其中 $z_i$ 是原始分數，$p_i(T)$ 是調整後的取樣機率。步驟是：原始 logit → 除以溫度 → softmax → 取樣。請見 [Hugging Face: TemperatureLogitsWarper](https://huggingface.co/docs/transformers/internal/generation_utils#transformers.TemperatureLogitsWarper)。

這是另一個教學範例，不是前面 50%、30%、15% 的分布。假設只有三個候選：start、begin 與 end，logit 為 $[2,1,0]$。套用公式並四捨五入後得到：

| 溫度 $T$ | 除以溫度後的 logit | start 的機率 | begin 的機率 | end 的機率 |
|---|---|---|---|---|
| $0.5$ | $[4,2,0]$ | 86.7% | 11.7% | 1.6% |
| $1$ | $[2,1,0]$ | 66.5% | 24.5% | 9.0% |
| $2$ | $[1,0.5,0]$ | 50.6% | 30.7% | 18.6% |

以 $T=0.5$ 為例：

$$
P(\text{start})=\frac{e^{2/0.5}}{e^{2/0.5}+e^{1/0.5}+e^{0/0.5}}=\frac{e^4}{e^4+e^2+1}\approx0.867
$$

- **低溫，$0<T<1$**：放大 logit 的差異，讓領先的候選優勢更大，分布更集中。

- **$T=1$**：原始 logit 與 softmax 分布維持不變。

- **高溫，$T>1$**：縮小 logit 的差異，讓落後的候選得到更多機率，分布更平坦。溫度只要是有限值，分布就不一定會變成均勻。

**溫度改變的是領先者優勢的大小，不會改變哪個候選排第一。**

> 貪婪解碼直接選出冠軍；取樣則像抽籤。top-k 與 top-p 訂定參賽資格；溫度調整中籤的權重。

### 2.5 接到上下文後面，再預測一次

假設我們選了 `begin`。下一輪使用的是：

> The class was about to begin

模型再次預測下一個 token。如果選出的 token 是句點，就得到：

> The class was about to begin.

生成迴圈是：

```text
目前的上下文
    ↓
模型計算 logit
    ↓
轉成機率分布
    ↓
選出下一個 token
    ↓
把 token 接到上下文後面
    ↓
繼續預測
```

遇到結束 token、停止條件或長度上限時，生成就會停止。請見 [Hugging Face: GenerationConfig](https://huggingface.co/docs/transformers/main_classes/text_generation#transformers.GenerationConfig)。

**推論期間，上下文會改變，但一般生成不會更新模型參數。**

<a id="3-training-where-do-those-probabilities-come-from"></a>

## 3. 訓練：那些機率從哪裡來？

接下來的問題是：

> 為什麼模型給 start 較高的機率？

訓練不會直接把某個機率設成指定的數字，而是：

1. 用目前的參數計算預測。

2. 用資料中的目標計算損失。

3. 用反向傳播計算梯度。

4. 用這些梯度更新參數。

用更新後的參數重新計算時，機率就會改變。下面的小模型讓我們可以親手算一遍。

### 3.1 如何把原始文字變成訓練範例？

使用同一個句子，並假設每個單字都是一個 token：

```text
原始文字：The class was about to start

輸入位置         1       2       3       4       5
輸入 token       The     class   was     about   to
目標 token       class   was     about   to      start
```

每個位置的任務，都是預測接下來的 token：

| 該位置上模型可用的前綴 | 目標 token |
|---|---|
| The | class |
| The class | was |
| The class was | about |
| The class was about | to |
| The class was about to | start |

### 3.2 文字全都在那裡，模型能不能偷看後面？

關鍵在於**因果遮罩（causal mask）**。整段輸入序列可以一起處理，但每個位置的自注意力只能使用該位置與更早的 token。在這個矩陣中，列是正在處理的位置，欄是可以關注的輸入位置：

```text
           The  class  was  about  to
The         ✓     ×     ×     ×    ×
class       ✓     ✓     ×     ×    ×
was         ✓     ✓     ✓     ×    ×
about       ✓     ✓     ✓     ✓    ×
to          ✓     ✓     ✓     ✓    ✓
```

### 3.3 訓練與生成：用已知的前綴，還是自己接續的內容？

**訓練時**，我們使用資料中的正確前綴，這通常稱為 teacher forcing。因為所有位置的輸入都已知，Transformer 可以在一次前向傳播中平行計算多個位置的預測，同時仍遵守因果遮罩。可以先把各個有效位置的損失彙總起來，再做反向傳播與參數更新；不必每預測一個位置就更新一次。

**生成時**，未來的內容是未知的。我們必須先選出一個 token，把它接到上下文後面，再繼續預測。因此，訓練通常使用資料中的前綴，生成時面對的則是模型自己先前的輸出。請見 [Hugging Face: Generation strategies](https://huggingface.co/docs/transformers/generation_strategies)。

接著，我們把候選縮減為 start 與 end，親手計算一次參數更新。

### 3.4 定義輸入、目標與模型

我們的例子是：

- 輸入：`The class was about to`

- 下一個 token：`start`

為了簡化，假設只有 start 與 end 兩個候選，並用 one-hot 向量表示目標：

| 候選 | 目標值 $y_i$ |
|---|---|
| start | 1 |
| end | 0 |

假設上下文已經轉成固定的特徵 $x=2$，後面接著這個小型網路：

$$
a=wx
$$

$$
h=\operatorname{ReLU}(a)
$$

$$
z_{\text{start}}=uh,\qquad z_{\text{end}}=0
$$

其中：

- $w$ 與 $u$ 是可訓練的權重。

- $a$ 是加權後的輸入。

- $h$ 是中間特徵。

- $z$ 表示輸出分數。

- $\operatorname{ReLU}(a)=\max(0,a)$。

初始值設為：

$$
w=0.5,\qquad u=0
$$

這裡的 $x$ 是簡化的上下文特徵，不是 token ID。end 的分數則刻意固定為 0。這個小型網路用來說明訓練機制，不是 Transformer 的實作。

<a id="4-forward-compute-the-current-prediction"></a>

## 4. 前向：計算目前的預測

先計算中間特徵：

$$
a=0.5\times2=1
$$

$$
h=\operatorname{ReLU}(1)=1
$$

再計算 logit：

$$
z_{\text{start}}=0\times1=0
$$

$$
z_{\text{end}}=0
$$

套用 softmax：

$$
p_{\text{start}}=\frac{e^0}{e^0+e^0}=0.5
$$

因此兩個候選的機率都是 50%。**訓練不需要先取樣出一個 token；有這個機率分布，就足以計算損失。**

## 5. 損失：對照目標評估預測

使用交叉熵：

$$
L=-\sum_i y_i\ln p_i
$$

因為目標是 start：

$$
L=-[1\times\ln0.5+0\times\ln0.5]
$$

$$
L=-\ln0.5\approx0.6931
$$

one-hot 目標就像開關，只留下目標 token 的負對數機率。在這個例子中，start 的機率越高，損失越低；機率越低，損失越高。

## 6. 反向：決定如何調整權重

損失衡量目前的預測有多差。梯度回答的是：

> 如果某個參數稍微改變，損失會往哪個方向變化？

先區分三個術語：

- **導數（derivative）**：單一輸入變數改變時，函數的變化率。

- **偏導數（partial derivative）**：其他變數固定不變時，改變其中一個變數的影響。

- **梯度（gradient）**：由偏導數組成的向量。

反向傳播沿著計算路徑往回走，用連鎖律計算這些梯度。請見 [Karpathy, building micrograd, 38:40](https://www.youtube.com/watch?v=VMj-3S1tku0&t=2320s)。

### 6.1 從損失對 logit 的梯度開始

為了簡潔，寫成：

$$
z=z_{\text{start}},\qquad p=p_{\text{start}}
$$

因為 end 的分數固定為 0：

$$
p=\frac{e^z}{e^z+1},\qquad L=-\ln p
$$

第一步，求損失對機率的導數：

$$
\frac{\partial L}{\partial p}=-\frac{1}{p}=-2
$$

第二步，求機率對分數的導數。對 $p=\frac{e^z}{e^z+1}$ 套用商法則：分子的導數 × 分母，減去分子 × 分母的導數，再全部除以分母的平方：

$$
\frac{\partial p}{\partial z}
=\frac{e^z(e^z+1)-e^z e^z}{(e^z+1)^2}
=\frac{e^z}{(e^z+1)^2}
$$

因為 $p=\frac{e^z}{e^z+1}$，且 $1-p=\frac{1}{e^z+1}$，可以改寫成：

$$
\frac{\partial p}{\partial z}
=\frac{e^z}{e^z+1}\cdot\frac{1}{e^z+1}
=p(1-p)
$$

這一輪的 $p=0.5$，所以：

$$
\frac{\partial p}{\partial z}=0.5(1-0.5)=0.25
$$

用連鎖律相乘：

$$
\frac{\partial L}{\partial z}=\frac{\partial L}{\partial p}\frac{\partial p}{\partial z}=(-2)\times0.25=-0.5
$$

負號表示在局部範圍內，提高 start 的分數會讓損失下降。

### 6.2 把梯度傳回 $u$ 與 $h$

因為 $z=uh$：

$$
\frac{\partial L}{\partial u}=\frac{\partial L}{\partial z}\frac{\partial z}{\partial u}=(-0.5)\times h=-0.5
$$

而且：

$$
\frac{\partial L}{\partial h}=\frac{\partial L}{\partial z}\frac{\partial z}{\partial h}=(-0.5)\times u=0
$$

注意，$h$ 的值是 1，但梯度是 0。因為 $u=0$，$h$ 的變化仍會乘以 0，無法影響輸出分數。

### 6.3 通過 ReLU，回到 $w$

因為 $a=wx=1>0$，ReLU 在這裡的導數是 1。

此外：

$$
\frac{\partial a}{\partial w}=x=2
$$

因此：

$$
\frac{\partial L}{\partial w}=\frac{\partial L}{\partial h}\frac{\partial h}{\partial a}\frac{\partial a}{\partial w}=0\times1\times2=0
$$

**這一輪 $w$ 的梯度為零，是因為 $u=0$，不是因為 ReLU 擋住了梯度。**

### 6.4 連鎖律在做什麼？

完整的路徑是：

```text
前向：w → a → h → z → p → L
反向：L → p → z → h → a → w
```

要計算 $w$ 的梯度，就把沿途的局部導數相乘：

$$
\frac{\partial L}{\partial w}=\frac{\partial L}{\partial p}\frac{\partial p}{\partial z}\frac{\partial z}{\partial h}\frac{\partial h}{\partial a}\frac{\partial a}{\partial w}
$$

$$
=(-2)\times0.25\times0\times1\times2=0
$$

> 往回走，每一步都乘上局部導數。如果某個變數經由多條路徑影響損失，就把各條路徑的貢獻相加。

## 7. 更新：真正改變權重

算出梯度之後，我們才更新參數。這裡使用基本的梯度下降：

$$
\theta'=\theta-\eta\frac{\partial L}{\partial\theta}
$$

學習率 $\eta$ 控制更新的幅度。設 $\eta=0.5$：

$$
u'=0-0.5(-0.5)=0.25
$$

$$
w'=0.5-0.5(0)=0.5
$$

這一輪只有 $u$ 改變。**同一輪的所有梯度，都要用更新前的參數計算。不要先更新某個參數，再用它的新值去算其餘的梯度。**

## 8. 再次前向：檢查預測是否改善

用更新後的參數重新計算：

$$
h'=\operatorname{ReLU}(0.5\times2)=1
$$

$$
z'_{\text{start}}=0.25\times1=0.25
$$

新的機率是：

$$
p'_{\text{start}}=\frac{e^{0.25}}{e^{0.25}+e^0}\approx0.5622
$$

新的損失是：

$$
L'=-\ln p'_{\text{start}}\approx0.5759
$$

| 數值 | 更新前 | 更新後 |
|---|---|---|
| $u$ | 0 | 0.25 |
| $w$ | 0.5 | 0.5 |
| start 的 logit | 0 | 0.25 |
| start 的機率 | 50% | 約 56.22% |
| 損失 | 約 0.6931 | 約 0.5759 |

模型對這個範例的預測改善了。到了下一輪，$u$ 不再是 0，所以梯度也可能傳到 $w$。

### 8.1 第二輪訓練：前面的權重也開始學習

使用同樣的範例、模型與學習率 $\eta=0.5$。以下全都是這個教學模型的手算結果，不是課程的實驗資料。下標表示更新次數：一開始 $u_0=0$、$w_0=0.5$；第一次更新後，$u_1=0.25$、$w_1=0.5$。計算過程保留較多位數，只在顯示時四捨五入。

#### 步驟 1. 前向：從第一次更新後的權重開始

前一節最後那次前向傳播，也就是計算第二輪梯度所需的前向傳播：

$$
a_1=w_1x=0.5\times2=1,\qquad h_1=\operatorname{ReLU}(a_1)=1
$$

$$
z_1=u_1h_1=0.25,\qquad p_1=\frac{e^{0.25}}{e^{0.25}+1}\approx0.5621765
$$

$$
L_1=-\ln p_1\approx0.5759394
$$

#### 步驟 2. 反向：這次梯度會通過非零的 u

套用同樣的連鎖律，目標仍是 start：

$$
\frac{\partial L_1}{\partial z_1}=\left(-\frac{1}{p_1}\right)p_1(1-p_1)=p_1-1\approx-0.4378235
$$

傳到輸出權重：

$$
\frac{\partial L_1}{\partial u_1}=(p_1-1)h_1\approx-0.4378235
$$

傳到中間特徵：

$$
\frac{\partial L_1}{\partial h_1}=(p_1-1)u_1\approx-0.1094559
$$

因為 $a_1>0$，ReLU 的局部導數仍是 1：

$$
\frac{\partial L_1}{\partial w_1}=\frac{\partial L_1}{\partial h_1}\times1\times x\approx-0.1094559\times2\approx-0.2189117
$$

**這次 $w$ 的梯度不是零。** 第一輪的 $u_0=0$ 讓傳到網路前段的梯度變成零。第二輪的 $u_1=0.25$，則讓損失對中間特徵的依賴能傳回前面的權重。

#### 步驟 3. 更新：用同一組舊權重算出梯度，再更新兩者

$$
u_2=u_1-\eta\frac{\partial L_1}{\partial u_1}\approx0.25-0.5(-0.4378235)\approx0.4689117
$$

$$
w_2=w_1-\eta\frac{\partial L_1}{\partial w_1}\approx0.5-0.5(-0.2189117)\approx0.6094559
$$

不要先更新 $u$，再用 $u_2$ 計算這一輪 $w$ 的梯度。兩次更新都必須使用任何參數改變之前算好的梯度。

#### 步驟 4. 再次前向：驗證第二輪的結果

$$
h_2=\operatorname{ReLU}(w_2x)\approx1.2189117
$$

$$
z_2=u_2h_2\approx0.5715620
$$

$$
p_2=\frac{e^{z_2}}{e^{z_2}+1}\approx0.6391,\qquad L_2=-\ln p_2\approx0.4477
$$

| 數值 | 初始 | 第一次更新後 | 第二次更新後 |
|---|---|---|---|
| 權重 $u$ | 0 | 0.25 | 約 0.4689 |
| 權重 $w$ | 0.5 | 0.5 | 約 0.6095 |
| 中間特徵 $h$ | 1 | 1 | 約 1.2189 |
| start 的 logit | 0 | 0.25 | 約 0.5716 |
| start 的機率 | 50% | 約 56.22% | 約 63.91% |
| 損失 | 約 0.6931 | 約 0.5759 | 約 0.4477 |

**在第二輪中，輸出權重 $u$ 與產生中間特徵的權重 $w$ 都改變了。** 這說明只要計算路徑上的局部導數能讓梯度通過，反向傳播就能讓前面各層的參數學習。兩輪用的仍然只是同一個範例。這個範例的損失降低，不能證明模型能泛化到其他句子；梯度下降也不保證每一步的損失都會下降。

## 9. 總結

推論：

```text
上下文 → 前向 → 機率 → 選出 token → 接到上下文後面
```

這裡示範的訓練程序：

```text
上下文 + 目標 token → 前向 → 損失 → 反向 → 更新模型參數
```

> 推論用參數做預測；訓練用目標調整參數。

模型並不是單純存著一張固定的下一個單字機率表。在這個例子中，我們真正修改的數值是權重。logit 與機率則是用新權重重新計算出來的結果。
