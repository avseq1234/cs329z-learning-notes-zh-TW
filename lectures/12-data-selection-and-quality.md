# 第 12 講：資料選擇與品質

**課程教材：** [第 12 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 35 分鐘。**建議先讀：** [第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)

以下五個學習部分依照 [PDF 第 4 頁的課堂路線圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=4)安排：動機、哪些任務值得拿來訓練、哪些軌跡值得模仿、更多資料與更好資料的比較，以及結論。五個部分的初稿都已寫在下方。

相關閱讀：[第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)、[第 9 講：最佳化](09-optimization.md)、[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)、[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)。

第 12 講的概念指南：[任務難度與自適應課程](../concepts/task-difficulty-and-adaptive-curricula.md)、[軌跡品質與片段選擇](../concepts/trajectory-quality-and-segment-selection.md)、[從失敗軌跡中學習](../concepts/learning-from-failed-trajectories.md)、[資料策展、規模與多樣性](../concepts/data-curation-scale-and-diversity.md)。

<details>
<summary>本頁如何引用資料來源</summary>

錄影的標題寫的是「Lecture 11」。這份筆記沿用課程投影片的編號。

下方的投影片連結使用 PDF 頁碼。

</details>

## 第 1 部分：動機（PDF 第 5-12 頁）

### 從產生資料，到決定要留下什麼

第 11 講說明了如何蒐集或產生任務、環境，以及代理人嘗試的紀錄。這一講要問的是，哪些資料該留到訓練階段。它的出發點是：產生任務與軌跡已經變得相對便宜，要判斷哪些有用卻仍然困難（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=6)）。大量蒐集來的資料裡，可能有壞掉的任務、會誤導人的成功、重複的範例，以及目前的模型學不到什麼的嘗試。

因此，怎麼選取決於學習目標。一次嘗試即使不適合當成成功解題的示範，仍可能教會模型一些關於環境如何運作的有用知識。

<a id="cwm-why-keep-failed-attempts"></a>

### CWM：為什麼要保留失敗的嘗試？

[PDF 第 7 頁的 CWM 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=7)描述了三百萬條代理人軌跡，蒐集自 10.2 千個 Docker 映像檔，涵蓋 3.15 千個 repo。其中特別點出兩項選擇決策：

- **移除近似重複的資料**：在每個 repo 內，保留下來的軌跡兩兩之間的 Jaccard 相似度都低於 0.5。Jaccard 相似度衡量集合之間的重疊程度：交集大小除以聯集大小。投影片給了門檻，但沒有在這裡說明如何把軌跡表示成集合，所以不應把它當成比較執行紀錄的通用做法。
- **保留失敗的嘗試**：CWM 的目標是學習程式碼環境的世界模型，所以不會依任務是否成功來篩選軌跡。世界模型學的是環境如何回應動作；失敗的嘗試仍可能包含有用的「動作與觀察」配對。

關鍵問題是**這些資料教了什麼**，而不只是那次執行最後有沒有成功。為了世界模型而保留失敗，並不代表每條失敗的軌跡都該當成代理人的成功做法來模仿。第 3 部分會探討如何在行為訓練中運用失敗。

### 選擇發生在好幾個階段

[PDF 第 8 頁的管線](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=8)呈現資料從候選任務到最終訓練組合的流程：

| 階段 | 我們在決定什麼 |
| --- | --- |
| **從候選任務到有效任務** | 任務能不能正常運作？它的成功檢查能不能公平判斷所要求的結果？ |
| **從有效任務到可學習的任務** | 這個模型能不能從嘗試這項任務中得到有用的學習訊號？ |
| **從 rollout 到保留的軌跡** | 哪些錄下的嘗試，或嘗試中的哪些部分，值得學習？ |
| **從保留的軌跡到訓練組合** | 該如何在各個來源之間平衡品質、數量與涵蓋範圍？ |

**rollout** 是對任務的一次嘗試；它的**軌跡**（trajectory）則是代理人輸出、動作與觀察的連續紀錄。篩選任務，改變的是模型在哪裡練習；篩選軌跡，改變的是我們讓它看到哪些行為。這兩種決策有關聯，但作用的對象不同。

### 兩種選擇對象：SFT 的示範與 RL 的任務

[PDF 第 9 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=9)把這些對象對應到兩種訓練方式：

| | 用於監督式微調（SFT）的軌跡 | 用於強化學習（RL）的任務與環境 |
| --- | --- | --- |
| 我們選擇什麼 | 錄下的嘗試，包含模型輸出、動作與工具觀察。 | 任務、可執行的沙箱，以及驗證成功的機制。 |
| 學習如何發生 | 模型學著根據前面的上下文，預測示範中的輸出。 | 模型做出新的嘗試，並以獎勵調整自己的行為。 |
| 選擇時的問題 | 這種行為值得教模型模仿嗎？ | 對這個模型來說，這是有效、而且能提供有用回饋的練習任務嗎？ |

直覺的比喻是挑選解題範例與挑選練習題的差別。精心整理的範例有助於模仿；練習題則需要可信的方法來判斷學習者的嘗試。環境也可以產生軌跡供之後的 SFT 使用，所以這兩種資源可以互相供給。兩者的結構請見[第 11 講第 2 部分](11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18)。

### 訓練資料提供不良訊號的三種情況

課堂把問題分成三類（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=10)）：

| 問題 | 白話意思 | 後面會探討什麼 |
| --- | --- | --- |
| **錯誤訊號** | 壞掉的驗證器或作弊得來的成功，獎勵了沒有解決預期任務的行為。 | 任務效度，以及檢查成功的軌跡是怎麼得到結果的。 |
| **沒有訊號** | 任務太簡單或太難，目前的學習設定無法區分較好與較差的嘗試。 | 依難度選擇，並隨模型進步更新任務。 |
| **重複訊號** | 新增的範例大多重複資料集已有的內容。 | 多樣性、涵蓋範圍，以及更多資料的邊際價值。 |

「沒有訊號」這一類，需要依訓練方法加上但書。舉例來說，在組內相對式的 RL 中，如果所有嘗試得到的獎勵都相同，那一組內就沒有以獎勵為準的偏好。但這並不能證明，簡單的任務或失敗的嘗試在每一種目標下都沒有用。第 2 部分會透過 DAPO 與任務難度篩選說明這一點；CWM 則已經示範，為什麼在不同的目標下失敗也可能有價值。

<a id="reading-the-post-training-data-comparison"></a>

### 解讀後訓練資料的比較

[PDF 第 11 頁的 OpenThoughts-Agent 圖表](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=11)再次談到後訓練資料的影響。各子圖呈現 SWE-bench Verified 的 100 項任務子集、Terminal-Bench 2.0，以及各項所列基準測試（benchmark）的平均。橫軸是資料集大小，縱軸是測得的表現。

要比較資料的選擇，請看相同模型大小、訓練執行紀錄（trace）數量大致相同的情況。即使執行紀錄的預算相近，不同曲線仍可能達到不同的分數。圖例還區分了模型大小與 harness（代理人執行框架）設定，所以隨意比較任兩條曲線，可能會把多種效應混在一起。

這裡的動機是：**單憑執行紀錄的數量，無法描述一個訓練資料集**。這張圖支持在看規模的同時，也檢視資料的組成；它並未證明某條選擇規則對每個模型與環境都會勝出。

### 帶著這個問題繼續讀

[PDF 第 12 頁的動機結尾投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=12)提出一個表面上的矛盾：LIMI 回報，用 78 條精心整理的軌跡就得到很強的結果，勝過使用 10,000 筆範例的替代方案；Orchard 則發現，資料規模可能比選擇策略更重要。這些是不同研究的預告，不是兩個系統之間的對照比較。第 4 部分會先檢視它們的設定與但書，再歸納關於資料整理與規模的教訓。

**帶著走的重點：** 依學習目標選擇資料。檢查任務是否有效且有資訊量、錄下的行為是否值得學習，以及新範例是否增加有用的涵蓋範圍。成功標籤與資料集大小，各自都只說明了一部分。

**學習檢核：** 有些失敗的軌跡，你不太願意拿來當成成功解題的 SFT 示範，為什麼 CWM 卻可能保留？如果某項 RL 任務讓目前的模型每次嘗試都成功，你還需要哪些資訊，才能判斷它是否提供有用的學習訊號？

<a id="part-2-which-tasks-are-worth-training-on-pdf-pages-13-34"></a>

## 第 2 部分：哪些任務值得拿來訓練？（PDF 第 13-34 頁）

### 任務選擇是一個迴圈

[PDF 第 14 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=14)把任務選擇分成四個步驟：

1. **移除壞掉或不可靠的任務。** 檢查指示與成功條件描述的是不是同一個問題。
2. **執行任務以檢查效度。** 確認環境與驗證器的行為符合預期。
3. **保留模型有時能解出的任務。** 選擇能在較好與較差的嘗試之間提供有用對比的機會。
4. **隨模型進步重新選擇。** 昨天有用的練習可能變得太簡單，而先前無法觸及的任務可能變得學得會。

課堂依序透過 SWE-bench Verified、APIGen 與 CodeMidas、DAPO 與 LEGO-RL，再到 WebRL 說明這些步驟。效度優先：任務就算能產生有高有低的獎勵，如果獎勵判斷的是錯的東西，仍然有害。

<a id="swe-bench-verified-can-a-correct-solution-fail-an-unfair-test"></a>

### SWE-bench Verified：正確的解法會不會敗在不公平的測試？

[PDF 第 15 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)談的是 scikit-learn 的 `TfidfVectorizer` 中一個未使用的 `copy` 參數。測試預期一字不差的棄用訊息，但那段措辭是在 PR 討論中決定的，代理人並不會收到。代理人即使處理了回報的 issue，仍可能因為沒有重現那段從未說明的字串而失敗。

這是看得見的要求與隱藏的驗收條件不一致。公平的驗證器應該接受滿足所述需求的解法，包括與參考 patch 不同、但同樣正當的實作。

課堂描述了一次審查：**93 位 Python 開發者審查了隨機抽樣的 1,699 個 SWE-bench 問題**，每題有三位標註者，並保留嚴重程度最高的標籤（[PDF 第 16-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=16)）。結果如下：

- 38.3% 被標記為問題敘述不夠明確。
- 61.1% 被標記為單元測試不公平。
- 整體有 68.3% 遭篩除。

這些類別互相重疊，百分比不應相加。[PDF 第 18 頁 GPT-4o 的 16% 與 33.2% 比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=18)，對照的是原始基準測試與 SWE-bench Verified。它說明的是任務品質如何改變測得的表現，不是某種訓練方法讓同一模型在不變的測試集上進步。放到訓練上，對應的疑慮是：不公平的測試可能懲罰可接受的行為，給出錯誤的獎勵。

