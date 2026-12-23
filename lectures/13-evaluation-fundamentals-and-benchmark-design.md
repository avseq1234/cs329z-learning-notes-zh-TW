# 第 13 講：評估基礎與基準測試設計

**課程教材：** [第 13 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 35 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：工具呼叫時發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

以下五個部分依照 [PDF 第 2 頁的課堂大綱](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=2)安排：什麼是基準測試、基準測試為什麼重要、代理人基準測試、好的基準測試有哪些條件，以及分數怎樣才值得信任。五個部分的草稿都已收錄在下方。

相關閱讀：[第 2 講：寫給開發者的 LLM](02-llms-for-builders.md)；[第 12 講：資料選擇與品質](12-data-selection-and-quality.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)。

概念參考：[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)；[基準測試品質與生命週期](../concepts/benchmark-quality-and-lifecycle.md)；[可重現且誠實的評估](../concepts/reproducible-and-honest-evaluation.md)；[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md)。

<details>
<summary>本頁如何標註來源</summary>

錄影標題寫的是「Lecture 12」。本筆記依照課程投影片的編號。

以下投影片連結使用 PDF 頁碼。

</details>

<a id="part-1-what-is-a-benchmark-pdf-pages-3-24"></a>

## 第 1 部分：什麼是基準測試？（PDF 第 3-24 頁）

### 怎麼知道我們的改動有幫助？

本講一開始，先把評估與目前為止學過的系統和訓練方法連結起來（[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=4)）。我們可以改變框架、記憶系統、多代理人設計、提示詞或訓練資料集。每一項改動都會引出同一個問題：它是否改善了我們在意的行為或能力？

**基準測試（benchmark）** 提供任務或提示詞，以及評分與回報表現的方法。有了它，改進的主張就能在一組明確的案例上檢驗。不同的基準測試問的是不同的問題，所以分數要連同產生它的任務與評分程序一起看。

### 訓練損失無法回答每個能力問題

[PDF 第 5-6 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=5)回到語言建模與它的訓練目標。預測損失較低，代表在該目標下，模型給目標 token 的機率較高。但這並不直接回答模型能否完成某項真實世界的任務。

初學者可以區分兩個問題：

- **訓練目標：** 在 token 層級的目標下，模型對訓練或評估所用的例子預測得有多好？
- **任務評估：** 模型是否給出正確答案、產生有用的回應、遵守限制，或完成要求的動作？

這些量測可能相關，但不能互換。除了單純壓低訓練損失，基準測試還會規定要評估哪些可觀察的任務行為。[第 12 講](12-data-selection-and-quality.md)檢視該用哪些資料訓練；本講要問的則是，如何衡量訓練出來的系統能做什麼。

### 從提示詞、回應與評分規則開始

最初的例子使用簡化的寫法 `response = LM(prompt)`（[PDF 第 7-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=7)）：

| 投影片範例 | 模型收到什麼 | 回傳什麼 | 如何計分 |
| --- | --- | --- | --- |
| **SQuAD 式抽取問答** | 一段關於金門大橋的文字，以及一個關於啟用年份的問題。 | 答案片段 `1937`。 | 與參考答案比較的完全匹配與 token 層級 F1。 |
| **MultiNLI 式自然語言推論** | 關於某博物館參觀人數或開放時間的前提與假設。 | 蘊含、中立或矛盾。 | 分類準確率。 |
| **T5 文字到文字的框架** | 以文字表達的任務，例如翻譯、分類、相似度或摘要請求。 | 代表任務輸出的文字。 | 適合該任務的指標。 |

前兩者是投影片上的教學範例，並不是說這些段落就是資料集的正式紀錄。在抽取式問答中，**完全匹配（exact match）** 問的是答案經評估者正規化後，是否與某個參考答案相符；**token 層級 F1** 則衡量預測答案與參考答案的 token 重疊程度。在推論任務中，**蘊含（entailment）** 指前提支持假設，**矛盾（contradiction）** 指前提與假設衝突，**中立（neutral）** 則指前提無法判定假設。

T5 說明了同一種「文字輸入、文字輸出」介面可以涵蓋多種任務。但共用介面，並不會讓翻譯品質、分類準確率與答案重疊程度變成同一種量測。

### 測試集合擴大了我們能問的問題

[PDF 第 10 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=10)介紹較大型的評估集合與框架，包括 BIG-bench、MMLU、GLUE、SuperGLUE、HELM 與 SQuAD。它們的任務與計分選擇各不相同。課堂用它們說明，評估如何從單一任務或單一類型的例子向外擴展。

[PDF 第 11 頁的下一張投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=11)區分考試、聊天、安全與代理人基準測試。第 1 部分接下來簡要介紹前三類；第 3 部分則建立代理人專用的框架。

### 考試型基準測試：有正確性標準的答案

[PDF 第 13-17 頁的考試型基準測試投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=13)，依序介紹越來越難的題庫：

| 基準測試 | 課堂強調的重點 |
| --- | --- |
| **MMLU** | 涵蓋 57 個領域的選擇題式知識問題。 |
| **MMLU-Pro** | 把選項從四個增加到十個，並移除有雜訊的題目。 |
| **GPQA** | 由博士級專家撰寫的研究所程度問題，設計上即使能使用一般搜尋也很難回答。 |
| **Humanity's Last Exam** | 更困難的題庫，包含選擇題與簡答題。 |

它們共同的做法，是依正確性標準評估答案。這些基準測試探測題目所需的知識與推理能力。光是在這些測試上成功，並不表示代理人能選擇工具、從執行失敗中恢復，或在環境中完成多步驟任務。

### 聊天型基準測試：比較對回應的偏好

開放式請求往往有好幾個合理答案。因此 [PDF 第 18-20 頁的聊天評估投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=18)引入比較的方法，而不是只用單一參考答案：

- **AlpacaEval：** 透過比較來評估遵循指示的回應；展示的排行榜包括勝率與控制長度後的勝率，並使用自動評估者。
- **ChatbotArena：** 在真實使用情境的即時提示詞上蒐集比較，由使用者比較回應。投影片顯示的選項，包括偏好其中一個回應，或表示兩者都好、兩者都差。

課堂把**勝率**與 **Elo** 列為常見的聊天評估指標。勝率摘要的是在評估規則下，一個回應比對照回應更受偏好的頻率。Elo 式評等則根據成對結果摘要相對強弱。兩者都不是普遍正確答案所占的百分比：對手、提示詞分布、評審與比較規則，都會影響數字的意義。評審設計的細節，留給後面的評估基礎設施一講。

### 安全型基準測試：測試明確指定的不良行為

[PDF 第 21-23 頁的安全投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=21)介紹兩個例子：

| 基準測試 | 投影片強調的問題 |
| --- | --- |
| **HarmBench** | 紅隊攻擊有多常能引出有害回應？ |
| **AIR-Bench** | 模型是否拒絕基準測試各風險類別中的請求？投影片描述有 5,694 個提示詞，涵蓋 314 個類別。 |

**紅隊演練（red teaming）** 會刻意試探不良行為。在這種設定下，評估者必須規定哪些回應算是有害，或哪些請求應該拒絕。以拒絕為導向的分數，評估的是納入的風險案例；它無法證明安全行為的所有面向，也無法證明模型對正當請求仍然有用。

### 這些基準測試家族有什麼共通點

[PDF 第 24 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=24)回到一個廣義的定義：基準測試使用提示詞與表現指標來衡量行為或能力，並有不同的任務類型、預期回應與評分方法。

讀上面這些例子時，不妨養成一個習慣，找出三件事：**呈現了哪些案例、預期什麼行為，以及結果如何計分**。準確率、偏好評等與有害回應率，即使各自都以排行榜上的一個數字呈現，回答的仍是不同問題。

**帶著走的重點：** 基準測試把能力主張轉換成明確的評估任務與量測。訓練損失更低、考試答案更好、聊天回應更受偏好，以及行為更安全，都是不同的主張。代理人基準測試還加入了與環境的互動；第 2 部分先說明基準測試為什麼會形塑這個領域，第 3 部分再探討這一點。

**學習檢核：** 某個模型的訓練損失下降，MMLU 準確率上升，使用者也偏好它的聊天回應。在斷定它能可靠完成需要使用工具的工作流程之前，還缺少哪些證據？為什麼聊天勝率 70% 不代表它有 70% 的答案符合事實？

## 第 2 部分：基準測試為什麼重要（PDF 第 25-28 頁）

### 排行榜之外的三種角色

基準測試不只用於語言建模，也用於電腦視覺、推薦系統、機器人與科學機器學習（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=26)）。課堂指出它們重要的三個原因（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=27)）：

