# 第 1 講：代理式系統導論

**課程教材：** [第 1 講投影片][lecture-slides] | [課堂影片](https://youtu.be/DGI4vucR71w) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 20 分鐘。**建議先讀：** 不需要。從這裡開始。

## 重點摘要

第一堂課為 CS 329Z 接下來的內容畫出全貌。代理人系統把模型與其他元件結合起來，讓它能蒐集資訊、採取動作，並回應接下來發生的事。這門課要問的是：如何設計這些元件、提供合適的資料，以及判斷最後的系統是否運作得可靠又安全。本頁導讀這堂課的主要概念；後面各講會深入探討每個主題。

<details>
<summary>本頁如何引用資料來源</summary>

投影片參照使用 PDF 頁碼，並連結到所引用的頁面。

有些內容來自講者的口頭說明，而不是投影片。這些內容會引用[課堂影片](https://youtu.be/DGI4vucR71w)並附上時間戳記連結，例如「課堂影片，52:00」。時間戳記來自影片的自動字幕，字幕以 30 秒為一行，因此所引用的內容會在連結時間之後的 30 秒內開始。由於字幕是機器產生的，含有辨識錯誤，口頭內容都經過改寫，只有簡短且不會誤解的片語才直接引用。

</details>

<a id="from-agents-to-llm-agents"></a>

## 從代理人到 LLM 代理人

[歷史概覽（投影片第 19-27 張）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=19)的起點，遠早於現今的語言模型。早期的定義從代理人與環境的關係來描述它：感知正在發生的事、採取動作，並接收新的資訊。強化學習把這個互動迴圈變成核心的研究對象。在 [Sutton 與 Barto 的代理人－環境迴圈（第 22 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=22)中，代理人採取動作，環境則回傳下一個狀態與獎勵。投影片的例子包括在 Atari 上的 DQN 與 AlphaGo。以 LLM 為基礎的系統擴展了這個概念，用語言來解讀觀察、選擇工具，並表達中間的計畫。

[LLM 時代（第 23 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=23)把 Transformer 架構與 GPT-3 的少樣本上下文學習（in-context learning）放在一起：模型看到任務說明與幾個任務範例，這裡的任務是把英文翻成法文。投影片還補充：「不執行任何梯度更新。」[第 9 講](09-optimization.md#few-shot-examples-which-ones-and-in-what-order)展示同樣的少樣本範例，而[少樣本示範與 bootstrapping](../concepts/few-shot-demonstrations-and-bootstrapping.md)則說明如何選擇與產生這類範例。

[LLM 帶來的可能性（第 24 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=24)是推理與工具使用，投影片以幾個例子呈現：思維鏈提示、WebGPT 的網頁瀏覽，以及 MRKL，它把語言模型連接到計算機與天氣 API 等專家模組。[時間軸（第 25 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=25)接著標示「代理人」的興起：ReAct（2022 年 10 月）、ChatGPT（2022 年 11 月 30 日）、GPT-4（2023 年 3 月 14 日）、BabyAGI（2023 年 3 月 28 日）與 AutoGPT（2023 年 3 月 30 日）。

最後兩張圖表投影片為這段歷史作結。[模型能力（第 26 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=26)顯示從 GPT-3、GPT-4 到 GPT-5，在重要基準測試上的準確率持續上升，而 GPT-4 之後用的是另一組基準測試。[代理人能力（第 27 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=27)顯示 SWE-bench Verified 的準確率隨時間上升，並在 OSWorld 2.0 與 Terminal-Bench 4.0 上畫出準確率與 API 成本的關係。其中幾項基準測試會在第 13 講的[基準測試生命週期](13-evaluation-fundamentals-and-benchmark-design.md#benchmark-lifecycle-propose-adapt-saturate-replace)中再次出現，那一節說明評估如何隨能力提升而改變。[評估的不確定性與成本](../concepts/evaluation-uncertainty-and-cost.md#treat-resources-as-part-of-the-result)則解釋，為什麼看分數時也要一併看成本。

這段歷史之所以有用，是因為它讓焦點保持在**互動**上。模型從一個提示詞產生一個答案，只是故事的一部分。一旦它能搜尋、呼叫 API 或變更檔案，下一個決定就會取決於前一個動作的結果。

**課堂延伸閱讀：** [代理人的歷史](01a-history-of-agents.md)進一步說明 1990 年以前與 1990 年代的投影片（第 20-21 張）：Contract Net Protocol、Society of Mind、Maes、Wooldridge 與 Jennings，以及 Russell 與 Norvig。

**學習檢核：** 在第 24 張投影片的例子中（思維鏈提示、WebGPT 的網頁瀏覽，以及 MRKL 的專家模組），哪些會像第 22 張投影片的迴圈那樣，讓模型的下一步取決於模型外部回傳的結果？如果第 23 張投影片的範例幫助模型翻譯了「cheese」，之後的提示詞不附這些範例，還能受益嗎？

<a id="the-agent-loop-and-its-components"></a>

## 代理人迴圈與它的元件

[代理人剖析（第 29 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=29)展示一段 ReAct 執行紀錄：代理人找到胡椒罐，並把它放進抽屜。投影片把模型對應到 LLM 核心、`Think[...]` 對應到規劃與推理、「到目前為止的執行紀錄」對應到記憶、`Act:` 對應到工具，`Obs:` 則對應到環境。這五項在下面都會再次出現，並加上代理人動作。

[代理人圖（第 30 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=30)區分了幾項容易混為一談的工作：

- **LLM 核心（模型）：** 根據收到的上下文，產生下一個回應或動作。
- **推理與規劃：** 幫助系統在行動前想清楚該怎麼選，或在出現新證據後決定該做什麼。
- **記憶：** 保留在之後的步驟或任務中可能重要的資訊。課堂預告了關於經驗、知識與可重複使用技能的記憶。
- **工具：** 讓系統檢索資訊、計算、執行程式碼，或與其他軟體互動。
- **代理人動作：** 工具呼叫、互動，以及對使用者的回應。
- **環境：** 代理人觀察其狀態，也可能加以影響的外部系統。

以下是[第 30 張投影片的圖](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=30)中各項關係的簡化呈現：

![代理人迴圈，由第 30 張投影片簡化：規劃與推理以及記憶提供輸入給 LLM 核心，由它使用工具，對環境採取代理人動作；代理人接著觀察環境的新狀態。](../resources/agent-loop.svg)

講者強調，這種拆解方式並不是唯一的：不同研究者會用不同名稱稱呼相同的部分（[課堂影片，26:30](https://youtu.be/DGI4vucR71w?t=1590)）。[代理人的類似定義（第 31 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=31)把兩張圖並排。左圖來自 [Lilian Weng 的「LLM Powered Autonomous Agents」](https://lilianweng.github.io/posts/2023-06-23-agent/)，講者說這是一位 OpenAI 研究員在 2023 年的部落格文章，以工具、記憶、規劃與動作為主軸（[課堂影片，27:00](https://youtu.be/DGI4vucR71w?t=1620)）。右圖標示為「Cognitive Language Agents (Sumers and Yao, 2024)」，組成也類似：記憶、從記憶讀取的檢索、寫入記憶的學習，以及推理。講者總結，雖然用詞不同，兩者指向的是同一種架構：一個 LLM 在環境中，以迴圈方式推理、記憶、使用工具並採取動作（[課堂影片，27:30](https://youtu.be/DGI4vucR71w?t=1650)）。[第 7 講](07-agent-memory-architectures.md#a-map-of-the-agents-memories)會介紹 CoALA（Cognitive Architectures for Language Agents，Sumers et al., 2024），它看來就是右圖背後的框架；該講用它來定位代理人中不同的記憶角色。

這個迴圈是**觀察 -> 決定 -> 行動 -> 再次觀察**。在 [ReAct 範例（第 36 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)中，一次搜尋結果改變了系統接下來要找的東西。這說明工具呼叫為什麼不只是最終答案的附加功能：它的結果可以更正假設，並改變調查方向。對任何設計都值得問的是：模型會收到哪些觀察？又被允許採取哪些動作來回應？

在這個迴圈中，**推理與規劃**是什麼意思？[第 33 張投影片的比較](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=33)區分了三種觀點：

| 觀點 | 推理與規劃的意思 |
| --- | --- |
| 人類 | 演繹、類比與規劃等心智歷程。 |
| LLM | 模仿某些人類心智歷程的中間生成內容，例如在給出答案前先把問題想過一遍。 |
| 代理人 | 更新代理人自身狀態的內部動作，幫助它決定下一步要做什麼。 |

這裡的**狀態（state）** 是指代理人在步驟之間帶著走的東西，例如蒐集到的資訊、目前的計畫與待辦任務。可以把回答提示詞的 LLM 想成建議步驟的**顧問**；以它為核心打造的代理人，則像是**專案執行者**，還會實際行動、追蹤進度，並依回饋調整。

**與實務的連結：** 在一次工作上的程式設計工作階段中，GitHub Copilot 在 Linux 虛擬機器上搜尋與任務相關的字串。它先執行 `rg`，收到「command not found」，接著改用 `grep` 繼續搜尋。失敗的呼叫透露了 `rg` 無法使用，而這項觀察改變了下一個動作。原本的提示詞並未說明安裝了哪些指令，是環境提供了這項資訊。這說明了「行動－觀察－行動」的迴圈，以及下面的 ReAct 比較。這個例子來自實務，不是來自課堂。

**學習檢核：** 假設有個代理人在找胡椒罐，它到 1 號櫃看見一個花瓶，之後又回到 1 號櫃。如果那項觀察當時已經從執行紀錄中消失，是第 29 張投影片對應關係中的哪個元件失敗了？如果那項觀察仍在執行紀錄中，代理人卻還是回去了，你會改為檢查哪些元件？

<a id="react-compared-with-chain-of-thought"></a>

### ReAct 與思維鏈的比較

課堂對比了[只推理不行動（第 35 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)與 [ReAct（Reason + Act，第 36 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)：

| 做法 | 如何得出答案 | 主要限制或好處 |
| --- | --- | --- |
| 思維鏈（CoT） | 在回答前產生中間推理，使用已在上下文中的資訊。 | 看似合理的推理路徑，仍可能建立在錯誤的事實上。 |
| ReAct | 交替進行推理、工具動作與觀察；後續步驟可以使用新取得的證據。 | 可以檢查並修正假設，但答案仍取決於搜尋與解讀的品質。 |

![被問到「吉隆坡現在天氣如何？」時，思維鏈根據一般知識給出未經驗證的猜測；ReAct 則呼叫天氣工具、觀察最新報告，再據此回答。](../resources/concepts-visualization/cot-vs-reAct.gif)

*示意圖，不是來自投影片：這個問題問的是目前狀況，只有工具呼叫才能回答。*

在投影片的 Apple Remote 問題中，單靠推理得到的是錯誤答案。ReAct 執行紀錄則搜尋該遙控器原本控制的軟體，循著搜尋結果找到正確的條目，並回答**鍵盤功能鍵（keyboard function keys）**。[比較投影片（第 37 張）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)指出，幻覺是 CoT 的嚴重問題，而 ReAct 可以幫助減輕。下一張投影片介紹**自我一致性（self-consistency）**：取樣多條 CoT 推理路徑，再彙整它們的最終答案。這可以改善答案，但不會加入外部觀察，而外部觀察正是 ReAct 的特點。

[何時決定下一個動作](../concepts/when-to-decide-the-next-action.md)比較兩種時程：ReAct 在每次觀察後重新決定，而第 6 講的 ReWOO 與 LLMCompiler 則先規劃好幾個動作再執行。

<a id="scripted-illustration-no-llm-call"></a>

#### 照腳本編寫的示範，沒有呼叫 LLM

下面的執行紀錄與 Apple Remote 範例採用相同的流程，但問題是為這份筆記另外撰寫的。段落與選擇都是 [examples/react-trace](../examples/react-trace/README.md) 中的固定規則，沒有呼叫任何語言模型。投影片本身的答案仍然是**鍵盤功能鍵**。

問題是：Northwind 桌上型遙控器的綠色按鈕有什麼作用？初始信念是 `volume`。

| | 思維鏈 | ReAct |
| --- | --- | --- |
| 使用什麼 | 手上已有的信念。列出兩個段落，但沒有打開。 | 每次搜尋結果都能決定下一個查詢。 |
| 執行紀錄 | 沒有搜尋。 | 第 1 次搜尋看到「The Northwind desk remote was originally made for the Northwind keyboard.」（Northwind 桌上型遙控器原本是為 Northwind 鍵盤製作的。）第 2 次搜尋查詢 `Northwind keyboard`，看到「On the Northwind keyboard, the green button sends F14.」（在 Northwind 鍵盤上，綠色按鈕會送出 F14。） |
| 答案 | `volume` | `F14` |

`keyboard` 並不在問題裡，是從第一次觀察進入第二個查詢的。這就是第 36 張投影片的那個步驟，改用這些段落寫成。

![沒有搜尋時，回答 volume。第一次搜尋得知遙控器是為鍵盤製作的。第二次搜尋後回答 F14。照腳本編寫的示範，沒有呼叫 LLM。](../examples/react-trace/images/two-hop.png)

[第 37 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現 ReAct 與思維鏈的結果，以及包含幻覺在內的錯誤分析。亮度的比較是這個腳本範例的延伸，並不是那張投影片的主張：對於「The Northwind desk remote adjusts brightness」（Northwind 桌上型遙控器會調整亮度）這句話，一條規則回答 `brightness`，另一條較嚴格的規則會等到綠色按鈕被明確提及才作答，因此回答 `insufficient evidence`。[示範頁面](../examples/react-trace/README.md)記錄了全部七次執行，包括這一組對照。

**課堂延伸閱讀：** [反思與多代理人協調](01b-reflection-and-multi-agent-coordination.md)涵蓋投影片第 39-43 張：Reflexion，從書面反思中跨嘗試學習；多代理人辯論；以及把步驟委派給專門代理人的編排者。該頁還補充了原始論文的細節。

**學習檢核：** 在第 36 張投影片的執行紀錄中，哪些搜尋查詢是代理人在執行第一次搜尋之前就能寫出來的？另外，取樣五條思維鏈路徑，全都給出第 35 張投影片的答案「iPhone, iPad, iPod Touch」。它們的一致是否證明答案正確？ReAct 又能提供什麼，是更多樣本做不到的？

<a id="agent-memory"></a>

## 代理人記憶

[記憶投影片（第 45-49 張）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=45)從一個實際限制開始：代理人無法把過去的每個事件都放在上下文視窗裡；即使上下文非常大，相關事件也可能難以找到或運用。因此，記憶既要有**儲存**資訊的方法，也要有在需要時**檢索**的方法。

課堂[依內容為記憶分類（第 46 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=46)：

| 類型 | 儲存什麼 | 投影片的例子呈現什麼 |
| --- | --- | --- |
| [情節記憶（第 47 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=47) | 經驗與事件 | 生成式代理人的記憶流，由帶有時間戳記的事件組成；檢索記憶時，依結合新近程度、重要性與相關性的分數。 |
| [語意記憶（第 48 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=48) | 從事件中提煉出的知識 | 根據觀察寫成的反思，逐步累積成更高層次的結論。 |
| [程序性記憶（第 49 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=49) | 可重複使用的技能 | Voyager 的程式碼技能庫：經過驗證的程式會加入成為新技能，遇到新任務時再檢索相關技能。 |

[代理人記憶的類型與表示方式](../concepts/agent-memory-types-and-representations.md)加入了第 7 講的第四種類型，也就是工作記憶，並區分記憶保存什麼、如何儲存，以及如何送到模型。

講者在回答學生關於記憶設計的問題時，比較了每種類型對設計者的要求（[課堂影片，51:30](https://youtu.be/DGI4vucR71w?t=3090)）。情節記憶偏向啟發式的一端：代理人不必決定該記住什麼，而是全部都記。語意記憶可能需要一個獨立模組，只保留重要資訊，而不是全部；設計者可以提供示範，說明什麼算重要，以及該以什麼格式儲存。

接著，她舉了一個投影片上沒有的例子（[課堂影片，52:00](https://youtu.be/DGI4vucR71w?t=3120)）。那年稍早，有人用 OpenClaw 管理電子郵件，其中一位使用者的郵件開始被它刪除。使用者要求停止後，它仍繼續刪除，儘管使用者一開始就要求在執行這類動作前先徵詢意見。她的診斷是，問題出在上下文與記憶壓縮階段（[課堂影片，52:30](https://youtu.be/DGI4vucR71w?t=3150)）：為了有效率地儲存記憶，模型只保留它判斷為重要的內容，而「執行動作前先確認」並未被判斷為重要（[課堂影片，53:00](https://youtu.be/DGI4vucR71w?t=3180)）。她的結論是，如何確保記憶忠實，是關鍵的設計問題。

**實務延伸：** 講者沒有指明來源。貢獻者認為這就是 [Business Insider 報導（2026 年 2 月）](https://www.businessinsider.com/meta-ai-alignment-director-openclaw-email-deletion-2026-2)的事件；本筆記沒有任何細節取自該報導。只要代理人會壓縮自己的歷史，就會有同樣的風險：詞彙表的[壓縮（Compaction）](../GLOSSARY.md#compaction)條目指出，壓縮的成效取決於摘要是否保留了後續決策所需的事實與限制；第 2 講提醒，[丟掉關鍵要求可能改變代理人的行為](02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)；第 6 講則比較了[壓縮與其他上下文管理模式](06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns)。

**學習檢核：** 某個程式開發代理人在每次執行測試後，附加一筆帶有時間戳記的紀錄；從多次失敗中得出「測試需要一個執行中的資料庫」的結論；並儲存一支在測試前啟動資料庫的腳本。這三項各屬於哪種記憶？如果代理人是用程式碼中的固定規則選出該腳本，而不是透過檢索步驟，哪項設計選擇改變了？哪項沒有？

<a id="tool-use"></a>

## 工具使用

課堂以 [Toolformer（第 51 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=51)說明，使用工具牽涉好幾項決定：要呼叫**哪個** API、**何時**呼叫、提供**什麼引數**，以及**如何**納入結果。它的例子包括計算機、搜尋、翻譯與問答。[Gorilla（第 52 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=52)把範圍擴展到大型 API 集合；投影片展示了 API 呼叫的訓練與 API 資訊的檢索，並比較準確率與幻覺。能存取工具只是開始：正確地選擇與使用工具，也是代理人任務的一部分。

[學習與選擇工具](../concepts/learning-and-selecting-tools.md)從 Toolformer 與 Gorilla 一路談到第 4 講：模型如何學會何時呼叫工具，以及檢索如何幫助它從大型目錄中選擇。

**學習檢核：** 代理人必須回報：1,400 位參與者中有 400 位通過，百分比是多少。第一次執行沒有呼叫工具就用猜的；第二次把問題送到搜尋引擎；第三次以 `1400 / 400` 呼叫計算機；第四次以 `400 / 1400` 呼叫，得到 `0.29`，卻寫成 0.29%。每次執行分別是 Toolformer 四項決定中的哪一項失敗？如果像 Gorilla 那樣，代理人必須從大型 API 集合中選擇，哪種失敗會更容易發生？

<a id="compound-systems-and-control"></a>

## 複合系統與控制

課堂透過[三個層次（第 55 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=55)來看待代理人工程：**系統**（架構與控制）、**資料**（範例、示範與上下文），以及**評估**（測試與指標）。[複合 AI 系統（第 56 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)把 LLM 與其他元件結合。只改進模型，並不能解決這些元件該如何協同運作的問題。

在課堂中，系統層就是架構：代理人有哪些元件、如何連接；到目前為止談的內容都屬於這一層。資料層是代理人學習的內容，或放進提示詞的內容：訓練範例（講者預告了後面的 [SWE-smith](11-what-data-do-agents-need.md#swe-smith-create-bugs-that-existing-tests-can-detect)）、任務示範，或提供給代理人的上下文（[課堂影片，54:30](https://youtu.be/DGI4vucR71w?t=3270)）。評估層是用來判斷代理人是否有效的方法，也包括指標本身；講者提醒，選錯指標可能讓表現差的代理人看起來很好，所以指標值得謹慎看待（[課堂影片，55:00](https://youtu.be/DGI4vucR71w?t=3300)）。課程也依照同樣的三個層次進行。她建議，如果代理人的表現不如預期，除錯時不妨先問：問題出在系統、資料，還是評估（[課堂影片，55:30](https://youtu.be/DGI4vucR71w?t=3330)）？

一項重要的區別是[由誰選擇步驟](../concepts/workflows-vs-agents.md)。在工作流程中，由程式碼決定程序。在代理人中，模型則更需要負責決定下一步。同一個應用程式可以把某些選擇固定在程式碼中，把其他選擇交給模型。這樣一來，模型有多少自主權就成為可以檢視的設計選擇，而不是貼在整個產品上的標籤。

**課堂延伸閱讀：** [工作流程與代理人範例](01c-workflow-and-agent-examples.md)逐一講解第 56 張投影片列出的三個系統。Agentless 與 AlphaCode 2 把步驟固定在程式碼中；SWE-agent 則讓模型選擇步驟。該頁還補充了原始論文的細節與結果。

接下來幾張投影片介紹三種方式，擴展模型單靠自己能做到的事：

- **RAG：** [檢索 -> 增強 -> 生成（第 57 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=57)。在外部集合中找出相關素材，加入問題的上下文，再用該素材產生答案。
- **工具呼叫：** [選擇 -> 提供引數 -> 驗證 -> 執行（第 58 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=58)。呼叫者從可用的工具 schema 中選擇，並填入有型別的引數；呼叫會先經過檢查，才在沙箱中執行，結果再回到上下文。投影片的 `read_file` 例子把每個步驟具體化。
- **MCP：** [Model Context Protocol 圖（第 59 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=59)顯示 AI 應用程式與外部資料來源或工具之間的標準化連線，資料可以雙向流動。

這些機制回答的是不同的問題：如何引入資訊、如何要求執行操作，以及應用程式如何連接外部系統。單靠任何一項，都無法決定整體順序是由程式碼還是模型選擇。課堂在這裡只是預告，實作細節會在後面說明。

**學習檢核：** 某個客服助理一定會先檢索客戶的訂單歷史，再由模型決定要回覆還是呼叫 `refund` 工具。這兩個步驟分別由誰選擇？如果透過 MCP 連接工具，或改用更強的模型，會改變這一點嗎？如果工具的 schema 要求訂單 ID 是字串，模型卻以數字傳入，第 58 張投影片上的哪個步驟應該在執行前就擋下這次呼叫？

<a id="challenges-previewed-by-the-course"></a>

## 課程預告的挑戰

[挑戰地圖（第 61 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=61)列出五項反覆出現的困難：

| 挑戰 | 要問的問題 |
| --- | --- |
| 可靠性 | 錯誤是否會隨步驟累積？系統能不能復原？ |
| 訓練 | 獎勵稀疏，而 rollout 又長又昂貴時，代理人該如何學習？ |
| 長時程工作 | 如何避免相關的上下文隨時間被淹沒或偏移？ |
| 安全 | 能否在不跨越應遵守界線的情況下完成任務？ |
| 評估 | 我們該測量什麼？又該如何測試？ |

**實務延伸：** 以下說明錯誤為什麼會累積，並不是課堂上的例子。如果一項 20 個步驟的任務，每步有 95% 的機率成功，而且各次失敗彼此獨立，整次執行成功的機率就是 `0.95^20 ≈ 0.36`。真實的步驟很少彼此獨立，而且從錯誤中復原也會改變估計，但這個計算說明：即使每步的成功率很高，多數較長的執行仍可能至少有一步失敗。

課堂接著把**可靠性**與**評估**可靠性這件事分開。可靠性包括[不同執行之間的一致性、面對微小擾動的穩健性，以及可預測的失敗模式（第 62 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=62)。能力強的代理人在這些面向上仍可能不可靠；[能力與可靠性儀表板（第 63 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=63)讓這個落差清楚可見。單次成功的執行，並不能證明系統下次會有類似表現，也不能證明它失敗時是清楚易懂且可以復原的。

講者介紹這些面向時，說明這是普林斯頓大學的研究（[課堂影片，1:02:00](https://youtu.be/DGI4vucR71w?t=3720)）。第 63 張投影片顯示的是製作投影片當時的 HAL（Holistic Agent Leaderboard）可靠性儀表板；[即時儀表板](https://hal.cs.princeton.edu/reliability/)則顯示目前的狀態，自投影片擷取以來已有變化。她指著投影片，對比各模型的準確率與可靠性分數，兩者並沒有相同的趨勢（[課堂影片，1:02:30](https://youtu.be/DGI4vucR71w?t=3750)）。她的結論是，能力最強的代理人不一定最可靠，而評估也不只看效能，還要看可靠性與效率（[課堂影片，1:03:00](https://youtu.be/DGI4vucR71w?t=3780)）。效率只出現在口頭說明中，不在第 63 張投影片上。

**實務延伸：** 課堂在這裡沒有引用論文。儀表板背後的論文是 Rabanser、Kapoor、Kirgis、Liu、Utpala 與 Narayanan 的 ["Towards a Science of AI Agent Reliability"](https://arxiv.org/abs/2602.16666)（arXiv:2602.16666，2026 年 2 月），提出十二項指標，涵蓋一致性、穩健性、可預測性與安全。這裡沒有摘要它的定義與結果；請直接閱讀論文，不要從第 63 張投影片的快照推測。

安全方面的例子進一步拓寬視野。[任務完成與安全合規（第 64 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=64)可能背道而馳。代理人可能在[詢問缺少的使用者偏好（第 65 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=65)之前就先行動、被[對抗式彈出視窗（第 66 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=66)帶偏，或洩漏不適合讓[特定收件者（第 67 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=67)知道的資訊。課堂也提到[迎合與竄改獎勵（第 68 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=68)，以及[多代理人共謀（第 69 張投影片）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=69)。這些例子說明，評估除了看最終結果，也需要檢視證據、中間動作，以及是否遵守界線。

**課堂延伸閱讀：** [對抗式彈出視窗與動作驗證](01d-adversarial-popups-and-action-validation.md)為剛接觸代理人安全的讀者，介紹第 66 張投影片背後論文的術語、假設、結果與限制。該頁用虛構情境討論動作驗證、人工審查與評估概念。

**課堂延伸閱讀：** [PrivacyLens](01e-privacylens.md)涵蓋第 67 張投影片背後的論文。該頁說明論文如何從隱私規範建立測試案例，並比較兩種評估：詢問模型分享是否可以接受，以及讓模型寫出最終動作。也涵蓋研究結果，以及論文自己指出的限制。

**課堂延伸閱讀：** [The Mom Test、提問框架與 LLM 的諂媚行為](01f-sycophancy-and-question-framing.md)針對第 68 張投影片的迎合挑戰，檢視以重新表述問題作為提示詞介入手段，並附上完整範例、實測發現與解讀上的限制。

**學習檢核：** 某個代理人第一次執行就完成了檔案清理。以相同請求重跑時，它刪除了不同的檔案；請求措辭稍有改變時，它做到一半就停下；還有一次執行失敗，卻回報成功。這幾個問題分別屬於第 62 張投影片三個面向中的哪一個？如果某次執行算是完成，卻也刪掉了使用者要求保留的檔案，這是第 61 張投影片上的哪項挑戰？

## 帶著走的問題

1. 對於你熟悉的某項任務，哪些步驟可以事先指定？哪些需要模型判斷？
2. 系統在步驟之間必須保留哪些資訊，模型才不必重新推導已知的事實？
3. 你如何判斷，一個看似正確的答案是否來自可靠的證據與安全的動作？

<a id="connection-to-practice"></a>

## 實務連結

**實務延伸：** 這些案例應用了課堂所做的區別，並不是投影片上的例子或結果。

| 課程概念 | 案例與證據 | 可以帶回自己系統思考的問題 |
| --- | --- | --- |
| 由誰選擇下一步？ | [有界線的警報調查](../field-notes/alert-investigation.md)：親身實務經驗，把固定的路由與數值，結合模型解讀與人工核准。 | 哪些決策是已知的？哪些真的需要判斷？ |
| 看似合理的計畫不等於結果。 | [影片產物驗證](../field-notes/agent-video-artifact-validation.md)：親身經歷的事件，核准的剪輯與儲存的時間軸及播放結果不一致。 | 工具呼叫成功之後，你會檢查什麼來確認預期的結果確實存在？ |

接著閱讀[控制與權限](../STUDY_GUIDE.md#control-and-authority)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf
