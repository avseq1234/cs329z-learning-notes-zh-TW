# 第 6 講：代理人設計模式與鷹架

**課程教材：** [第 6 講投影片][lecture-slides] | [課堂影片](https://youtu.be/JC_pLC5EX_w) | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：ReAct 與思維鏈的比較](01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)和[第 4 講：工具呼叫時發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

本筆記依照課堂的五段順序：工作流程與代理人、工作流程設計、推理與行動、上下文管理，以及 Pi 案例研究（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=7)）。

<details>
<summary>本頁如何標註資料來源</summary>

以下投影片連結使用 PDF 頁碼。

口頭說明和課堂問答以時間戳記連結引用，例如「課堂影片，19:37」。這些補充內容改寫自影片的自動字幕，而字幕可能含有辨識錯誤。每個連結都從相關說明附近開始；想了解前後脈絡，請從該處往下聽。實務延伸仍然另外標示。討論中的回憶和設計建議都註明出自講者，不當成經過驗證的實作細節或普遍適用的結果。

</details>

<a id="part-1-workflows-versus-agents-pdf-pages-1-12"></a>

## 第 1 部分：工作流程與代理人（PDF 第 1-12 頁）

### 為什麼從設計模式開始？

打造代理人系統，就是要選擇如何分割任務、由誰決定下一步，以及每個步驟會收到什麼資訊。這堂課把設計模式當成起點來介紹，要依特定系統調整，而不是原封不動照抄的完整配方（[PDF 第 3-5 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=3)）。學習目標是辨識工作流程與代理人的模式、比較管理上下文的方式，並分析代理人 harness（代理人執行框架）所做的選擇（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=6)）。

第一個問題是**控制流位於哪裡**？控制流（control flow）是指決定接下來執行哪個步驟，包括分支、迴圈和停止。[PDF 第 9 頁的光譜](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)一端是把模型當成大型系統中的一個元件，中間是由程式碼編排的工作流程，另一端則是由模型選擇動作的代理人。這些描述的是責任歸屬，並不是說每個真實系統都恰好落在其中一格。

<a id="compare-the-decision-owners"></a>

### 比較由誰做決定

這堂課在 [PDF 第 10-12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=10)總結了取捨：

| | 工作流程 | 代理人 |
| --- | --- | --- |
| 由誰選擇下一步？ | 程式邏輯依照定義好的分支和迴圈前進。 | 模型根據觀察選擇下一個動作。 |
| 課堂提到的主要優點 | 已知的路線比較容易預測、重現和除錯。 | 任務需要探索時，路線可以隨之調整。 |
| 適合的情況 | 結構清楚、可重複的任務。 | 下一步該做什麼，取決於途中發現了什麼的任務。 |

光是呼叫 LLM，並不會讓系統變成代理人。程式碼可以呼叫模型來擷取資訊或解讀證據，同時仍由程式碼決定順序。反過來說，代理人外圍也仍有程式碼負責提供工具並落實邊界。區別在於**允許模型做哪些決定**，而真實系統往往兼用兩種安排（[PDF 第 12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=12)）。

### 解讀投影片的兩個例子

[PDF 第 11 頁的並排圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=11)讓這項區別更具體。左邊是行事曆工作流程：先執行 `extract`，接著結束，或繼續執行 `pick_emoji` 和 `add_to_calendar`。這條路線由程式定義的圖掌控，即使個別步驟會呼叫模型也一樣。右邊則是模型可以選擇呼叫工具、接收結果，再決定要使用另一個工具還是結束。在那個迴圈中，下一步的決定有更大部分由模型掌控。

[PDF 第 12 頁的客服工單比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=12)呈現類似的對比：一邊是固定的「先分類、再檢索、最後草擬」順序，另一邊是使用工具、邊做邊調查工單的代理人。兩種模式沒有哪個放諸四海都比較好。重點在於任務的路線是否事先已知，以及系統必須處理哪些偏離情況。

**帶著走的重點：** 選擇模式之前，先列出系統要做的決定。把已知的路線和檢查寫進程式碼；找出真正需要解讀不確定證據的決定。下一部分會檢視組合這些由程式碼定義的步驟的常見方式。

**學習檢核：** 如果一律由程式碼選擇某個警示要做哪些檢查，再由模型解釋檢查結果，下一步是由誰控制？要讓模型控制部分路線，必須改變什麼？

<a id="part-2-workflow-design-patterns-pdf-pages-13-30"></a>

## 第 2 部分：工作流程設計模式（PDF 第 13-30 頁）

<a id="five-ways-to-organize-model-calls"></a>

### 組織模型呼叫的五種方式

這堂課採用一套[工作流程分類法（PDF 第 14-15 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=14)，包含五種反覆出現的模式。每一種都由建置者定義外圍的控制流。模型仍可在步驟內做*局部*決定，例如為輸入分類或草擬回覆。