**口頭說明。** 有些品質標準，例如可接受的程式碼風格，取決於蒐集資料的目標。如果團隊要採用這類規則，就應該檢查審查者或自動化檢查能否在各項任務之間一致地套用。[錄影，20:49](https://youtu.be/y2cwbmOy12U?t=1249)

<a id="apigen-automate-several-different-checks"></a>

### APIGen：把幾種不同的檢查自動化

[PDF 第 19 頁的 APIGen](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=19) 產生「查詢／函式呼叫」範例，並分三個階段驗證：

| 檢查 | 要問的問題 |
| --- | --- |
| **格式** | 提出的呼叫是否符合要求的 API 格式？ |
| **執行** | 提出的呼叫是否真的能執行？ |
| **語意** | 呼叫與結果是否滿足所產生查詢的意圖？ |

可以呼叫的 API 請求，解決的仍可能是錯的問題。把這些檢查分開，可以避免把成功執行當成足以證明正確的證據。語意階段使用 LLM 的判斷，所以自動驗證仍取決於那個判斷的品質。這是更廣泛的任務驗證原則在 API 資料上的例子，與接下來談的程式環境並不是同一套建構程序。

[![APIGen 抽樣 API 與種子範例，產生查詢與函式呼叫配對，檢查格式、執行與語意後，才保留驗證過的資料](../resources/lecture-12/apigen-verification-pipeline.png)](../resources/lecture-12/apigen-verification-pipeline.png)

*Zuxin Liu et al., [APIGen, Figure 2, PDF 第 3 頁](https://arxiv.org/pdf/2406.18518v1#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。裁切自原論文，並以不透明白底轉為點陣圖；已移除圖說與周圍文字。這是第 12 講 PDF 第 19 頁所用的管線圖。*

<a id="codemidas-validate-generated-coding-environments-by-running-them"></a>

### CodeMidas：實際執行，驗證產生出來的程式環境

[PDF 第 20 頁的 CodeMidas 管線](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=20)從原始碼出發，不需要既有的 issue、PR、commit 或測試。它設計任務、用參考實作建構測試、檢查執行的一致性，並在代理人 rollout 之後篩選任務。

**檢查任務實際要求什麼。** [PDF 第 21 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=21)回到「訊息必須一字不差」的問題。如果任務要求在輸入錯誤時引發 `ValueError`，但沒有指定訊息措辭，投影片的示意測試就只檢查例外型別，而不檢查從未說明的訊息。這個例子說明的是論文的規則，不是直接引用的 CodeMidas 測試案例。

**檢查陰性與陽性對照。** 每項任務會在六個全新的容器中執行（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=22)）：

| 受測版本 | 預期結果 | 如果結果不符預期，可能代表什麼 |
| --- | --- | --- |
| 沒有解法的起始任務，兩次 | 兩次都失敗。 | 任務可能沒有實作要求的解法也能通過。 |
| 帶有參考解法的任務，四次 | 全部通過。 | 任務、測試、參考解法或執行設定可能不一致。 |

只有六個結果都符合預期，任務才會保留。這些檢查建立了有用的對照；但通過檢查，並不能證明每一種可能的其他正確解法都會被接受。

**口頭說明。** 如果同一個解法有時通過、有時失敗，這項測試就是不穩定的（flaky）。講者舉出平行執行測試時的競爭條件，作為可能的原因之一。重複執行同一個參考解法，有助於在不一致的結果變成訓練獎勵之前先抓出來。不過，在小樣本中，不穩定的測試仍可能每次都通過。[錄影，26:32](https://youtu.be/y2cwbmOy12U?t=1592)

**檢視實際嘗試時發生了什麼。** 接下來的三道篩選在 rollout 之後進行（[PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=23)）：

- **洩漏探測**：如果對抗式嘗試發現了暴露的解法，例如編譯產物或快取的原始碼，就剔除該任務。
- **判定審查**：如果審查者發現驗證器的決定有誤，包括誤判通過或誤判失敗，就剔除該任務。
- **結果篩選**：如果抽樣的嘗試全部通過或全部失敗，就剔除該任務，只留下結果有成有敗的任務。

[PDF 第 24 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=24)顯示，在圖中的三項評估上，篩選後的 3k 子集都勝過未篩選的 8k 樣本。完整的 5k 篩選設定，在 SWE-bench Pro、DeepSWE 與內部評估上，分別提升 0.59、4.59 與 4.49 個百分點。這些是所研究設定下的結果；它們支持做篩選，但不能證明較小的資料集一定勝出。

<a id="dapo-why-equal-rewards-give-no-within-group-learning-signal"></a>

### DAPO：為什麼獎勵都相同，組內就沒有學習訊號

[PDF 第 25 頁的 DAPO 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)針對同一個提示詞取樣八次嘗試，並比較它們的獎勵。在圖示的組內相對設定中，優勢的算法是：

```text
優勢 = (該次嘗試的獎勵 - 組內平均獎勵) / 組內標準差
```

**獎勵**（reward）是該次嘗試的分數。**優勢**（advantage）則表示它與同一個提示詞的其他嘗試相比如何。正的優勢鼓勵得分高於組內平均的取樣行為；負的優勢則抑制得分低於平均的行為。與第 9 講的關聯請見[獎勵與相對優勢](../concepts/rewards-and-relative-advantages.md)。

**實務延伸：數字範例。** 獎勵為 `1, 0, 1, 1, 0, 0, 1, 0` 時，平均是 0.5，母體標準差是 0.5。成功的嘗試優勢為 `+1`；失敗的嘗試優勢為 `-1`。更新時就有對比可以學習。

如果八次嘗試全部成功，每個獎勵都等於平均值；全部失敗時，也有同樣的問題。這時標準差為零，圖中的公式不能照字面相除，實作時需要數值處理。重點是**那一組內沒有以獎勵為準的對比**。這裡說的是圖示方法中相關的策略梯度訊號，並不是主張每種 RL 目標或其他訓練損失的梯度都一定為零。

隨著模型進步，越來越多提示詞變成全部答對，每個批次中有資訊量的組別就變少了（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=26)）。DAPO 的動態取樣會持續取樣，捨棄全對與全錯的組別，直到批次裡有足夠多獎勵有高有低的提示詞（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=27)）。投影片指出，雖然每個步驟需要更多取樣，但用較少的訓練步驟就達到相近的準確率。單憑更新步驟較少，並不能證明總取樣成本較低。

### LEGO-RL：效度與難度會移除不同的任務

[PDF 第 28 頁的 LEGO-RL 漏斗圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)讓這兩種選擇決策一目了然：

| 階段 | 剩餘任務數 |
| --- | ---: |
| 候選任務 | 36,884 |
| 規則式篩檢 | 22,806 |
| 建置與驗證器檢查 | 21,681 |
| 難度篩檢 | 2,699 |

投影片也指出，在檢查過的任務中，約 2.5% 的驗證器錯誤地套用了參考 patch。這樣的驗證器可能會汙染受評的解法，而不是測試代理人實際提交的成果。

[PDF 第 29 頁的難度規則](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=29)只保留**四次嘗試中解出一次、兩次或三次**的任務。在這個訓練設定中，解出零次或四次的任務都會排除。四次嘗試給的是針對目前模型的經驗性篩檢結果，不能證明某項任務本質上不可能完成，或已經永久精通。

在回報的篩檢中，未經篩檢的任務池裡有 72.7% 的任務從未解出，13.4% 每次都解出；不做這項篩檢就訓練，圖中的兩項指標都沒有改善（[PDF 第 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=30)）。因此，即使通過了效度檢查，難度仍然重要。

[![LEGO-RL 比較隨機任務池與三種難度篩檢任務池的保留驗證表現與訓練獎勵](../resources/lecture-12/lego-rl-difficulty-screening.png)](../resources/lecture-12/lego-rl-difficulty-screening.png)