| 角色 | 帶來什麼 | 代理人開發者該問的問題 |
| --- | --- | --- |
| **量測** | 對模型、提示詞與鷹架做實證比較。 | 在所量測的案例與行為上，這項改動是否提升了表現？ |
| **方向** | 一組共同問題，用來組織整個領域的工作。 | 這項基準測試鼓勵我們改進哪些能力？又遺漏了哪些？ |
| **溝通** | 回報與比較結果的共同語言。 | 在兩個系統各自的評估條件下，所宣稱的提升意義是否相同？ |

這些角色彼此相關。當其他人能理解並重現量測條件，量測才有助於溝通。基準測試一旦成為共同目標，也會把工程與研究的心力引導到它所包含的問題上。

具備溝通的角色，並不代表排行榜上任兩個數字都能自動互相比較。任務版本、計分規則與系統執行的條件仍然重要。第 3 與第 5 部分會透過評估協定與可信的回報方式，進一步說明這些要求。

**課堂問答。** 模型得分很差時該怎麼辦？先檢查個別結果。如果基準測試反映出真正的行為落差，執行紀錄可以幫你決定該改訓練資料，還是改模型周圍的系統，例如提示詞或工具存取。如果失敗來自不切實際的任務設計，就要回頭檢討評估本身。[問答，26:01](https://youtu.be/_iVIugwpiUI?t=1561)

<a id="goodharts-law-optimizing-the-measure-can-weaken-the-measurement"></a>

### 古德哈特定律：針對量測做最佳化，可能削弱量測本身

[PDF 第 28 頁的警告](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28)是古德哈特定律（Goodhart's Law）：當一項量測成為最佳化目標，它就可能不再是反映背後目標的有用訊號。

投影片以作文評分為例。如果以長度為標準，就會鼓勵作者寫得更長，但多出來的字不一定讓文章更好。在人們針對長度最佳化之前，長度也許與品質相關；但直接獎勵長度，會改變產生這項量測的行為。

對代理人評估來說，對應的區別是**提高回報的分數**與**提高想要的能力**。兩者可能一致，但指標也可能遺漏需求，或獎勵走捷徑。這與[獎勵作弊與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)，以及[第 12 講對成功軌跡的稽核](12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut)相關。

這項警告並不代表基準測試沒有用，也不代表任何分數提升都可疑。它要我們檢查提升是否反映了想要的行為，尤其是在長期針對該量測最佳化之後。基準測試既衡量行為，也會因計分規則而產生誘因。

**課堂問答。** 過度針對程式碼基準測試最佳化，會是什麼樣子？講者舉例，生成的程式碼把許多操作包在涵蓋範圍很廣的例外處理中。因為例外被壓下來，執行看起來可能很乾淨，但底層錯誤仍然發生。他也指出，後訓練若大量偏重程式碼，成績提升的同時，遵循指示或瀏覽網頁的能力可能變弱。[問答，31:34](https://youtu.be/_iVIugwpiUI?t=1894)

### 實務延伸：謹慎選擇要計算什麼

假設有個寫程式的代理人，依通過的測試數量獲得獎勵。它可以加入大量瑣碎的測試來提高數字，卻讓回報的錯誤原封不動。檢查要求的行為，與計算綠燈測試的數量，問的是不同的問題。這是用來說明投影片論點的應用例子，不是課堂報告的實驗。

同一個基準測試，可能對狹義的主張仍然有用，卻無法支持更廣泛的主張。某一類任務的分數，應該當成該情境下的證據來回報，其餘需求則另外評估。

**帶著走的重點：** 基準測試支持實驗、為領域提供共同問題，並讓結果得以溝通。它的影響力也會帶來最佳化分數的壓力。要檢查指標獎勵的是什麼，以及有什麼證據把分數提升與你想改進的能力連結起來。

**學習檢核：** 某個基準測試獎勵以較少的工具呼叫完成任務。代理人的呼叫次數下降了，但現在會跳過必要的驗證步驟。哪項量測改善了？在把這項改動稱為改進之前，還缺少什麼證據？這個基準測試可能如何影響未來的系統設計？

<a id="part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50"></a>

## 第 3 部分：代理人基準測試：任務定義與評估協定（PDF 第 29-50 頁）

### 從為回應評分，到為互動式嘗試評分

代理人基準測試要求系統在環境中透過動作與觀察完成任務（[PDF 第 30-31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。評估時可以檢查產生的軌跡、提交的成果或最終環境狀態，而不只是最後的訊息。

請由上往下閱讀 [PDF 第 31 頁的比較圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=31)：

- 任務提供目標與預期的交付成果。
- 代理人結合模型與鷹架，後者包含工具、提示詞與記憶。
- 動作會改變或檢查環境；觀察則為後續動作提供依據。
- 驗證器檢查產生的狀態或成果，必要時也檢查軌跡。

它與文字回應評估的差別，在於嘗試的範圍。代理人仍然可以用文字作為交付成果，例如 BrowseComp。要驗證資料庫更新，就要檢查更新後的資料庫狀態，而不是依賴代理人的最後訊息。關於呼叫、執行紀錄與結果的檢查，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

[![回應評估為答案評分；互動式評估檢查代理人的交付成果或最終狀態，並在必要時檢查其軌跡。](../resources/lecture-13/response-vs-interactive-evaluation.svg)](../resources/lecture-13/response-vs-interactive-evaluation.svg)

*實務延伸：本 wiki 自製的圖解，說明[第 13 講 PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=31)討論的評估範圍。這是為了解說而整理的內容，不是重製投影片圖像。*

<a id="task-formulation-request-environment-and-verification"></a>

### 任務設計：請求、環境與驗證

[PDF 第 32-36 頁的框架](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)把**任務設計（task formulation）** 與**評估協定（evaluation protocol）** 分開。任務設計規定三個組成部分：

| 組成部分 | 回答的問題 | 依投影片框架的程式碼例子 |
| --- | --- | --- |
| **問題敘述** | 代理人應該完成什麼？應該交付什麼？ | 調查某個影片指令為什麼產生錯誤的解析度，並修復相關程式碼。 |
| **環境** | 代理人可以在哪裡行動？有哪些初始資產可用？ | 可透過終端機或其他介面存取的 repo 與工具。 |
| **驗證** | 提交的成果如何計分？ | 執行測試、套用評分標準，或依指定的評分規則比較產生的成果。 |

這延伸了[第 11 講](11-what-data-do-agents-need.md#anatomy-of-a-task-and-environment)對任務、環境與驗證器的剖析。[第 12 講](12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test)說明了這些部分為什麼必須彼此一致：測試中若有隱藏需求，即使環境執行正確，量測結果也可能不公平。

[![任務設計規定請求、環境與驗證規則。評估協定則規定代理人嘗試時的額度、設定、存取權與彙總方式。](../resources/lecture-13/task-formulation-and-protocol.svg)](../resources/lecture-13/task-formulation-and-protocol.svg)

*實務延伸：本 wiki 自製的任務設計與協定圖解，根據[第 13 講 PDF 第 32-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=33)的概念繪製，包括第 33 頁的剖析。版面與例子是我們自己設計的，不是重製投影片圖像。*

### 問題敘述的明確程度各不相同

[PDF 第 34 頁的光譜](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=34)對比四種請求形式：

- **WebShop：** 明確的商品屬性與價格限制。
- **SWE-bench：** 寫給人類開發者的真實錯誤回報，需要調查 repo。
- **Tau-bench：** 使用者的目標有一部分藏在模擬使用者之中，要透過對話才會透露。
- **CodeClash：** 目標是提升程式碼庫的競賽表現，但不規定步驟。

開放式目標把更多決策留給代理人，但仍需要明確的方法來評估結果。反過來說，需要釐清問題也可以是任務的一部分，不代表一開始的互動失敗了。

### 環境提供的不只是介面

[PDF 第 35 頁的環境光譜](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=35)涵蓋文字遊戲、模擬商店、自行架設的網站、容器化的程式碼或終端機任務，一直到完整作業系統的虛擬機器。

初始資產與介面同樣重要：TextWorld 有房間描述與物品清單，WebShop 有商品目錄，WebArena 有網站首頁，程式碼與終端機任務有 repo 或 shell 工具，OSWorld 則有裝了應用程式的桌面。如果把這些全都稱為「工具使用」，就看不出代理人實際擁有哪些資訊與動作的差異。

這個光譜描述的是所提供的設定。自行架設的副本或虛擬機器，支援與擬真軟體互動，但不代表基準測試涵蓋了真實正式環境部署的所有條件。

<a id="verification-has-two-independent-axes"></a>

### 驗證有兩個獨立的軸向

[PDF 第 36 頁的矩陣](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=36)把分數的形式與比較對象分開：

| | 固定參考或規則 | 相對比較 |
| --- | --- | --- |
| **二元結果** | BrowseComp 的答案比對；SWE-bench 與 Terminal-Bench 的測試；WebArena、OSWorld 與 tau-bench 的狀態檢查。 | CodeClash 與對手的勝負，彙總成 Elo 評等。 |
| **分級分數** | WebShop 依屬性相符程度給部分分數；TextWorld 的遊戲得分；VendingBench 的最終淨值。 | AIRS-bench 以人類最佳成績為基準線正規化的表現。 |

這裡的**固定**，指的是參考或評分規則，並不是說評估不需要執行。測試可以一邊執行程式碼，一邊檢查固定標準。**相對**則表示比較取決於對手或基準線。二元的對戰結果也可以彙總成非二元的評等。

因此，不同的基準測試都能回報有用的結果，不必把每個任務都化約成同一種通過／失敗的定義。結果分數也不會自動驗證，達成結果的路徑是否遵守了每一項限制。

<a id="evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task"></a>

### 評估協定：允許系統如何嘗試任務

光有任務設計，還不足以確定比較所需的全部條件。[PDF 第 37 頁的協定投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)提出以下問題：

| 協定選擇 | 必須規定什麼 |
| --- | --- |
| **嘗試次數** | 每個任務執行幾次或有幾次 rollout。 |
| **終止條件** | 執行是在代理人要求時結束，還是因回合、時間或運算上限而結束。 |
| **模型設定** | 推理強度與溫度等設定。 |
| **鷹架與存取權** | 固定 harness 或自備 harness、允許的工具、網際網路存取與其他資源。 |
| **彙總與回報** | 各次嘗試如何變成回報的結果，以及是否納入成本、回合數與 token 數。 |

**停止條件**決定嘗試何時結束；**驗證器**決定成果如何計分。碰到時間上限，本身並不代表成功完成。同樣地，從多次嘗試中取最佳結果，與每個任務只評估一次嘗試，是不同的程序。

即使底層模型不變，這些設定也可能改變受評系統的能力。請見[代理人 harness 設計](../concepts/agent-harness-design.md)與[推論期擴展](../concepts/inference-time-scaling.md)。第 5 部分會再談到偏離協定的做法與資源額度應該如何回報。

若需要可重複使用的參考，了解如何區分任務設計、嘗試條件與停止規則，請見[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)。

**課堂問答。** 基準測試應該固定 harness 嗎？共用 harness 可以控制一項變異來源，但它在工具與互動上的選擇，可能比較適合某些模型。允許各團隊自備 harness，衡量的則是使用者實際拿到的完整系統。同一個模型在不同 harness 下可能得到不同分數，所以讀者需要知道每個結果是由哪種設定產生的。[問答，46:16](https://youtu.be/_iVIugwpiUI?t=2776)

<a id="benchmark-case-studies"></a>

### 基準測試案例研究

課堂接著把這個框架套用到十二個例子（[PDF 第 38-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=38)）。下表依投影片順序排列；計分說明結合了案例研究的文字與上述驗證矩陣。

| 基準測試 | 任務與環境 | 評估什麼 |
| --- | --- | --- |
| **TextWorld**（[第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=39)） | 在程序生成的文字冒險遊戲中，藉由閱讀描述並下達指令來完成任務。 | 以遊戲計分表示的進度。 |
| **ALFWorld**（[第 40 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=40)） | 透過與 3D 模擬器對應的文字遊戲互動，執行家務任務，例如把乾淨的馬克杯放進咖啡機。 | 是否完成要求的家務任務。 |
| **WebShop**（[第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=41)） | 在模擬商店中，搜尋並購買符合使用者需求的商品。 | 購買的商品與要求的屬性有多相符。 |
| **SWE-bench**（[第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=42)） | 解決 Python repo 中真實的 GitHub issue。 | 修復在評估測試上的結果。 |
| **WebArena**（[第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=43)） | 在自行架設的購物、論壇、GitLab 與地圖網站上完成網頁任務。 | 檢查最後產生的狀態，而不是只看代理人最後的說法。 |
| **Tau-bench**（[第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=44)） | 透過工具協助由 LLM 模擬的顧客，同時遵守領域政策。 | 最終資料庫狀態與任務目標狀態的比較。 |
| **Terminal-Bench**（[第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=45)） | 在終端機中執行擬真的工作流程，並使用任務專屬的 Docker 環境。 | 任務專屬測試。投影片描述的是 89 個任務的集合；任務數量依基準測試版本而定。 |
| **OSWorld**（[第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=46)） | 在完整作業系統中，以螢幕截圖作為觀察，跨應用程式完成桌面任務。 | 檢查最後的系統狀態。 |
| **CodeClash**（[第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=47)） | 在多輪錦標賽中改進程式碼庫，再到程式碼競技場中對戰。 | 對戰結果，彙總成相對評等。 |
| **BrowseComp**（[第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=48)） | 透過持續瀏覽網頁，找出冷僻的事實。 | 答案是否正確：很難找到，但找到之後相對容易驗證。 |
| **VendingBench**（[第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=49)） | 經營模擬的自動販賣機事業多日，管理庫存、定價與供應商。 | 最終淨值。 |
| **AIRS-bench**（[第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=50)） | 在沒有基準線程式碼的情況下，為取自機器學習論文的 20 個研究任務做實驗。 | 相對於人類最佳成績基準線的表現。 |

這些例子涵蓋不同形式的難度：在結構化的世界中移動、理解既有程式碼庫、引導使用者說出目標、操作 GUI、搜尋證據，或管理隨時間累積的後果。它們的分數在各自的任務與協定中才有意義；這張表並不是通用代理人能力的單一排名。

### 來源圖：基準測試環境如何運作

以下圖片取自原論文，課堂上也有展示。每張裁切圖都連結到完整尺寸的圖片。它們說明任務設計與互動；上方的評分摘要則說明每個基準測試衡量哪些結果。

#### WebShop：搜尋、檢視、選擇與購買

[![WebShop 圖 1：一則指示依序帶到搜尋結果、商品詳情、選項選擇與購買，並有 HTML 與文字介面。](../resources/lecture-13/webshop-overview.png)](../resources/lecture-13/webshop-overview.png)

*Shunyu Yao et al.，[WebShop，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2207.01206v4#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 41 頁。*

<a id="swe-bench-verify-a-patch-with-repository-tests"></a>

#### SWE-bench：以 repo 測試驗證修補程式

[![SWE-bench 圖 1：將 GitHub issue 與 repo 快照交給模型，由模型產生修補程式，再以單元測試評估。](../resources/lecture-13/swe-bench-overview.png)](../resources/lecture-13/swe-bench-overview.png)

*Carlos E. Jimenez et al.，[SWE-bench，圖 1，PDF 第 1 頁](https://arxiv.org/pdf/2310.06770v3#page=1)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 42 頁。*

<a id="tau-bench-follow-policy-while-helping-a-customer"></a>

#### Tau-bench：協助顧客時遵守政策

[![Tau-bench 圖 1：代理人收到工具與領域政策，與模擬使用者互動，並透過讀取與更新資料庫紀錄來處理航空公司的請求。](../resources/lecture-13/tau-bench-overview.png)](../resources/lecture-13/tau-bench-overview.png)

*Shunyu Yao et al.，[tau-bench，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2406.12045v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 44 頁。最終資料庫狀態的檢查已在上方筆記說明；這張圖主要說明互動。*

<a id="terminal-bench-execute-and-test-inside-a-container"></a>

#### Terminal-Bench：在容器內執行與測試

[![Terminal-Bench 圖 2：任務包含指示、Dockerfile、測試與 oracle 解答；代理人在容器中執行，測試則檢查結果。](../resources/lecture-13/terminal-bench-overview.png)](../resources/lecture-13/terminal-bench-overview.png)

*Mike A. Merrill et al.，[Terminal-Bench，圖 2，PDF 第 3 頁](https://arxiv.org/pdf/2601.11868v1#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 45 頁。oracle 解答屬於基準測試規格，不是代理人交出的答案。*

#### OSWorld：驗證跨桌面應用程式的成果

[![OSWorld 圖 1：以記帳與程式撰寫任務說明桌面互動，包括初始狀態設定、螢幕截圖與輸入動作，以及以執行方式評估最終狀態。](../resources/lecture-13/osworld-overview.png)](../resources/lecture-13/osworld-overview.png)

*Tianbao Xie et al.，[OSWorld，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2404.07972v2#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 46 頁。*

#### CodeClash：編輯、競賽，並運用產生的日誌

[![CodeClash 圖 1 的錦標賽面板：兩個代理人編輯程式碼庫、在遊戲競技場競賽、收到日誌，並重複十五輪。](../resources/lecture-13/codeclash-overview.png)](../resources/lecture-13/codeclash-overview.png)

*John Yang et al.，[CodeClash，圖 1 左側錦標賽面板，PDF 第 2 頁](https://arxiv.org/pdf/2511.00839v2#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文只裁切該面板，並以不透明白色背景轉為點陣圖；省略競技場清單、圖說與周圍文字。這個錦標賽面板出現在第 13 講 PDF 第 47 頁。*

#### Vending-Bench：長期經營一個事業

[![Vending-Bench 圖 1：代理人使用遠端工具與販賣機工具，與電子郵件及採購模擬互動，並隨時間累積經營成果。](../resources/lecture-13/vending-bench-overview.png)](../resources/lecture-13/vending-bench-overview.png)

*Axel Backlund and Lukas Petersson，[Vending-Bench，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2502.15840v1#page=2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。自原論文裁切，並以不透明白色背景轉為點陣圖；移除圖說與周圍文字。出現在第 13 講 PDF 第 49 頁。雖然概觀列出多個追蹤的數量，課堂特別以最終淨值作為結果分數。*

### 實務延伸：在相同條件下比較系統

假設兩個寫程式的系統用相同的測試，嘗試同一組 issue。其中一個每個 issue 只有一次嘗試與十分鐘；另一個則有五次嘗試、更多時間，以及挑選提交結果的機制。第二個系統分數較高，只能證明它在這個擴充設定下的表現，無法單獨證明是基礎模型較好，或是提示詞較好。

這是用來說明協定框架的應用例子。有用的比較要同時回報結果與達成結果的條件，包括選擇機制及其成本。

**帶著走的重點：** 描述代理人基準測試時，要說明任務設計，也要說明評估協定。先講清楚請求、起始環境與計分規則，再規定嘗試次數、停止條件、模型設定、harness、存取權與彙總方式。只給一個模型名稱與成功率百分比，評估中還有許多部分沒有定義。

**學習檢核：** 某代理人說自己改了訂單，但資料庫毫無變化。框架的哪個部分會讓這個失敗現形？如果兩個系統使用相同的任務與驗證器，但工具存取權與嘗試次數額度不同，在比較分數之前必須揭露什麼？

<a id="part-4-what-makes-a-benchmark-good-pdf-pages-51-62"></a>

## 第 4 部分：好的基準測試有哪些條件？（PDF 第 51-62 頁）

### 七項特質，彼此有取捨

[PDF 第 52-53 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=52)把基準測試視為溝通系統能做什麼、不能做什麼的方式。它提出七項特質，同時說明這份清單並不完整，而且各項特質可能互相衝突：

| 特質 | 對基準測試的要求 |
| --- | --- |
| **有挑戰性** | 揭露有意義的行為或能力落差，並留有進步空間。 |
| **自然** | 反映人們真的想完成的任務，而不是為了增加難度才編出來的難題。 |
| **有鑑別力** | 顯示受比較系統之間的差異。 |
| **容易執行** | 設定與執行夠實際，讓別人能夠重現。 |
| **容易驗證** | 提供的評分在操作上可行，對任務也有意義。 |
| **可解讀** | 可以透過軌跡與證據檢查行為與失敗。 |
| **耐久** | 抵抗汙染與計分捷徑，讓結果持續衡量想要的能力。 |

這些性質要相對於基準測試的目的與受評系統來看。基準測試也是需要維護的軟體：隨著模型與可用資源改變，環境、評分器與任務集合都可能需要修訂。

### 挑戰性、自然與鑑別力回答不同的問題

[PDF 第 54 頁的難度示意圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=54)呈現基準測試從低分逐漸走向飽和。在最佳分數逼近上限之前，它仍有足夠難度揭露落差，這段期間就是它有用的時期。這條曲線是概念示意，不是某個具名基準測試的實測軌跡。

**自然性**問的是，這些落差對預期用途是否重要。[PDF 第 55 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=55)把修復真實 GitHub issue、依政策更改航班，或接續未完成的程式工作，拿來與刻意設計的謎題對比。人為設計的任務仍然可以獨立測出有用的能力；重點是說明它衡量什麼，而不是假設只要夠難就能代表真實工作。

**口頭說明。** 講者把自然性的問題套用在自己的 CodeClash 研究上。寫出更強的 BattleSnake 機器人，可以看出代理人如何透過競賽改進程式碼。若要以這個結果作為日常程式工作的證據，基準測試設計者仍須說明哪些能力可以轉移。[錄影，1:14:16](https://youtu.be/_iVIugwpiUI?t=4456)

**鑑別力**問的是，基準測試能否區分我們關心的系統。[PDF 第 56 頁的示意圖](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=56)把擠在一起的分數，與較分散的排名互相對照。如果所有系統都在某個任務集合上失敗，它可能很有挑戰性，卻無法幫助我們選擇。如果所有系統都成功，則會有對應的天花板問題。第 5 部分會補充解讀表面分數差異所需的不確定性與回報方式。

### 容易執行，是結果能派上用場的條件之一

[PDF 第 57 頁的設定指引](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=57)建議，盡量用最少的指令就能執行基準測試，最好只要一個指令。它具體要求：

- 有設定腳本處理必要步驟。
- 明確列出系統需求。
- 設定可以透過命令列介面調整，不需要修改原始碼。

這談的是重現評估所需的工夫，不是要讓任務對代理人來說變容易。清楚的設定步驟，也有助於區分系統任務失敗與基準測試安裝問題。

**口頭說明。** 講者回憶，早期的 SWE-bench 驗證起來很慢。一次執行可能涉及數百個案例，每個都有自己的測試套件，而且對平行執行的支援有限。即使入口指令很簡單，驗證所需的執行時間仍會影響其他人多常能使用這個基準測試。[錄影，1:16:37](https://youtu.be/_iVIugwpiUI?t=4597)

### 容易驗證，前提是量測有用

[PDF 第 58 頁的電視節目例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=58)問道，如何評估一個困難又自然的請求：寫出一部好節目。它比較三種各有缺點的選擇：

| 評分方式 | 衡量什麼 | 投影片強調的限制 |
| --- | --- | --- |
| **LLM 評審（LM-as-a-judge）** | 模型依評分標準對劇本的評估。 | 可能偏好篇幅或自己的風格、可能被鑽漏洞，並會隨提示詞或評審而異。 |
| **上線後評估** | 播出後的評分、收視或留存。 | 行銷會干擾結果，每次播出只能提供有限觀察，而且回饋要等好幾個月。 |
| **啟發式方法或代理指標** | 獎項或影評人評分。 | 評審群體小且主觀，得獎者稀少，結果也會延遲。 |

**評分標準（rubric）** 說明評分所用的準則。**干擾因素（confound）** 是另一個可能影響觀察結果的因素，使人難以把分數歸因於想衡量的能力。在這個例子中，強力的行銷活動可能影響收視，與劇本品質無關。

這裡的啟示不是某種評分器在所有情況下都最好。驗證必須可以執行，也必須提供關於目標結果的有用證據。把薄弱的代理指標自動化，解決的是執行問題，不一定解決量測問題。請見[獎勵作弊與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)。

### 可解讀：診斷發生了什麼

[PDF 第 59 頁的軌跡例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=59)呈現的不只是最後失敗：代理人閱讀 issue、找到檔案、改錯函式、看到測試失敗，卻仍然提交。這些中間動作有助於區分是定位錯誤，還是沒有回應驗證回饋。

可解讀的基準測試讓這種分析成為可能。最終分數指出所量測的結果；軌跡則提供調查原因的證據。光有記錄下來的解釋，並不能證明這個解釋正確。執行紀錄與結果為什麼互補，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

<a id="durable-preserve-what-the-score-means"></a>

### 耐久：維持分數的意義

[PDF 第 60 頁的耐久性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)強調汙染與鑽漏洞的問題。它提出三種應對方式：

- **非公開測試集：** 保留部分評估內容不公開，如投影片中的 HLE 例子。
- **更新任務：** 在訓練截止日之後加入新任務，例如 SWE-bench-Live 與 LiveCodeBench。
- **穩健的評分器：** 堵住捷徑並加強檢查，例如 SWE-bench Verified。

這些方式處理不同的風險；沒有一種能自動證明基準測試沒有汙染，或不可能被鑽漏洞。不公開任務，也可能與獨立檢查及重現互相衝突。目標是讓量測分數與所宣稱的能力之間，維持有意義的關係。請見[評估汙染與評估察覺](../concepts/evaluation-contamination-and-awareness.md)。

**口頭說明。** DeepSWE 提供另一種做法。講者描述，他們委託專家撰寫新的 issue，而不是蒐集既有的公開 issue 與修復。這降低了在發布之前，完全相同的任務就已被看過的機會。任務公開之後，未來的訓練與調整仍可能把它們帶進模型的資料中。[錄影，1:19:27](https://youtu.be/_iVIugwpiUI?t=4767)

<a id="benchmark-lifecycle-propose-adapt-saturate-replace"></a>

### 基準測試的生命週期：提出、調整、飽和、取代

[PDF 第 61 頁的生命週期](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=61)描述評估如何隨能力提升而改變。它舉出的演變順序如下：

| 領域 | 課堂呈現的順序 |
| --- | --- |
| 考試 | MMLU 到 MMLU-Pro，再到 GPQA 與 HLE。 |
| 數學 | GSM8K 到 MATH，再到 AIME 與 FrontierMath。 |
| 聊天 | MT-Bench 到控制長度的 AlpacaEval，再到 Arena-Hard。 |
| 程式碼 | SWE-bench Verified 到 Multilingual，再到 Pro 與 DeepSWE。 |
| 電腦／網頁操作 | WebShop 到 WebArena，再到 OSWorld 與 BrowseComp。 |
| 終端機 | Terminal-Bench 1.0 到 2.1，再到 4.0。 |
| 工具使用／客服 | ToolEmu 到 tau-bench，再到 tau-squared-bench。 |

請把這些看成課堂所舉的評估目標演進例子，並不是說每一個都是前一個的直接升級版，或讓前一個變得無用。有些改變了領域、介面或計分問題。已經飽和的基準測試，即使無法再區分最先進的系統，對較弱的模型或特定的迴歸檢查仍可能有意義。

[PDF 第 62 頁的檢查清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=62)把七項特質變成審查問題：還有進步空間嗎？工作重要嗎？能區分不同系統嗎？別人能執行並驗證嗎？能診斷失敗嗎？分數能抵抗捷徑嗎？

可重複使用的檢查清單，以及基準測試鑑別力與訓練任務難度的區別，請見[基準測試品質與生命週期](../concepts/benchmark-quality-and-lifecycle.md)。

**帶著走的重點：** 好的基準測試需要有用的任務、有意義的評分，以及讓別人能實際執行與檢查的途徑。光是困難還不夠。隨著系統進步，要重新檢視這些特質，同時清楚說明基準測試的預期用途。

**學習檢核：** 每個模型在某個極困難的基準測試上，分數都接近零。關於難度，這告訴你什麼？關於鑑別力或真實性，又留下什麼疑問？如果以自動評審取代緩慢的人工評估，讓基準測試更容易執行，還必須檢查驗證品質的哪些方面？

<a id="part-5-what-makes-a-score-trustworthy-pdf-pages-63-71"></a>

## 第 5 部分：分數怎樣才值得信任？（PDF 第 63-71 頁）

### 基準測試的品質與分數的可信度是兩回事

[PDF 第 64 頁的區分](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=64)把焦點從設計有用的任務，轉到負責任地執行與回報評估。即使基準測試設計良好，如果各系統拿到的資源不同、設定沒有交代，或只回報有利的執行結果，仍可能產生誤導的比較。

課堂用四項特質來說明值得信任的回報方式：**公平、可重現、透明與誠實**。它們建立在第 3 部分的評估協定之上，並不取代第 4 部分的基準測試設計要求。

[![四項回報檢查：公平的比較條件、固定版本的可重現設定、透明呈現不確定性與資源用量，以及誠實地將測試與調整、挑選分開。](../resources/lecture-13/trustworthy-score.svg)](../resources/lecture-13/trustworthy-score.svg)

*實務延伸：本 wiki 自製的圖解，說明[第 13 講 PDF 第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=64)的四項回報特質，並納入第 65-69 頁的細節。這是為了解說而整理的內容，不是重製投影片圖像。*

<a id="fair-compare-under-the-specified-protocol"></a>

### 公平：在規定的協定下比較

[PDF 第 65 頁的公平性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=65)要求評估者配合基準測試的鷹架與工具、回合／時間／成本額度、模型設定、每個任務的嘗試次數，以及網際網路／資源存取權。如果系統有所偏離，就要說明如何偏離以及原因。

這裡的**公平**，談的是評估條件是否可比較，並不涉及不同人口族群之間的公平，也不涵蓋公平 AI 的其他意義。允許自備 harness 的基準測試，可以刻意比較完整系統；固定 harness 的基準測試，問的則是另一個問題。重點是尊重所宣告的比較方式，並讓差異清楚可見。

例如，可以額外瀏覽網頁、有較高的推理額度或更多嘗試次數，都可能是正當的設計選擇。但如果沒有說明，就不該把在這些條件下得到的分數，當成與缺少這些條件的系統做過受控比較。

<a id="reproducible-record-the-exact-setup"></a>

### 可重現：記錄確切設定

[PDF 第 66 頁的可重現性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=66)示範如何固定模型快照、推理強度、溫度、harness 版本、資料集修訂版、容器映像檔摘要（digest）與亂數種子。[PDF 第 69 頁的檢查清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)則明確要求固定並記錄版本。

**固定版本（pinning）** 是指明確指定某個版本，而不是使用「latest」這類會變動的名稱。容器映像檔摘要標示特定的映像檔內容；資料集修訂版標示使用了哪一組任務。這些細節有助於區分是系統改變了，還是測試設定改變了。

**實務延伸：** 記錄亂數種子與設定可以改善可追溯性，但不保證每次重跑時，模型輸出逐位元組相同，或環境行為完全一致。除了設定，也要回報重複執行的程序與觀察到的變異。可重現性要求的是足夠的細節，讓人能重建實驗並評估結果，而不是保證隨機系統永遠不會變動。

<a id="transparent-show-uncertainty-and-resource-use"></a>

### 透明：呈現不確定性與資源用量

[PDF 第 67 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)把只看標題數字的排名，與更完整的報告互相對照：

| 投影片所示系統 | pass@1 | 回報區間 | 每個任務的成本 | 輸出 token | 步驟 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `claude-fable-5 [max]` | 70% | +/-4% | $21.63 | 119k | 88 |
| `gpt-5.5 [xhigh]` | 67% | +/-6% | $7.23 | 46k | 82 |

投影片註明，這是 2026 年 7 月 DeepSWE 排行榜的例子，每個任務執行四次，使用 mini-SWE-agent harness。這些是課堂展示的數字，不是目前排行榜的報告。只看第一欄分數，70% 似乎比 67% 好。但加上區間與大約三倍的成本差距，選擇就沒那麼簡單了。

**信賴區間（confidence interval）** 表達的是，在建構它的方法之下，統計上有多少不確定性。投影片把這些區間標為 CI，但沒有在這裡說明信賴水準或計算方式。**實務延伸：** 單憑區間重疊，並不是檢定系統差異的正式方法。要主張顯著差異，需要知道背後的評估設計，並做適當的比較；投影片的重點是，不應在缺少不確定性與成本資訊的情況下解讀這三個百分點的差距。

透明還包括執行次數、設定與排除的任務（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)）。排除任務可能改變分母，也會改變結果中還包含哪些任務類型。請把排除項目回報出來，讓讀者理解分數涵蓋什麼。

如何搭配區間、重複執行程序與資源用量來解讀分數，請見[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md)。

<a id="honest-keep-testing-distinct-from-optimization"></a>

### 誠實：把測試與最佳化分開

[PDF 第 68 頁的誠實性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)提出三條規則：

1. **不要在測試集上調整。** 反覆依測試回饋修改系統，會讓這些回饋變成最佳化訊號。投影片以 2015 年 ImageNet 競賽中過度提交測試的事件作為警惕。
2. **不要只挑好看的執行結果。** 嘗試多次後選出最幸運的結果，卻回報成單次嘗試的表現，就是歪曲了實際程序。
3. **發布你所評估的系統。** 如果排行榜專用的變體與實際發布的實作不同，除非明確說明這個區別，否則兩者不能支持相同的表現主張。

前兩者是不同的問題：調整，是讓系統適應測試回饋；挑選，則是選出有利的結果，卻沒有如實回報取樣或彙總程序。兩者都會削弱保留測試集結果的解讀價值。請見[評估汙染與評估察覺](../concepts/evaluation-contamination-and-awareness.md)。

**實務延伸：重複執行本身不等於挑選結果。** 重複執行任務可以估計單次嘗試的成功率及其不確定性，就像投影片中每個任務執行四次的例子。問題在於只保留最佳結果，卻標示為 pass@1。請說明結果是彙總多次獨立嘗試，還是只要多次嘗試中有任何一次成功就算成功。這兩種是不同的量測。

<a id="a-reporting-checklist"></a>

### 回報檢查清單

[PDF 第 69 頁的檢查清單](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)可以讀成四組問題：

| 特質 | 報告應該說清楚什麼 |
| --- | --- |
| **公平** | 遵循哪一套協定？harness、額度、設定或存取權上有哪些差異？ |
| **可重現** | 評估的是哪個版本的模型、harness、資料集與環境？ |
| **透明** | 執行了幾次？如何彙總？觀察到多少不確定性與成本？排除了哪些任務？ |
| **誠實** | 調整時是否沒有使用測試回饋？回報執行結果時是否沒有挑選？發布的系統是否與受評系統相同？ |

### 課堂總結：分數讓我們能主張什麼

可重複使用的實驗回報參考，請見[可重現且誠實的評估](../concepts/reproducible-and-honest-evaluation.md)。

[PDF 第 71 頁的最後總結](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=71)回到一個觀點：改進代理人需要量測。基準測試定義問題敘述、環境與計分指標；協定定義系統如何嘗試這個基準測試。這些部分共同決定回報的分數衡量什麼。

課堂也強調，沒有任何單一評估能涵蓋所有能力。程式碼結果、網頁任務結果與客服結果，提供的是不同的證據。要主張廣泛的能力，就需要多種基準測試，而不是把一個排行榜當成系統的完整描述。

**帶著走的重點：** 回報分數時，一併說明任務與協定。固定設定版本、揭露資源與排除項目、量化變異，並把受評系統與之後的任何改動區分開來。值得信任的分數，支持的是有範圍的主張，也就是關於實際測試條件的主張。

**學習檢核：** 你把每個任務執行十次，只保留最成功的結果，然後回報為 pass@1。哪裡會誤導人？你會如何改用重複執行來估計單次嘗試的表現？如果分數較高的系統，每個任務的成本多三倍，而且不確定性區間重疊，在選擇它之前，你會要求哪些額外證據？

## 實務連結

**實務延伸：** 這些親身經驗把基準測試設計問題連結到特定領域的評估；它們不是課堂上的基準測試結果。

| 課程概念 | 案例與證據 | 帶回自己系統的問題 |
| --- | --- | --- |
| 讓請求、環境與驗證規則彼此一致。 | [擷取分數與變動中的標準答案](../field-notes/extraction-scores-and-changing-ground-truth.md)：預期值取決於不同來源與業務規則；所提議的審查格式尚未測試。 | 你的參考答案，是否需要代理人任務中沒有提供的資訊或慣例？ |
| 說明每個分數涵蓋什麼。 | [測試非確定性代理人](../field-notes/testing-non-deterministic-agents.md)：已有呼叫與執行紀錄指標，卻缺少最終狀態檢查；部分得分的門檻也可能讓錯誤參數通過。 | 有哪些不正確的結果仍可能通過你的彙總分數？哪一項獨立檢查能抓到它？ |

繼續閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture13.pdf
[lecture-video]: https://www.youtube.com/watch?v=_iVIugwpiUI