| 模式 | 工作流程做什麼 | 什麼時候有幫助 |
| --- | --- | --- |
| **提示詞串接**（prompt chaining） | 把一個步驟的輸出傳給下一個步驟。 | 任務可以拆解成已知的順序；多出來的步驟可能提升品質，代價是延遲（[PDF 第 16 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=16)）。 |
| **路由**（routing） | 先為輸入分類，再送往專門的提示詞、模型或路徑。 | 案例可歸入能辨識的類別；較簡單的案例可以走較便宜的路徑（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=17)）。 |
| **平行化**（parallelization） | 同時執行獨立的工作，再合併結果。 | 不同面向可以分開處理（**分段**，sectioning），或者可以合併對同一任務的多次嘗試（**投票**，voting）（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=18)）。 |
| **編排者與工作者**（orchestrator-workers） | 讓負責編排的模型定義子任務，並派給工作者模型。 | 子任務的數量或性質很難事先固定（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=19)）。 |
| **評估者與最佳化者**（evaluator-optimizer） | 產生輸出、加以評估，再把批評意見送回，供下一次嘗試使用。 | 回饋可以清楚陳述、評估者有能力提供回饋，而且產生者能據以改進（[PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=20)）。 |

這張簡化重繪圖呈現每種工作流程的*形狀*。箭頭代表建置者定義的路徑；編排者的子任務和評估者的回饋，則是在這些路徑內選定的。

![五種工作流程的形狀：提示詞串接（輸入、步驟 1、步驟 2、輸出）；路由（分類器把輸入送往路徑 A 或 B）；平行化（工作者 A 和 B，然後合併）；編排者與工作者（編排者為工作者定義子任務，然後合併）；評估者與最佳化者（產生、評估，帶著回饋繞回，直到夠好為止）。分類、子任務和回饋依每次請求決定；路徑則是固定的。](../resources/workflow-shapes.svg)

*依 [PDF 第 16-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=16)使用的 [Anthropic 工作流程圖](https://www.anthropic.com/engineering/building-effective-agents)簡化重繪；並非重製 Anthropic 的原圖。*

關鍵區別在於**哪些決定是固定的，哪些是每次請求才做的**。在路由中，即使由模型為輸入分類，可能的去向仍是已知的。在編排者與工作者模式中，模型可以為這一次請求定義新的子任務。平行分段分割的是*不同的*工作；投票則重複*相同的*工作，再彙整答案。評估者與最佳化者迴圈不只是重複產生：回饋必須指出下一次嘗試能改進的地方。這些模式可以互相組合，不必只選其一（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=21)）。

<a id="storm-several-patterns-in-one-system"></a>

### STORM：一個系統中的多種模式

這堂課以 STORM 說明如何組合模式；STORM 能根據主題寫出長篇文章（[PDF 第 22-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=22)）。它的圖從調查相關文章開始，找出問答對話要採用的觀點，依調查結果草擬大綱，再利用對話和資料來源改進大綱。[附註解的圖（PDF 第 24 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=24)把不同部分對應到提示詞串接、平行化，以及近似的評估者與最佳化者模式。圖中也把依觀點進行的工作標示為接近編排者與工作者模式，並以註腳說明這個實例比較像平行化。

[![STORM 工作流程：調查相關文章、找出觀點、提出以來源為依據的問題，並改進大綱](../resources/lecture-06/storm-figure-2.png)](../resources/lecture-06/storm-figure-2.png)