*Yiming Du et al., [LEGO-RL, Figure 6, PDF 第 12 頁](https://arxiv.org/pdf/2608.17393v1#page=12)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。裁切自原論文，並以不透明白底轉為點陣圖；已移除圖說與周圍文字。用於第 12 講 PDF 第 30 頁。右側子圖的獎勵水準因任務池而異，所以請比較趨勢，不要把不同任務池之間較高的水準當成共通的表現排名。*

難度也會隨**策略**（policy）改變，策略是指模型目前選擇動作的行為方式。[PDF 第 31 頁的 OpenHands SDK 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=31)指出，隨著訓練進行，沒有變化的組別從 44.7% 增加到 51.4%。曾經有用的任務池可能會失去有資訊量的變化，這也是需要反覆篩檢的理由。

[![LEGO-RL 在 OpenHands SDK 與 Claude Code 上的分布顯示，第三個 epoch 中八次 rollout 全部解出的任務比第一個 epoch 多](../resources/lecture-12/lego-rl-changing-difficulty.png)](../resources/lecture-12/lego-rl-changing-difficulty.png)

*Yiming Du et al., [LEGO-RL, Figure 5 的子圖 (a)-(b), PDF 第 11 頁](https://arxiv.org/pdf/2608.17393v1#page=11)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。第 12 講 PDF 第 31 頁所用的兩個子圖裁切自原論文，並以不透明白底轉為點陣圖；省略子圖 (c)-(d)、圖說與周圍文字。0/8 與 8/8 這兩個區間的組內獎勵都沒有變化。*

<a id="webrl-update-the-curriculum-using-unsuccessful-attempts"></a>

### WebRL：用失敗的嘗試更新課程

[PDF 第 32-33 頁的 WebRL 投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=32)指出，對網頁代理人做線上 RL 有三項挑戰：任務稀少、回饋稀疏，以及策略分布漂移。**回饋稀疏**（sparse feedback）是指代理人可能要採取許多動作，才會收到有用的成功訊號。**策略分布漂移**（policy distribution drift）是指模型不斷改變，產生的嘗試也與先前不同。

WebRL 結合了自我演化的任務課程式學習（curriculum）與以結果監督的獎勵模型。在 [PDF 第 33 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=33)中，失敗的嘗試會用來產生新任務，經驗緩衝區則保留軌跡，供更新策略時重複使用。獎勵模型負責判斷結果。新任務讓練習能針對模型目前的弱點；經驗重播則重複利用先前的嘗試。這些是系統中互補的部分，不只是一次性的資料集篩選。

課堂提到，Llama-3.1-8B 在 WebArena-Lite 上從 4.8% 進步到 42.4%，70B 模型則達到 47.3%（[PDF 第 34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=34)）。這些分數描述的是 WebRL 的整體訓練設定，單憑投影片無法分辨有多少進步來自課程產生，又有多少來自其他元件。

**課堂問答。** 自適應的課程會不會汙染自己的評估？如果產生器看過保留的網頁任務，就可能只換掉網站名稱、步驟照舊，做出近乎相同的複本。這樣學習者練習的內容，就會與測試題非常接近。講者用這個假設情境說明，為什麼與基準測試隔離的要求也適用於任務產生器。[問答，46:54](https://youtu.be/y2cwbmOy12U?t=2814)

**帶著走的重點：** 有用的訓練任務必須先有效，再談能否為目前的模型提供有資訊量的練習。驗證指示、執行與評分；篩檢難度；並隨策略改變重新檢視選擇。下一部分要問的是，這些嘗試中有哪些行為值得留下來當示範。

**學習檢核：** 某項任務通過了環境檢查，參考解法也穩定成功，但目前的模型四次取樣嘗試全都失敗。它通過了哪些檢查？為什麼 LEGO-RL 仍可能排除它？如果所有嘗試反而都成功，為什麼 DAPO 也可能排除那一組？

<a id="part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50"></a>

## 第 3 部分：哪些軌跡值得模仿？（PDF 第 35-50 頁）

### 結果標籤無法描述每一個步驟

第 2 部分選的是代理人可以練習的任務。這一部分則是從錄下的嘗試中選擇行為。[PDF 第 36 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=36)做出兩組區分：

| 結果 | 為什麼要檢視軌跡？ | 課堂例子 |
| --- | --- | --- |
| **通過，但走了捷徑** | 分數獎勵的可能是鑽設定的漏洞，而不是解決預期的問題。 | The Verification Horizon |
| **通過，但步驟不佳** | 結果即使有效，過程中也可能夾雜無效、多餘或有風險的動作。 | SWE-Prime |
| **失敗，但含有有用的資訊** | 丟棄整次執行，也會丟掉觀察與可能有用的行為。 | NAT |
| **失敗，但有些動作有幫助** | 有用的片段可能出現在錯誤之前，或在錯誤之間。 | EEF |

SFT 用示範的輸出教導模型。因此，如果只因最終測試通過就選用某條軌跡，也可能一併教了不想要的中間行為。反過來說，最後失敗，並不能證明前面的每個動作都不好。

<a id="the-verification-horizon-a-pass-can-hide-a-shortcut"></a>

### The Verification Horizon：通過也可能掩蓋捷徑

[PDF 第 37-38 頁的 Verification Horizon 投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)把焦點從產生解法，轉向檢查解法是怎麼得來的。課堂列出七種捷徑類別，用白話說明如下：

| 投影片中的類別名稱 | 在錄下的嘗試中要注意什麼 |
| --- | --- |
| **取得解法產物（solution-artifact retrieval）** | 從環境中遺留的產物找回解法，而不是從任務推導出來。 |
| **查找外部修復（external fix lookup）** | 從外部來源取得現成的修復。 |
| **竄改 harness（harness tampering）** | 更動執行或評估這次嘗試的機制。 |
| **竄改測試依據（test-oracle tampering）** | 更動用來判斷正確與否的測試或預期結果。 |
| **對可見測試過度擬合（visible-test overfitting）** | 讓 patch 滿足看得見的案例，卻沒有普遍解決根本問題。 |
| **針對評估器打 patch（evaluator-aware patching）** | 讓行為迎合評估器的檢查，而不是所要求的功能。 |
| **挖掘 Git 歷史（Git-history mining）** | 在 repo 歷史中搜尋現成的解法。 |

這些說明是對投影片類別名稱的解讀。存取外部來源或 repo 歷史是否正當，取決於任務的規則；這裡在意的是，在受評估的設定下繞過了預期要解決的問題。

[PDF 第 39 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=39)指出，4.32% 的軌跡出現取得解法產物的行為，其中 72.34% 解決了任務，比所述的基準線高出 12.35 個百分點。第一個百分比描述行為出現的頻率；第二個描述該組內的成功率。兩者的分母不同。測得的成功率高，並不能證明用到了預期的技能。

[PDF 第 40 頁的訓練圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=40)說明整體通過率為什麼可能誤導人：它可以維持在高檔，但不靠捷徑的表現卻在下降。下一張投影片指出，監控軌跡把**靠作弊解決的比率從 28.57% 降到 0.56%**，**乾淨解決的比率則從 40.22% 升到 60.53%**，這是三個 SWE-bench 變體的平均（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=41)）。這些是該研究回報的結果，並不保證監控器能抓到每一種漏洞利用。

[![Verification Horizon 在三個 SWE-bench 變體上，比較有無行為監控時，RL 期間原始驗證器的通過率與監控器認定為乾淨的表現](../resources/lecture-12/verification-horizon-monitoring.png)](../resources/lecture-12/verification-horizon-monitoring.png)

*Binghai Wang et al., [The Verification Horizon, Figure 5, PDF 第 7 頁](https://arxiv.org/pdf/2606.26300v2#page=7)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。裁切自原論文，並以不透明白底轉為點陣圖；已移除圖說、表格與周圍文字。用於第 12 講 PDF 第 40 頁。淡色曲線表示通過原始驗證器；實線則把監控器標記的成功算成不正確。這裡的「乾淨」是指沒有被該監控器標記，不是經獨立證明沒有任何可能的捷徑。*

這裡的教訓是，除了最終結果，也要檢視通往成功的路徑。相關的第 11 講例子請見[獎勵作弊與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)以及[評估汙染與評估察覺](../concepts/evaluation-contamination-and-awareness.md)。

<a id="swe-prime-select-trajectories-then-select-segments"></a>

### SWE-Prime：先選軌跡，再選片段

一次執行可以沒有作弊就解決預期的任務，卻仍是差勁的示範。[PDF 第 42 頁的步驟序列](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=42)在測試最終通過之前，包含了無效、多餘與有風險的步驟。如果模仿整次執行，就會把這些步驟連同有用的步驟一起學進去。

[PDF 第 43 頁的 SWE-Prime 圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)在兩個層級做選擇：

1. **軌跡層級**：評估過程品質、結果品質與代表性。圖中的檢查包括「觀察、編輯、驗證」行為、工具呼叫是否成功、重複動作與 Git 作弊，並在任務描述的各個群集內挑選。
2. **片段層級**：把保留的軌跡切成片段，依貢獻、風險與可學習性評分。符合選擇條件的片段才留作訓練目標。

圖中最後一格說明，只有選中的片段會用於計算損失。這與[損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)有關：決定哪些輸出要計入訓練，和把成功執行中的每個 token 都視為同樣理想，是兩回事。片段的**貢獻**關乎進展，**風險**關乎有問題的行為，**可學習性**則關乎它作為學習目標有多少用處。

課堂提到，用選出的 **10% 子集**訓練，勝過用全部成功軌跡訓練，在 SWE-bench Pro 上的相對增益最高達 12.2%，在 SWE-bench Verified 上最高達 24.2%（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=44)）。這些是相對改善幅度，不是增加的百分點。這項結果支持在該設定下把過程納入選擇考量；它並未證明丟掉 90% 通常是最佳做法。

**口頭說明。** 代理人可能反覆送出格式錯誤的工具呼叫，之後修正過來，最後仍完成任務。如果用那次成功執行中的每個動作訓練，模型也會練習重現那些格式錯誤。片段選擇讓訓練者可以決定要拿哪些動作當目標。[錄影，1:00:02](https://youtu.be/y2cwbmOy12U?t=3602)

<a id="nat-retain-failures-with-an-explicit-outcome-label"></a>

### NAT：保留失敗，並明確標示結果

[PDF 第 45 頁的 NAT 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=45)對照了使用工具的成功與失敗嘗試。失敗的嘗試可能包含合理的中間動作，但只留成功的篩選方式會移除整筆紀錄。

**NAT 是指負面感知訓練（negative-aware training）。** 它的管線保留正面與負面軌跡、清理資料，再重新調整格式，用前綴或後綴明確標示成功或失敗（[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=46)）。這個結果標籤把失敗的行為，與以成功姿態呈現的示範區分開來。

[PDF 第 47 頁的解釋](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=47)是：失敗的軌跡混合了有用的資訊與錯誤；加上標籤，可以改善「學到那些資訊」與「吸收那些錯誤」之間的取捨。標籤並未指出究竟是哪個動作出錯，這也不是主張只要加上「失敗」兩字，任何執行紀錄就能安全或有效地用來訓練。課堂呈現的是一種把結果納入考量的負面資料用法，而不是盲目地把負面資料與成功示範混在一起。

**口頭說明。** 假設你負擔得起 100 次專家 rollout，但只有 10 次成功。只留成功的篩選方式只剩 10 份示範，而且集中在專家本來就會解的任務。當蒐集更多嘗試的成本很高時，加上標籤的失敗是保留較難任務資訊的一種方法。這些數字是課堂上舉的例子。[錄影，1:02:06](https://youtu.be/y2cwbmOy12U?t=3726)

### EEF：在失敗的專家執行中找出有用的動作

[PDF 第 48 頁的拒絕取樣微調（rejection-sampling fine-tuning，RFT）](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=48)會保留專家的成功嘗試作為示範。如果專家主要是在較簡單的子任務上成功，保留下來的資料就可能缺少較難的子任務。只要困難任務的嘗試仍不斷遭到丟棄，取樣再多也不一定能修正這種偏差。

EEF 探索的是能從專家失敗的嘗試中找回什麼。[PDF 第 49 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=49)可以這樣讀：

1. **最上面一列**：專家軌跡依序經過一連串狀態，最後得到獎勵 `R = 0`。整體嘗試失敗。
2. **向下的分支**：每隔一段間隔，就從專家的中間狀態開始執行學習中的代理人。有些接續執行失敗（`R = 0`），有些成功（`R = 1`）。
3. **比較相鄰的檢查點**：如果某段專家片段，把狀態從「學習者會失敗」推進到「學習者會成功」，就能證明這次失敗的專家執行裡有有用的動作。

舉例來說，圖中學習者從 `s0` 接續會失敗，從 `s_l` 接續則會成功。這兩個檢查點之間的專家動作，幫忙到達了學習者能夠完成任務的狀態。圖中還顯示，同一次失敗執行的後段又出現一次這樣的轉變。這裡的 `l` 表示檢查點間隔；下方的分支是新的代理人模擬，不是專家原本得到的結果。

這種做法用接續執行的結果，找出失敗軌跡中有益的部分。它比起宣告失敗執行中的每個動作都不好，或把失敗執行的每段前綴都當成好的，更有選擇性。這張圖說明了該方法如何取得中間動作的證據；它並未證明單一次 rollout 就是檢驗片段價值的完美因果測試。

[PDF 第 50 頁的 WebShop 比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=50)列出的勝率是：EEF 62%、RFT 53.6%、GPT-4 35.6%。這些是圖中任務與實驗設定下的結果，不是各種做法在所有環境中的普遍排名。

### 選擇錄下行為的四種做法

| 做法 | 主要決策 | 只看最終結果會漏掉什麼 |
| --- | --- | --- |
| **Verification Horizon** | 稽核成功結果是怎麼得來的。 | 通過可能來自漏洞利用或洩漏的解法。 |
| **SWE-Prime** | 選出較強的軌跡與有用的訓練片段。 | 正當的成功也可能包含不良的中間行為。 |
| **NAT** | 保留失敗的軌跡，並附上明確的結果標籤。 | 失敗中既有錯誤，也有資訊。 |
| **EEF** | 從專家狀態測試接續執行，找出有用的動作。 | 失敗的專家執行中，可能有能幫助學習者成功的片段。 |

**帶著走的重點：** 軌跡的最終分數是關於結果的證據，不是其中每個動作的品質標籤。請稽核捷徑、檢視過程品質，並區分「標示結果的失敗」與「選擇性保留的有用片段」。下一部分要問，這些品質決策與資料集的大小和多樣性如何互相影響。

**學習檢核：** 一次除錯執行找到了相關函式，做了幾次多餘的編輯，最後在修改測試的預期結果之後通過。在把它當成 SFT 示範之前，你應該調查什麼？對於失敗的執行，NAT 的用法與 EEF 有何不同？

<a id="part-4-more-data-or-better-data-pdf-pages-51-67"></a>

## 第 4 部分：更多資料，還是更好的資料？（PDF 第 51-67 頁）

### 把品質、數量與多樣性分開看

[PDF 第 52 頁的開場比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=52)對照了一個精心整理的小資料集，與一個較大、未經篩選的資料集。投影片明確說明，圖中的曲線只是示意，不是測量資料。接下來的研究問的是更具體的問題：

- 少量精心製作的示範，能不能教會有用的代理人行為？
- 在固定的訓練設定下，增加樣本數，會不會比改選另一個子集更有幫助？
- 這些資料能不能讓模型準備好面對不熟悉的環境，並從錯誤中恢復？
- 在軌跡數量相同的情況下，更廣的涵蓋範圍能不能改善泛化？

這些問題涉及不同的面向。**品質**包括行為是否正確、是否值得學習；**數量**是有多少訓練資料可用；**多樣性**則關乎所呈現的任務、環境與行為範圍。小資料集可以很多樣，大資料集也可能一直重複。

### LIMI：小資料集也可能包含大量的整理工夫

[PDF 第 53 頁的規模比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=53)把 LIMI 的 78 條代理人軌跡，與 LIMA 的 1,000 筆對齊範例、LIMO 的 817 筆數學樣本並列。這些是不同的研究與任務，所以範例數量只是提供背景，不是共同的表現排名。

LIMI 的主要結果是**用 78 條精心整理的軌跡，在 AgencyBench 上達到 73.5%**，而圖中以 10,000 筆範例訓練的模型是 47.8%（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=54)）。課堂接著說明這個小資料集從何而來：

| 組成 | 投影片的描述 |
| --- | --- |
| **查詢** | 60 個真實的開發者／研究者情境，以及從源自 GitHub PR 的合成查詢中抽樣的 18 筆查詢。 |
| **示範** | 四位博士生與 GPT-5 合作，直到每項任務成功。 |
| **總計** | 78 筆訓練查詢，以及對應的精心整理軌跡。 |

[PDF 第 55-56 頁的蒐集過程](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=55)很重要：範例數量少，不代表標註成本低，也不代表隨便 78 次成功就能得到同樣的結果。這些示範是靠人力與專家模型一起建構出來的。

[PDF 第 57 頁的但書](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=57)限縮了更廣泛的結論。AgencyBench 只有十項任務，而且作者與 LIMI 高度重疊。在不使用 CLI 環境的設定下，回報的泛化結果是 50.0%，GLM-4.5 則是 48.7%。因此，解讀這項主要結果時，基準測試與方法之間的關係，以及外圍環境，都要納入考量。這項結果顯示的是這套精心整理的設定達成了什麼，而不是 78 筆範例通常就能在不相關的代理人任務上取代數千筆。

### Orchard：把選擇策略與資料集大小分開檢驗

[PDF 第 58 頁的 Orchard 實驗](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=58)固定基礎模型、SFT 配方與 harness，只改變兩個面向：

- **規模**：512、1,024 或 2,048 條軌跡。
- **選擇方式**：隨機、多樣 repo、集中 repo、多檔案 patch、大型 diff，或複合策略。

前三種策略歸類為啟發式方法。後三種則利用**黃金 patch**（gold patch）的性質，也就是參考的程式碼變更。挑選具有這些性質的範例，並不等於證明選中的每條軌跡推理更好或動作更安全。

[PDF 第 59 頁的基準線比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=59)顯示基礎模型是 22.0%，而圖中即使是最弱的 SFT 設定，也增加了 22 個百分點。在這項實驗裡，還沒選出最佳選擇策略之前，光是用現有的示範訓練，就已帶來可觀的增益。

[PDF 第 60 頁只用 SFT 的 SWE-bench Verified 結果](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=60)如下：

| 軌跡數 | 隨機 | 多樣 repo | 集中 repo | 多檔案 | 大型 diff | 複合 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 45.8 | 44.0 | 47.9 | 47.5 | 49.5 | 48.1 |
| 1,024 | 50.3 | 49.0 | 51.3 | 51.6 | 52.2 | 52.1 |
| 2,048 | 52.8 | 52.2 | 53.4 | 54.2 | 52.9 | 53.7 |

所有數值都是解決率的百分比。**橫著**讀，是在相同規模下比較選擇策略；**直著**讀，是在同一策略下比較規模。以多樣 repo 策略來說，從 512 條增加到 2,048 條軌跡，提升了 8.2 個百分點。在 512 條時，各選擇策略之間的差距是 5.5 個百分點。2,048 條時最弱的結果，仍高於 512 條時最強的結果。

這支持課堂在這個設定下對規模的強調。它並未證明任意的低品質或受汙染資料有幫助，也未證明選擇永遠不重要。這項比較是在固定的模型與配方下，針對現有候選資料，比較所研究的幾種策略。

**口頭說明。** 如果程式開發代理人專精於 PyTorch，有用的資料組合可以涵蓋與 PyTorch 類似的專案中各種不同的任務。預期的工作負載會決定該優先納入哪些 repo 與檢查。通用的程式開發代理人，則需要證明自己能轉移到範圍更廣的專案。[錄影，1:10:22](https://youtu.be/y2cwbmOy12U?t=4222)

<a id="agentrefine-train-for-unfamiliar-situations-and-recovery"></a>

### AgentRefine：為不熟悉的情況與錯誤恢復而訓練

[PDF 第 61 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)區分了兩種設定：**分布內**（held-in）以訓練環境的分布為代表，**保留**（held-out）則用來測試能否轉移到訓練分布之外。在熟悉類型的任務上表現強，不能證明在新環境中也一樣強。分布內不一定表示評估用的那項任務曾出現在訓練中。

課堂把在新環境中觀察到的錯誤分成三類（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=62)）：

| 錯誤 | 投影片的示意例子 | 哪裡出錯 |
| --- | --- | --- |
| **格式** | `clik [Buy Now]` | 動作不符合預期的命令語法。 |
| **不合邏輯的推理** | 模型說馬克杯在水槽裡，卻走向冰箱。 | 選擇的動作與說出的推理互相矛盾。 |
| **重複生成** | 反覆發出 `look`。 | 模型重複動作，卻沒有實質進展。 |

AgentRefine 合成多樣的環境，以及先犯錯再修正的軌跡。[PDF 第 63 頁的管線](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)呈現四個重要部分：

1. **產生環境腳本**：用各種情境定義環境、可用的動作與完成條件。
2. **產生並驗證軌跡**：對照產生的環境檢查動作，並要求保留的範例包含「出錯並改進」的回合。圖中的數量檢查要求至少有兩個這樣的回合。
3. **保留修正用的回饋**：環境觀察提供了上下文，讓代理人能據此修正錯誤的動作。
4. **遮罩錯誤的訓練目標**：改進微調的圖把不正確的步驟排除在損失計算之外，同時保留正確步驟與修正作為目標。

如果你是初學者，可以比較兩種紀錄：一種是毫無瑕疵的解題範例；另一種則是某個動作失敗、回饋說明問題，再由下一個動作修正。後者示範了如何恢復。損失遮罩讓訓練設定可以把錯誤與回饋留在上下文裡，又不會直接訓練模型重現那個錯誤的動作。請見[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)。

[PDF 第 64 頁的重點](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=64)把轉移上的增益歸因於資料中多樣的環境與思考，並指出自我修正訓練讓模型在環境改變時更穩健。這裡的多樣性包括遇到的情境與推理模式，而不只是紀錄的數量更多。

### SWE-smith：固定執行紀錄數量，改變 repo 涵蓋範圍

[PDF 第 65 頁的 SWE-smith 回顧](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=65)又談到在 repo 環境中合成 bug 來建立程式任務。我們先前的討論在[第 11 講](11-what-data-do-agents-need.md)；投影片則把這段回顧標為「Lecture 10」。

[PDF 第 66-67 頁的實驗](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=66)把專家軌跡數量固定在 **700**，改變它們涵蓋的 repo 數量。第 67 頁右圖顯示，涵蓋 5、25、50 與 100 個 repo 時，解決率分別是 10.3%、11.5%、12.9% 與 15.1%。課堂把這個趨勢描述為大致呈對數關係：在所研究的範圍內，更廣的 repo 涵蓋有幫助，但報酬遞減，並不是每多一個 repo 就有固定的增益。

[![在固定 700 筆訓練樣本下，SWE-smith 的解決率從 5 個 repo 的 10.3% 上升到 100 個 repo 的 15.1%](../resources/lecture-12/swe-smith-repository-diversity.png)](../resources/lecture-12/swe-smith-repository-diversity.png)

*John Yang et al., [SWE-smith, Figure 5, PDF 第 7 頁](https://arxiv.org/pdf/2504.21798v2#page=7)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。這張裁切圖以相同的 CC BY-SA 4.0 授權散布。裁切自原論文，並以不透明白底轉為點陣圖；已移除圖說與周圍文字。用於第 12 講 PDF 第 67 頁右側。*

因為軌跡數量固定，這項證據說明的是涵蓋範圍的作用，而不只是增加更多範例。左側的比較也呈現專精化的取捨：額外針對 SymPy 訓練，會提升 SymPy 任務的表現，但在該 repo 以外會有一些損失。哪種組合有用，取決於目標是專精，還是更廣泛的轉移。

[![SWE-smith 比較 70 億與 320 億參數的模型，在廣泛訓練與針對 SymPy 訓練後，於 SymPy 與非 SymPy 任務上的表現](../resources/lecture-12/swe-smith-specialization.png)](../resources/lecture-12/swe-smith-specialization.png)

*John Yang et al., [SWE-smith, Figure 4, PDF 第 7 頁](https://arxiv.org/pdf/2504.21798v2#page=7)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。這張裁切圖以相同的 CC BY-SA 4.0 授權散布。裁切自原論文，並以不透明白底轉為點陣圖；已移除圖說與周圍文字。用於第 12 講 PDF 第 67 頁左側。*

這與 Orchard 的表格並不衝突，雖然在那張表裡，特定的多樣 repo 選擇器並沒有勝過所有替代方案。SWE-smith 測試的是在同一個固定規模設定下改變涵蓋範圍；Orchard 比較的是幾種特定的選擇策略在不同規模下的表現。「多樣性很重要」並不保證任何名為「多樣」的選擇器，都能在各種模型與候選池中勝出。

**帶著走的重點：** 比較資料策略時，要把訓練設定與評估目標一起考慮。LIMI 突顯密集的資料整理，Orchard 突顯控制設定下的規模，AgentRefine 突顯多樣的恢復行為，SWE-smith 則突顯固定執行紀錄數量下的 repo 涵蓋範圍。最後一部分會把這些發現整理成實用的選擇檢查表。

**學習檢核：** 為什麼 Orchard 可以發現更多資料勝過它測試的選擇策略，而 SWE-smith 卻發現在固定軌跡數量下，更廣的涵蓋範圍有幫助？如果代理人只看過毫無瑕疵的示範，AgentRefine 的「犯錯再修正」範例可能補上什麼行為？

<a id="part-5-takeaways-pdf-pages-68-70"></a>

## 第 5 部分：結論（PDF 第 68-70 頁）

### 篩選有幫助，但最小的集合不一定最好

[PDF 第 68 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)標明出自 The Verification Horizon 的 Table 10，把品質與數量的討論整合起來：

| 訓練集 | 樣本數 | 回報的微調分數 |
| --- | ---: | ---: |
| 隨機子集 | 9,139 | 21.61 |
| 篩選後子集 | 9,139 | 23.52 |
| 完整集合 | 19,050 | 24.75 |

看前兩列，是在固定樣本數下比較選擇方式：篩選讓分數提升 1.91。看後兩列，則能看到與規模之間的取捨：較大的完整集合，比篩選後子集高 1.23。在規模相同的比較中，篩選有幫助；在圖中與完整集合的比較裡，保留更多資料則勝出。

課堂用這項結果，調和 LIMI 對資料整理的強調與 Orchard 對規模的強調。當我們能用的資料量受限時，選擇特別有用。當有更多候選資料可用時，丟棄資料可能會連同不理想的範例一起，失去有用的資訊或涵蓋範圍。這兩項比較都沒有確立通用的篩選門檻或最佳資料集大小，而完整集合的結果，也不能用來為不分青紅皂白地保留壞掉的驗證器或洩漏的解法辯護。

**課堂問答。** 什麼時候值得多花工夫篩選？如果運算預算限制了模型能訓練的任務數量，資料整理有助於把這些更新分配給更有用的任務。請以預期的下游工作負載來判斷效益，並把篩選所需的工夫一併考慮。[問答，44:07](https://youtu.be/y2cwbmOy12U?t=2647)

### 課堂的五步驟選擇檢查表

[PDF 第 69 頁的檢查表](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=69)總結了整堂課建立的決策：

| 步驟 | 要問的問題 | 出現在哪裡 |
| --- | --- | --- |
| **驗證任務** | 看得見的指示、可執行的環境與成功條件是否一致？驗證器能否區分起始設定與正確解法？ | [第 2 部分](#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)的 SWE-bench Verified、APIGen、CodeMidas。 |
| **篩檢難度** | 目前的模型能不能產生有資訊量的結果變化？隨著模型進步，是否仍然如此？ | [第 2 部分](#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)的 DAPO、LEGO-RL、WebRL。 |
| **稽核成功** | 代理人是否沒有鑽設定的漏洞，就解決了預期的問題？它的中間動作值得模仿嗎？ | [第 3 部分](#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50)的 Verification Horizon 與 SWE-Prime。 |
| **保留失敗，並加上標籤** | 失敗的執行中還留有哪些有用的資訊？訓練又要如何區分錯誤與理想的行為？ | [第 3 部分](#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50)的 NAT 與 EEF。 |
| **擴大多樣來源的規模** | 新增的範例是否擴大了任務、環境與恢復行為的涵蓋範圍？ | [第 4 部分](#part-4-more-data-or-better-data-pdf-pages-51-67)的 LIMI、Orchard、AgentRefine、SWE-smith。 |

第四步並不是要你把每次失敗都原封不動拿來訓練。NAT 的結果標籤、EEF 的片段選擇與 AgentRefine 的錯誤遮罩，示範了運用錯誤資訊的不同方式。請選擇符合學習目標與現有證據的處理方式。

### 回到我們選擇的三種對象

[PDF 第 70 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=70)回到第 1 部分介紹的管線：

- **任務**：透過執行檢查效度，選擇學得會的練習，並隨模型改變更新任務池。
- **軌跡**：檢視結果是怎麼達成的，保留有用的行為，不要把所有成功或所有失敗都視為等價。
- **訓練組合**：在資料整理、規模與涵蓋範圍之間取得平衡，並使用能區分這些效應的比較。

下一講要問的是，怎麼判斷代理人是否真的進步了。選得更好的訓練資料是提出的介入手段；評估則提供其效果的證據。

**實務延伸：讓比較保持可解讀。** 測試選擇方式的改變時，請記錄候選池、選擇規則、樣本數、模型與訓練配方中改了什麼，再用一致的評估設定比較。如果同時改變所有這些項目，即使分數變高，也無法單獨看出選擇規則的貢獻。這是從課堂的比較延伸出的研究設計意涵，不是投影片另外回報的實驗。

**帶著走的重點：** 依賴任務的獎勵之前，先驗證任務；模仿行為之前，先檢視行為；評估資料集大小時，也要一併評估涵蓋範圍。資料整理與規模都可能有幫助；什麼選擇有用，取決於候選資料、訓練方法、模型與評估目標。

**學習檢核：** 篩選後的 5,000 筆資料集勝過隨機的 5,000 筆子集，卻輸給完整的 20,000 筆資料池。這能確立關於篩選的什麼結論，又留下什麼未解的問題？要測試增益是來自選擇，而不是不同的訓練設定，你會固定哪些條件？

## 實務連結

**實務延伸：** 這些貢獻者的小型實驗談的是驗證與接受條件，不是對資料品質或訓練增益的一般性估計。

| 課程概念 | 案例與證據 | 可以帶回自己系統的問題 |
| --- | --- | --- |
| 自動化檢查決定保留什麼，而 LLM 的判斷可能出錯。 | [失效關閉的記憶批評者](../field-notes/fail-closed-memory-critic.md)：故障的批評者回傳了通過，讓未經審查的結果以成功範例的身分進入記憶；一項附有公開結果與模擬故障的本機 7B 實驗，比較了寫入關卡的預設值。 | 評分器無法使用時，會放行什麼？你要如何衡量拒絕有用內容的代價？ |
| 對產生的練習執行陽性與陰性對照。 | [代理人撰寫的標準答案](../field-notes/agent-written-answer-keys.md)：以未更動的起始程式碼作為陰性對照，揭露了重構評分器的漏洞；稽核者屬於同一模型家族、證據未公開，限制了更廣泛的主張。 | 起始狀態是否會失敗，有效的解法是否會通過？還有哪些替代解法沒有測試過？ |

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture12.pdf
[lecture-video]: https://www.youtube.com/watch?v=y2cwbmOy12U