*STORM Figure 2，裁切自 [Shao et al., NAACL 2024](https://aclanthology.org/2024.naacl-long.347.pdf)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

這項但書很重要：這些標籤描述的是*在較大管線中扮演的角色*，不是五個獨立的代理人，也不是五種互斥的實作。[PDF 第 25 頁回報的比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=25)還包含一項拿掉大綱階段的消融實驗。以該研究的自動文章品質指標來看，移除這個階段會讓數項分數下降，其中 ROUGE-1 從 45.82 降到 26.77。這支持了該階段在受評估設定中的重要性，但並未證明加上大綱對每項寫作任務都一定有幫助。

**課堂問答：為什麼要做這些對話，而不是直接產生大綱？** 講者解釋，依觀點進行的研究，目的是擴大涵蓋範圍，產生比直接生成更多元的文章。以地震主題為例，他舉了地質學家、政治人物和居民等觀點：他們的問題會帶出不同的資訊（[課堂影片，16:21](https://youtu.be/JC_pLC5EX_w?t=981)；[課堂影片，19:37](https://youtu.be/JC_pLC5EX_w?t=1177)）。這些對話是為大綱蒐集素材的方法，不只是多出來的草擬步驟。對預定的任務而言，它們的效益仍須大到足以抵過成本。

**課堂問答：什麼會讓對話停止？由誰決定已經夠好？** 講者憑記憶談到論文，說有一個對話長度上限，並以提示詞讓模型可以提早結束。他把這些說成系統設計上的選擇，而不是經過證實的品質保證（[課堂影片，21:22](https://youtu.be/JC_pLC5EX_w?t=1282)）。有人問是否由較大的監督模型評判較小的工作者，他說不記得 STORM 有這個部分，並提出這樣的監督者可以作為另外加上的評估者與最佳化者迴圈（[課堂影片，22:38](https://youtu.be/JC_pLC5EX_w?t=1358)）。請把這個提議的變化版和圖中的系統分開看待：對話結束或達到回合上限，並不能證明涵蓋範圍已經足夠。

### Archon：在工作流程組合中搜尋

Archon 把工作流程設計本身變成搜尋問題。[總覽（PDF 第 26 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=26)的輸入包括目標基準測試、推論呼叫預算、可用的模型，以及產生器、批評者、排序器、驗證器和融合器等技術。架構最佳化器會提出組合，在基準測試上評估樣本，再回傳符合該預算的設定。[元件表（PDF 第 27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=27)清楚列出各元件的不同工作：產生器提出候選答案；批評者描述優缺點；排序器負責挑選；融合器負責合併；驗證器檢查推理。

[![Archon 框架：基準測試、預算、模型和技術等輸入送進架構最佳化器，由它評估並選出工作流程](../resources/lecture-06/archon-figure-2.png)](../resources/lecture-06/archon-figure-2.png)

*Archon Figure 2，裁切自 [Saad-Falcon et al., arXiv:2409.15254v6](https://arxiv.org/pdf/2409.15254)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

[PDF 第 28 頁的數學任務架構](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=28)是其中一種搜尋結果：多個產生器把答案送給批評者和排序器，接著由融合器和驗證器處理，最後才輸出。這張圖是針對論文所評估的數學基準測試找到的例子，不是通用的預設做法。[PDF 第 29 頁的效能圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=29)回報，在圖中所示的各項基準測試上，隨著 Archon 可用的輸入／輸出 token 預算增加，平均分數也跟著提升。呼叫越多，成本也越高；建置者仍需選擇能反映真實任務的預算和評估集。

**課堂問答：產生器、批評者和排序器是分別訓練的模型嗎？** 講者說，Archon 使用現成的 LLM，以提示詞讓它們扮演這些角色（[課堂影片，28:04](https://youtu.be/JC_pLC5EX_w?t=1684)）。元件名稱描述的是那次呼叫做什麼，並不表示為該角色從頭訓練了新模型。搜尋的對象是工作流程的組合和模型的選擇，不一定會改變元件模型的權重。

**課堂問答：為什麼要用許多產生器？排序器處理得了所有答案嗎？** 講者解釋，預期的好處是候選解的多樣性；如果只是重複幾乎相同的答案，後續階段就沒什麼可以發揮（[課堂影片，30:39](https://youtu.be/JC_pLC5EX_w?t=1839)）。有人問排序是否可靠，他說要看情境，並以小型候選清單和非常大的候選清單做對比（[課堂影片，28:24](https://youtu.be/JC_pLC5EX_w?t=1704)）。這些是設計上的直覺，不是測量得出的普遍排序上限。增加候選答案可能提高成本，卻沒有帶來有用的多樣性或可靠的挑選步驟。

**課堂問答：標示為 GPT-4o 的融合器，只會合併 GPT-4o 的答案嗎？** 講者釐清，標籤指的是執行融合的模型。重新排序之後，融合器會收到一組候選回應；這一組不一定只包含同一個模型的回應（[課堂影片，32:00](https://youtu.be/JC_pLC5EX_w?t=1920)）。產生器的標籤要讀成候選答案的來源，融合器的標籤則要讀成處理這些候選答案的模型。

**帶著走的重點：** 從任務的已知結構開始。為每個決策邊界選擇一種模式；只有多出來的步驟值回成本時，才組合模式；並評估*整個*工作流程，不要假設有潛力的元件就保證最終答案良好。課堂的[回顧（PDF 第 30 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=30)強調，真實的工作流程往往是這些基本模式的組合。可重複使用的設計問題，見[組合工作流程模式](../concepts/workflow-composition-patterns.md)。

**學習檢核：** 某個系統把請求歸入三個已知類別之一，接著執行兩項獨立的檢查，最後草擬回覆。其中有哪些模式？如果模型必須為每次請求構思要做的檢查，設計會如何改變？

<a id="part-3-reasoning-and-acting-patterns-pdf-pages-31-54"></a>

## 第 3 部分：推理與行動模式（PDF 第 31-54 頁）

<a id="react-think-act-observe-repeat"></a>

### ReAct：思考、行動、觀察，再重複

模型一旦能選擇動作，設計問題就變成*它如何決定接下來要做什麼*（[PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=32)）。ReAct 讓推理步驟、工具動作和隨之而來的觀察交錯進行。在[搜尋範例（PDF 第 34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=34)中，模型先搜尋 Apple Remote，得知它控制 Front Row，再搜尋還有什麼能控制 Front Row。觀察改變了它的下一個查詢。只推理的答案可能建立在錯誤的假設上；只行動的紀錄則可能蒐集到證據，卻沒有善加利用。ReAct 結合兩者，不過這個例子並不表示每項任務都需要很長的迴圈。

[![ReAct 比較：針對一個搜尋問題，標準、思維鏈、只行動，以及思考、行動、觀察交錯的紀錄](../resources/lecture-06/react-figure-1-hotpotqa.png)](../resources/lecture-06/react-figure-1-hotpotqa.png)

*ReAct Figure 1（HotpotQA 部分），裁切自 [Yao et al.](https://arxiv.org/pdf/2210.03629)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

[PDF 第 35-36 頁的原始論文結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=35)比較了提示和微調，並顯示在所列的基準測試上，先推理再行動具有優勢。課堂指出，在那些原始實驗中，要得到最佳結果，微調很重要。這是特定模型和評估設定下的結果，並不是說現代每個 ReAct 式代理人都必須微調。與思維鏈更完整的比較，見[第 1 講](01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)。

<a id="reflexion-use-feedback-on-the-next-attempt"></a>

### Reflexion：把回饋用在下一次嘗試

Reflexion 加上了一個跨越多次*嘗試*的迴圈：行動者採取動作，評估者檢查結果，再由反思步驟把回饋轉成文字，供行動者下一次嘗試使用。[演算法（PDF 第 38 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=38)把這份反思當成經驗存在上下文中，不會在每次嘗試後更新模型的權重。[PDF 第 40 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=40)則在受評估的任務中，區分了有用的反思和單純重播過去軌跡的差別。

[![Reflexion 迴圈：行動者的軌跡、評估者與環境的回饋、自我反思，以及儲存的經驗](../resources/lecture-06/reflexion-figure-2a.png)](../resources/lecture-06/reflexion-figure-2a.png)

*Reflexion Figure 2a，裁切自 [Shinn et al.](https://arxiv.org/pdf/2303.11366)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

回饋的品質是重要的限制條件。[關於自我修正的提醒（PDF 第 41 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=41)顯示，在所引用的研究中，沒有新證據就要求模型重新評估自己的答案，可能讓結果更差。Reflexion 使用環境或評估者的回饋，讓下一次嘗試有所依據。CRITIC 更進一步：它的驗證器可以呼叫搜尋或計算機等外部工具，先檢查主張，再提出修正（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=42)）。實務上的區別在於：批評是有檢查作為後盾，還是只是聽起來有道理的第二意見。

**課堂問答：反思由什麼執行？測試了多少記憶？** 講者說，反思步驟就是用提示詞讓模型檢視一條軌跡並寫下反思，而不是特殊的權重更新機制。有人問是否比較過較大的記憶，他說展示的少次試驗實驗都放得進上下文，並未回答更廣泛的記憶擴展問題（[課堂影片，42:13](https://youtu.be/JC_pLC5EX_w?t=2533)；[課堂影片，42:51](https://youtu.be/JC_pLC5EX_w?t=2571)）。因此，反思少數幾次嘗試所展現的效益，不應解讀成「只要無限儲存經驗，代理人就會持續進步」的證據。

**課堂問答：如果模型內部已經會推理，還應該加上反思嗎？** 講者建議在專案自己的評估上比較各種方案：更換模型、加上或移除外部反思步驟，並測量哪個有幫助。他表示在這種情況下，自己偏好倚靠能力強的推理模型，同時強調要做消融實驗，而不是一定要重複模型內部的行為（[課堂影片，43:19](https://youtu.be/JC_pLC5EX_w?t=2599)）。這是關於實驗設計的建議，並不保證推理模型的內部自我修正能抓到所有錯誤，或能取代外部驗證。

<a id="codeact-express-an-action-as-code"></a>

### CodeAct：用程式碼表達動作

[CodeAct 範例（PDF 第 44-45 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=44)以「找出在哪個國家買手機最便宜」為題，比較一連串文字／JSON 工具呼叫與單一程式碼動作。程式碼可以表達走訪各國的迴圈、在函式之間傳遞中間值，並用一般的程式語法算出最小值。[PDF 第 46 頁回報的比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=46)顯示，在論文評估的任務中，程式碼動作的成功率較高，互動回合數較少。

[![CodeAct 比較：一邊是重複的文字或 JSON 工具呼叫，另一邊是包含迴圈和最小值計算的單一程式碼動作](../resources/lecture-06/codeact-figure-1-example.png)](../resources/lecture-06/codeact-figure-1-example.png)

*CodeAct Figure 1（範例部分），裁切自 [Wang et al.](https://arxiv.org/pdf/2402.01030)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

**如何解讀 `Environment` 列：** 這些是執行動作後回傳的結果，不是模型編造的數字。左邊的 `lookup_rates("Germany")` 回傳 `1.1`（範例的匯率乘數）和 `0.19`（稅率）。接著 `lookup_phone_price(...)` 回傳 `700`，而 `convert_and_tax(700, 1.1, 0.19)` 回傳 `916.3`，因為 `700 * 1.1 * (1 + 0.19) = 916.3`。右邊的程式碼動作在迴圈中做同類的查詢和計算，最後印出最便宜的結果。論文圖中右側的 `Environment` 列重複了 `1.1, 0.19`，與所示程式碼最後的 `print(...)` 不符；[課堂在 PDF 第 45 頁的版本](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=45)則在該處顯示 `Japan 904.0`。

**口頭說明：CodeAct 是用來取代整個 ReAct 迴圈的嗎？** 講者明確表示，這個程式碼動作的例子仍屬於 ReAct 式。模型先推理，再寫程式碼作為動作，然後觀察執行結果；如果結果不夠，可以再產生另一個程式碼動作（[課堂影片，47:23](https://youtu.be/JC_pLC5EX_w?t=2843)）。程式碼改變的是動作的形式，可以把數項操作放進同一個回合。它並不要求整個任務在一個程式內完成，也沒有排除模型再做後續決定的可能。

**實務延伸：** 程式碼是有用的*動作格式*，但這並不是要你讓模型對正式環境的系統執行任意程式碼。哪些函式可用、什麼可以更改、哪裡需要核准，仍由執行環境決定。這和[第 4 講的工具介面一節](04-tool-use.md#part-4-standard-interfaces-pdf-pages-47-56)討論的是同一道邊界。

<a id="plan-first-rewoo-and-llmcompiler"></a>

### 先規劃：ReWOO 與 LLMCompiler

ReWOO 把規劃與執行分開。規劃者寫出一連串工具呼叫，並為中間結果命名；工作者負責執行；求解者再用收集到的證據作答。在 [PDF 第 48 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=48)中，`#E1` 儲存一項搜尋結果，後面的步驟直接引用 `#E1`，不必在每次觀察之後都請規劃者重新推理。這減少了重複的模型呼叫，也讓執行階段依循比較明確的路線。[PDF 第 49 頁的論文比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=49)回報，在受測的設定中，它的準確率優於圖表中的 ReAct 基準線，使用的 token 也較少。

[![ReWOO 工作流程：規劃者寫出相依的步驟，工作者填入證據，求解者再把計畫與證據結合](../resources/lecture-06/rewoo-figure-1.png)](../resources/lecture-06/rewoo-figure-1.png)

*ReWOO Figure 1，裁切自 [Xu et al.](https://arxiv.org/pdf/2305.18323)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

LLMCompiler 把計畫變成相依關係圖。獨立的搜尋可以平行執行，計算則要等它們的結果；如果觀察結果有需要，系統可以重新規劃（[PDF 第 50-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=50)）。[PDF 第 52 頁的基準測試表格](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=52)回報，它在受評估的任務上延遲較低，但這些數字並不表示每份計畫都能平行化。需要前一個結果的步驟仍然必須等待。課堂的[回顧（PDF 第 54 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=54)指出，平行工具呼叫現在已涵蓋這種執行模式的一大部分，而規劃仍然有用，包括用於子代理人的編排。

**課堂問答：是什麼讓重新規劃成為動態的？** 講者解釋論文時，描述了由驗證器檢查任務是否完成；如果失敗，控制權可以回到規劃階段，產生新計畫後再試一次（[課堂影片，53:52](https://youtu.be/JC_pLC5EX_w?t=3232)）。關鍵區別在於，計畫可以在收到執行回饋後修訂，而不是當成不可更改的順序。這描述的是控制迴圈，並不保證驗證器能偵測到每次失敗，也不保證反覆重新規劃就會成功。

| 模式 | 下一個決定發生在哪裡 | 多出來的步驟換到什麼 |
| --- | --- | --- |
| ReAct | 模型在每次觀察後重新決定。 | 依新的證據調整下一個動作。 |
| Reflexion / CRITIC | 評估者或驗證器的意見供修訂或之後的嘗試參考。 | 把經過檢查的回饋轉化為更好的下一次嘗試。 |
| CodeAct | 程式碼在一個動作內處理控制流和資料流。 | 精簡地表達迴圈和計算。 |
| ReWOO / LLMCompiler | 由計畫在執行之前或執行期間定義工作。 | 重複使用路線，並可同時執行獨立的任務。 |

**帶著走的重點：** 判斷任務需要的是哪一種：每次得到工具結果後由模型重新決定、跨越多次嘗試的回饋、精簡的可執行動作，還是程式碼能執行的計畫。這些模式可以並存，但每多加一個迴圈或呼叫，都應該值回成本，並有可觀察的結果。

關於這兩項貫穿各模式的選擇，見[何時決定下一個動作](../concepts/when-to-decide-the-next-action.md)和[以回饋為依據的修訂](../concepts/feedback-grounded-revision.md)。

**學習檢核：** 兩項搜尋可以獨立進行，但有一項計算需要兩者的結果。哪些部分可以平行執行？如果第一項搜尋的結果可能顯示第二項搜尋沒有必要，會有什麼改變？

<a id="part-4-context-management-patterns-pdf-pages-55-75"></a>

## 第 4 部分：上下文管理模式（PDF 第 55-75 頁）

<a id="keep-the-next-decision-focused-without-losing-continuity"></a>

### 讓下一個決定保持聚焦，又不失連續性

代理人可能累積指示、訊息、檢索到的文件、工具結果，以及自己的動作。上下文管理器決定其中哪些會在下一次呼叫時送到模型（[PDF 第 56-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)）。不必在每個提示詞中都放進完整歷史。[PDF 第 58 頁的「大海撈針」範例](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=58)說明，即使文字在技術上放得下，某項事實在很長的上下文中仍可能變得較難取出。它回報的是對 Claude 2.1 的測試，所以這是評估上下文選擇的理由，而不是對目前所有模型表現的斷言。

這堂課提出兩項指導原則（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)）：讓**上下文聚焦**在目前任務需要的內容，並在各次呼叫之間**保持連續性**，讓要求、限制、進度和有用的發現得以保留。課堂也提到要保住 KV cache：維持穩定的提示詞前綴，就能重複使用快取的運算。這是效能上的考量，保留正確的任務資訊則是正確性上的考量。[第 2 講的上下文工程概念頁](../concepts/context-engineering.md)更詳細地說明了選擇、排序和評估。

<a id="five-compatible-patterns"></a>

### 五種可以並用的模式

[PDF 第 61 頁的總覽](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)把設計選擇歸類如下：

| 模式 | 哪些內容仍可取用 | 下一次模型輸入有什麼改變 |
| --- | --- | --- |
| **持久化事件日誌** | 原始的動作、觀察和訊息保留在持久的紀錄中。 | 從日誌重建一份挑選過的檢視。 |
| **記憶卸載** | 有用的資訊存放在目前提示詞之外，例如記憶儲存區或檔案。 | 需要時再取回相關項目。 |
| **壓縮（compaction）** | 以較短的摘要代表較早的推理、動作和觀察。 | 摘要取代部分詳細歷史。 |
| **觀察遮罩** | 舊的工具結果可以留在事件紀錄或其他可取回的儲存區中。 | 後續提示詞會隱藏或截斷它們冗長的內容。 |
| **上下文隔離** | 不同的工作者或子代理人各有針對自身任務的上下文。 | 每個模型只看到分配給它的部分；上層代理人收到挑選過的結果。 |

**事件日誌：** 課堂的例子是 OpenHands（[PDF 第 62-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=62)）。它的動作與觀察事件提供持久的歷史，每次 LLM 輸入都從這段歷史重建。日誌是「發生過什麼」的紀錄；提示詞則是該紀錄的一種*檢視*。保留日誌也能讓外部觀察者監看系統，而不必把記錄下來的每個位元組都塞進模型的上下文。

[![OpenHands 架構：代理人與執行環境之間有事件串流，記錄動作與觀察](../resources/lecture-06/openhands-figure-2-event-stream.png)](../resources/lecture-06/openhands-figure-2-event-stream.png)

*OpenHands Figure 2，裁切自 [Wang et al., ICLR 2025](https://arxiv.org/pdf/2407.16741v3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

**卸載與壓縮：** [MemGPT 範例（PDF 第 64 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=64)把有用的事實存進記憶，之後可以取回，不必在目前的提示詞中帶著整段對話。相較之下，[壓縮（PDF 第 65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=65)以較短的敘述取代先前的步驟。卸載要成功，得能再次找到正確的項目；壓縮要成功，摘要就得保留未來決策所需的事實和限制。兩者都不等同於把每項原始細節留在模型輸入中。

[![MemGPT 範例：把生日這項事實寫入持久記憶，再從記憶中搜尋先前對話的細節](../resources/lecture-06/memgpt-figures-1-2-memory.png)](../resources/lecture-06/memgpt-figures-1-2-memory.png)

*MemGPT Figures 1-2，裁切自 [Packer et al.](https://arxiv.org/pdf/2310.08560v2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

**遮罩觀察：** 工具輸出可能占去代理人上下文的大部分，在程式任務中尤其如此。[PDF 第 66-67 頁的圖示](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=66)以簡短的遮罩取代較舊、較長的觀察，而不是請模型摘要整段歷史。[PDF 第 68 頁的論文結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=68)比較了受測代理人的成本和解題率；這些結果並未證明遮罩一定勝過摘要。如果之後可能再用到舊的輸出，就要保留檢視它的方法，不要丟掉唯一的副本。課程也用「遮罩」（mask）一詞指稱另外兩種機制：第 2 講的因果注意力遮罩和第 11 講的損失遮罩，它們的作用不同。見[三種遮罩有何不同](../concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

[![三種上下文歷史：未修改的觀察、較舊的觀察以遮罩取代，以及較早的回合以摘要取代](../resources/lecture-06/observation-masking-figure-3.png)](../resources/lecture-06/observation-masking-figure-3.png)

*觀察遮罩 Figure 3，裁切自 [Lindenbauer et al.](https://arxiv.org/pdf/2508.21433v3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視完整尺寸。*

**口頭說明的實作取捨：多久該遮罩一次舊的觀察？** 講者解釋，遮罩可以是對事件日誌做的程式化轉換，不需要由 LLM 產生摘要。不過，更動較早的輸入，可能使更動部分及其後內容的快取運算失效。他提出一種可能的取捨：每隔數個回合才批次做這類編輯，而不是每次呼叫都改寫舊的上下文（[課堂影片，1:05:56](https://youtu.be/JC_pLC5EX_w?t=3956)；[課堂影片，1:07:11](https://youtu.be/JC_pLC5EX_w?t=4031)）。減少可見的 token 和提高快取重用是不同的目標；實作時必須測量兩者合起來的效果。範例中的頻率並不是建議的通用設定。

**隔離與揭露：** [PDF 第 69 頁的子代理人圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=69)讓各個工作者有自己的上下文視窗，以便專注於自己的子任務。漸進式揭露（progressive disclosure）是相關的選擇技巧：[PDF 第 70 頁的 skill 檔案範例](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=70)在詳細指示變得相關時才提供，而不是把所有 skill 都放進初始提示詞。這是兩種不同範圍的隔離：一種分開各代理人的工作上下文；另一種控制素材何時進入某個代理人的上下文。

**課堂問答：skill 和工具有什麼不同？代理人如何發現 skill？** 講者區分了兩件事：把指示載入代理人的上下文，以及對環境執行某項能力。閱讀處理 PDF 的 skill，可以告訴模型該做什麼，但模型仍須呼叫工具才能完成工作（[課堂影片，1:09:47](https://youtu.be/JC_pLC5EX_w?t=4187)）。在後續提問中，他描述的做法是在上下文中列出 skill 的名稱或位置，需要時才載入完整內容（[課堂影片，1:10:20](https://youtu.be/JC_pLC5EX_w?t=4220)）。這描述的是預期的發現方式；光是告知有某個 skill，並不保證模型會載入它、遵循它，或在壓縮後保留載入的每項細節。

課堂明確指出，這些策略可以結合使用（[PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=71)）。[PDF 第 73-74 頁的分類法](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=73)提供了另一種歸類方式：**寫入**（write）資訊供日後使用、**選擇**（select）現在要取回什麼、**壓縮**（compress）留在提示詞中的內容，以及把工作**隔離**（isolate）在不同的上下文中。[回顧（PDF 第 75 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=75)再次以聚焦和連續性，作為檢驗任何組合的標準。

**帶著走的重點：** 問問下一次模型呼叫必須知道什麼、什麼應該留在外部並可取回，以及什麼必須在遮罩或摘要之後仍然保留。要用真實任務檢查這些決定；光是節省 token，並不能說明代理人保留了正確的資訊。關於紀錄與提示詞的區別，見[儲存的歷史與模型上下文](../concepts/stored-history-and-model-context.md)。

**學習檢核：** 代理人手上有一份 20,000 行的工具結果、一項使用者不容妥協的核准要求，以及一長串先前嘗試的紀錄。你會遮罩哪一項？哪一項會在提示詞之外逐字保留？哪些事實必須讓模型一直看得到？

<a id="part-5-pi-case-study-pdf-pages-76-83"></a>

## 第 5 部分：Pi 案例研究（PDF 第 76-83 頁）

### 預設值經過深思熟慮的小型 harness

這堂課以 [Pi](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=77) 作結。Pi 是程式代理人的 harness，用來說明前面談過的設計選擇如何在同一個系統中配合。*Harness* 是模型外圍的軟體：它提供工具、執行工具呼叫、儲存對話，並準備模型的下一次輸入。Pi 的設計從一個小型核心開始，使用者可以依自己的工作流程擴充。[PDF 第 78 頁的投影片](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=78)列出它預設不提供的功能，包括子代理人、規劃模式、代理人待辦清單、背景 bash，以及逐一動作的權限檢查。這些是針對所提供 harness 的選擇，並不是說模型搭配擴充功能或外圍程式碼後就做不到。

[工具投影片（PDF 第 79 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=79)列出 `read`、`bash`、`edit` 和 `write` 為預設啟用的工具。`read` 檢視檔案，`bash` 執行 shell 命令，`edit` 和 `write` 更改檔案。投影片的截圖還列出其他內建工具；*內建*並不等於*預設啟用*。公開少量工具，可以讓模型當下的選擇比較容易檢視，但 `bash` 的範圍很廣：命令會產生什麼影響，取決於執行它的環境和權限。

### 由模型主導的迴圈與會分支的歷史

Pi 的[代理人迴圈投影片（PDF 第 80 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=80)描述了 ReAct 式的循環：模型考量目前的輸入，發出結構化的工具呼叫，由 harness 執行，結果再成為下一次模型呼叫的觀察。JSON 結構指明要求的工具和引數；harness 負責剖析並執行呼叫。在這個案例中，模型從可用的工具中選擇下一次工具呼叫，因此這個迴圈的路線比固定工作流程更受模型控制。ReAct 和先規劃的替代做法，見[第 3 部分](#part-3-reasoning-and-acting-patterns-pdf-pages-31-54)。

同一張投影片把對話歷史畫成**樹狀**。使用者可以回到較早的位置，沿著另一條分支繼續。那條分支是工作階段的另一種延續，並不會自動成為平行的工作者或子代理人。模型的下一個提示詞依循所選的分支，所以分支會改變哪些先前訊息算是目前的對話。

<a id="context-is-assembled-for-each-model-call"></a>

### 每次呼叫模型都要組裝上下文

[上下文投影片（PDF 第 81 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=81)指出第 4 部分談過的三種機制：

| 機制 | 在 Pi 中的意義 |
| --- | --- |
| **從工作階段事件到模型輸入** | 儲存的對話會轉換成模型在目前分支上看到的訊息。儲存的紀錄和目前的提示詞是兩回事。 |
| **透過 skill 漸進式揭露** | 只簡短告知有哪些 skill 可用；需要時才讀取詳細指示，讓不相關的 skill 文字不進入初始提示詞。 |
| **壓縮** | 把較舊的上下文做成摘要，讓很長的對話能以較短的模型輸入繼續。 |

Pi 的壓縮參考文件展示了較舊的歷史經過摘要後，模型會收到什麼：

```text
LLM 看到的內容：

  ┌────────┬─────────┬─────┬─────┬──────┬──────┬─────┬──────┐
  │ system │ summary │ usr │ ass │ tool │ tool │ ass │ tool │
  └────────┴─────────┴─────┴─────┴──────┴──────┴─────┴──────┘
       ↑         ↑      └─────────────────┬────────────────┘
    提示詞   來自壓縮          從 firstKeptEntryId 起的訊息
```

*摘錄自 [Pi 的壓縮文件](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/compaction.md#how-it-works)，Copyright (c) 2025 Mario Zechner，[MIT License](https://github.com/earendil-works/pi/blob/main/LICENSE)。也出現在 [PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=81)。*

這張圖說明了[聚焦與連續性的取捨](#part-4-context-management-patterns-pdf-pages-55-75)：送到模型的舊 token 變少，但摘要必須保留日後需要的要求和發現。`firstKeptEntryId` 標記第一筆逐字保留的近期工作階段項目；較舊的項目仍留在儲存的工作階段中。Pi 的 [skill 文件](https://pi.dev/docs/latest/skills)說明，在提供 skill 的名稱和描述之後，才會載入完整指示。文件補充，何時讀取由模型決定；由於模型可能沒有載入相關的 skill，使用者可以用 `/skill:name` 強制載入。

<a id="minimalism-leaves-a-safety-decision-to-the-builder"></a>

### 極簡設計把安全決策留給建置者

[安全投影片（PDF 第 82 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=82)提醒，Pi 以其行程的權限執行，不會在每次工具動作之前暫停等待核准。這對 `bash`、`edit` 和 `write` 尤其重要：工具清單很短，並不會限制這些工具能影響什麼。Pi 的[安全文件](https://pi.dev/docs/latest/security)建議縮小該行程可用的檔案和憑證範圍，或使用隔離的環境。它的專案信任決定，控制的是啟動時是否載入專案提供的資源；那不是逐一動作的核准邊界。

**課堂問答：為什麼極簡的 harness 也能運作良好？功能較豐富的 harness 能彌補較弱的模型嗎？** 講者的看法是，底層模型越強，就越不需要複雜的鷹架（scaffold），能力較弱的模型則可能受益於更多支援。他把模型與 harness 的組合視為需要測試的取捨，並另外提醒，Pi 缺少逐一動作的防護措施，視應用而定可能有風險（[課堂影片，1:15:17](https://youtu.be/JC_pLC5EX_w?t=4517)；[課堂影片，1:16:02](https://youtu.be/JC_pLC5EX_w?t=4562)）。這些是設計上的判斷，並未證明較強的模型都需要較少鷹架、額外的鷹架總是值得，或任務成功就代表安全。

**帶著走的重點：** Pi 結合了由模型主導的動作迴圈、少量的預設工具、會分支的歷史、有選擇的上下文建構、skill 載入和壓縮。[課堂回顧（PDF 第 83 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=83)以它說明，代理人 harness 可以很簡單，但仍需要在上下文和安全方面做出明確的選擇。

**學習檢核：** 如果程式代理人只公開四個預設工具，為什麼它可能仍需要隔離的執行環境？如果使用者從較早的訊息開出分支，下一次模型輸入應該包含哪段對話歷史？

## 實務連結

**實務延伸：** 以下第一手經驗揭露了上下文與執行的邊界；其中提議的防護措施並不是課堂給出的保證。

| 課程概念 | 案例與證據 | 帶回自己系統的問題 |
| --- | --- | --- |
| 在各次呼叫之間保留要求。 | [用第一性原理文件防止偏移](../field-notes/first-principles-document-against-drift.md)：一個 POC 逐漸偏移成另一項產品；作者描述了定期確認、建置指示，以及針對每次變更的檢查器。 | 最初的目標實際上如何傳到之後的工作階段？由誰檢查它是否仍在主導工作？ |
| 編排者把工作派給另一個工作者。 | [狀態不明的派工逾時](../field-notes/ambiguous-agent-dispatch-timeout.md)：ChatGPT 把任務派給一個 CLI 程式代理人，等待時逾時；私人紀錄顯示代理人的工作階段有重疊，而原始呼叫者的引數和最終的外部結果仍未經查證。 | 重試之前，哪些證據能區分「工作未被接受」和「工作仍在執行」？ |
| 逐步分配控制決策。 | [固定工作流程或模型決策](../field-notes/fixed-workflow-or-model-decision.md)追溯一個開發專案：意圖解讀移交給模型，寫入檢查仍由程式碼負責，使用者則保留核准權。之後的一項實驗同時更動了模型、檢查和限制。 | 你的工作流程中，哪個決定需要解讀？執行之前仍必須經過哪項控制？ |

接著閱讀[由工作流程還是模型決定](../STUDY_GUIDE.md#workflow-or-model-decision)或[上下文與記憶](../STUDY_GUIDE.md#context-and-memory)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
