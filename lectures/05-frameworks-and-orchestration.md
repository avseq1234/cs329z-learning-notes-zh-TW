# 第 5 講：框架與編排

**課程教材：** [第 5 講投影片][lecture-slides] | [課堂錄影](https://youtu.be/q0Q-Hy8TTps) | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：工具呼叫時發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

全文六個部分依序對應課堂的整體框架、DSPy、LangGraph、開源代理人 harness、編排與遙測，以及結尾的最佳實務。

<details>
<summary>本頁如何引用資料來源</summary>

以下投影片連結使用 PDF 頁碼。

口頭講解與課堂問答會附上時間戳記連結，例如「課堂錄影，12:43」。這些補充內容改寫自影片的自動字幕，字幕可能有辨識錯誤。每個連結都從相關講解附近開始播放，想了解前後脈絡，請從該處繼續往下看。實務延伸仍會另外標示。關於函式庫行為的描述，指的是課堂示範的設定，並不保證適用於每個版本或組態。

</details>

<a id="part-1-what-does-it-mean-to-engineer-agents-pdf-pages-9-18"></a>

## 第 1 部分：打造代理人是什麼意思？（PDF 第 9-18 頁）

### 框架把什麼抽象掉了？

課堂一開始用了一個類比：使用 PyTorch，而不是手寫反向傳播（[PDF 第 4-5 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=4)）。框架把反覆出現的工作包裝起來，讓開發者能專注在更高層次的問題。這種便利也隱藏了一些實作細節。課程在這裡的目標，是理解這些抽象，並對應回底層的系統設計，而不是把某個框架當成代理人的定義（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=6)）。

對初學者有用的問法是：**這個框架替我處理了哪些決策或機制，又有哪些仍是我的責任？** 後面各部分會分別就撰寫模型呼叫、建構代理人迴圈，以及讓長時間執行的工作保持可靠，來回答這個問題。

<a id="three-pillars-of-an-ai-system"></a>

### AI 系統的三大支柱

[三大支柱圖（PDF 第 10-12 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=10)把工程工作分成幾類：

| 支柱 | 投影片中的例子 | 開發者要問的問題 |
| --- | --- | --- |
| **資料** | 訓練範例、rollout、示範、人類回饋 | 有哪些範例或觀察可供學習與測試？ |
| **系統或模型** | 語言模型、複合工作流程或代理人系統 | 由哪些元件執行任務，又由誰控制順序？ |
| **評估與指標** | 通過率、完全相符、LLM 評審、成本、延遲 | 如何判斷系統有沒有效，成本又是多少？ |

因此，打造代理人不只是選模型或寫提示詞。開發者還要決定收集哪些資料、如何安排系統，以及衡量哪些結果。這些支柱會互相影響：改變工作流程，可能改變哪些執行紀錄有用；一項指標也可能揭露被流暢的最終答案掩蓋的失敗。課堂用這個架構說明課程其餘內容的位置（[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=13)）。

<a id="where-does-control-flow-live"></a>

### 控制流在哪裡？

[框架全景（PDF 第 14 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=14)依照由誰選擇下一步，把系統放在一道光譜上：

| 投影片上的位置 | 控制主要在哪裡 | 可以想像的例子 |
| --- | --- | --- |
| **模型** | 模型只是較大應用程式中的一個元件。 | 應用程式碼呼叫模型，並使用其輸出。 |
| **工作流程或複合 AI 系統** | 由程式邏輯編排模型呼叫與其他元件。 | 程式碼固定了檢索、檢查與產生回應的順序。 |
| **代理人** | 模型在迴圈中負起更多選擇下一個動作的責任。 | 觀察到工具結果之後，由它選擇是否行動、接著往哪裡行動。 |

這是一道關於**控制決策**的光譜，不是先進程度的排名。一個系統可以混用固定步驟與模型選擇的步驟。投影片把模型 API 放在左邊，DSPy 與 LangGraph 放在工作流程附近，程式開發代理人的 harness 放在右邊，作為全景中的例子；這些位置並不是各框架能力的硬性界限。關於課程中更完整的區分，請見[工作流程與代理人](../concepts/workflows-vs-agents.md)。

![控制流光譜：從「模型」（較大系統的一小部分），經過「工作流程或複合 AI 系統」（邏輯位於程式中），到「代理人」（控制流由模型負責）。每個位置下方列出範例框架。可靠性與可觀測性的橫帶貫穿整道光譜。](../resources/lecture-05/control-flow-spectrum.svg)

*重繪自 [PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=14)與 [PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=15)的框架全景，以框架名稱取代投影片中的標誌。第 15 頁加入了可靠性與可觀測性的橫帶。*

### 可靠性與可觀測性橫跨整體

[下一張全景投影片（PDF 第 15 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=15)在光譜上*橫向*加入可靠性與可觀測性。可靠性問的是，步驟失敗時，工作能否繼續執行或恢復。可觀測性問的是，我們能否透過執行紀錄、日誌與其他記錄檢視發生了什麼。即使框架讓模型呼叫更容易串接，這些問題也不會消失。課堂在編排與遙測的部分會再談到它們。

**課堂問答：可靠性與可觀測性是兩種不同的工具嗎？** 講者說這兩個類別會重疊，並把這種區分當成方便教學的分類。他的對比是：一種把失敗呈現出來，讓人可以診斷；另一種則自動處理失敗，讓執行得以繼續（[課堂錄影，8:13](https://youtu.be/q0Q-Hy8TTps?t=493)）。同一個產品可以兩者都做。這裡的自動恢復針對的是執行失敗，不應推論它能修正錯誤的模型判斷。

[回顧（PDF 第 18 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=18)把兩種觀點連在一起：框架支援控制流光譜上的不同位置，有些工具則專注於讓這些系統可靠且可觀測。[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=17)的採用範例說明外界對這些工具的興趣；其中的星星數與職缺只是當時的快照，並不證明某個框架就是特定系統的正確選擇。

**帶著走的重點：** 比較框架時，要問它們協助資料、系統、評估這個迴圈的哪一部分、把哪些控制決策寫了進去，以及你要如何觀察失敗並從中恢復。框架的選擇應依系統需求而定，它不能取代這些設計決策。

**學習檢核：** 假設收到警示之後，下一項檢查一律由程式碼選擇，模型則解釋檢查結果。控制流主要在哪裡？你會收集哪些資料來改善系統？又會衡量什麼來判斷它是否改善了？

<a id="part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51"></a>

## 第 2 部分：DSPy：signature、模組與最佳化器（PDF 第 19-51 頁）

第 1 部分問的是控制決策在哪裡。DSPy 讓開發者用可重用的元件表達語言模型程式。課堂的[三部分總覽（PDF 第 22 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=22)是一張有用的地圖：

| 元件 | 初學者可以這樣問 | 在課堂中的角色 |
| --- | --- | --- |
| **Signature** | 輸入什麼，又該輸出什麼？ | 為語言模型任務的輸入與輸出欄位命名並加以描述。 |
| **模組（Module）** | 該如何執行這個任務？ | 以某種策略執行 signature，並能用程式邏輯組合多次呼叫。 |
| **最佳化器（Optimizer）** | 程式如何根據範例改進？ | 使用訓練資料與指標來調整提示詞，或在某些設定下調整模型權重。 |

<a id="signatures-describe-the-task"></a>

### Signature：描述任務

最簡單的例子宣告 `message -> response`，再把這個 signature 傳給 `dspy.Predict`（[PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=25)）。這個字串告訴 DSPy 哪個欄位是輸入、哪個是輸出，預測器則提供執行方式。情緒分析的例子一開始要求 `message -> sentiment`，但輸出的大小寫不一致。加上型別的版本把標籤限制為 `positive`、`negative` 或 `neutral`，並加入數值型的信心欄位（[PDF 第 26-27 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=26)）。

更貼近實際的 `ExtractEvent` signature 以電子郵件為輸入，輸出則是可選的活動名稱、日期、開始時間與時間長度（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=28)）。比起簡短字串，類別更容易看清各欄位及其描述。**宣告的輸出型別或格式，是要努力符合的契約，並不代表萃取出的值正確，也不代表某個動作該執行。** 後面的行事曆例子會顯示這項區別很重要。

**課堂問答：實際上是什麼把 signature 變成提示詞，並強制其格式？** 講者介紹了 DSPy 的 *adapter*：它們把宣告的欄位格式化成給模型的指示，並解析與驗證回應。他後來澄清，從 signature 轉成提示詞的過程是確定性的程式碼，不是由另一個 LLM 創作提示詞（[課堂錄影，12:43](https://youtu.be/q0Q-Hy8TTps?t=763)；[課堂錄影，19:52](https://youtu.be/q0Q-Hy8TTps?t=1192)）。被問到模型不遵守時會怎樣，他描述了一條先用 chat adapter、再退回 JSON adapter 的路徑；如果輸出仍無法處理，就會報錯（[課堂錄影，15:18](https://youtu.be/q0Q-Hy8TTps?t=918)）。這並不保證會無限重試到正確為止，而解析成功也仍不能證明內容符合事實。

**課堂問答：如果電子郵件裡有兩個日期，模型怎麼知道要萃取哪一個？** `date` 這樣的欄位名稱及其型別，只提供有限的任務描述。講者建議在 signature 類別的 docstring 中加入欄位描述與任務指示，DSPy 會把它當成指示使用。如果在多個日期中如何選擇很重要，就必須寫明規則（[課堂錄影，17:03](https://youtu.be/q0Q-Hy8TTps?t=1023)）。他建議先說清楚必要的要求，再讓最佳化器潤飾措辭（[課堂錄影，18:37](https://youtu.be/q0Q-Hy8TTps?t=1117)）。仍然可以手寫提示詞：最佳化器是可選的，也可以從開發者提供的指示開始（[課堂錄影，40:00](https://youtu.be/q0Q-Hy8TTps?t=2400)）。

### 模組：選擇策略並組合呼叫

`dspy.Predict(ExtractEvent)` 與 `dspy.ChainOfThought(ExtractEvent)` 可以用不同的推論策略，達成相同的輸出契約（[PDF 第 28 與 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=28)）。Signature 回答任務*是什麼*，模組則決定*如何*嘗試。課堂接著定義第二個 signature，用來依活動名稱選擇 emoji（[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=31)）。

在 `UpdateCalendarFromEmail` 中，一個 Python 模組以確定性的控制流組合這兩次語言模型呼叫（[PDF 第 32-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=32)）：

1. 從電子郵件萃取活動細節。
2. 如果缺少必要欄位，就傳回沒有活動的結果。
3. 否則選擇一個 emoji、呼叫行事曆工具，並傳回結果。

這是一個*工作流程*：由 Python 決定順序與沒有活動時的分支，模型呼叫則填入特定欄位。投影片的行事曆畫面顯示工具呼叫的效果；光憑 signature，既不授權也不驗證這項副作用。正式環境的整合仍需要自己的數值檢查與權限政策。這些各自獨立的責任，請見[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

<a id="optimizers-need-data-and-a-metric"></a>

### 最佳化器需要資料與指標

示範準備了 50 封有標籤的電子郵件，打散之後，用 30 封訓練、20 封測試（[PDF 第 37-38 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=37)）。它的指標只有在預測的**日期、開始時間與時間長度**全部符合標準值時才給及格分數，同時也會傳回描述不符之處的回饋（[PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=39)）。活動名稱屬於萃取任務的一部分，但這項指標*不*檢查它。因此，在這項指標上拿滿分，並不能證明活動萃取完美無誤，也不能證明行事曆動作正確。

投影片先用 20 筆範例的測試集評分，未調整的小模型得到 55%。接著用 `dspy.GEPA` 編譯，過程中使用訓練集、指標，以及另外指定的反思模型。在同一個測試集上，顯示的分數升到 100%（[PDF 第 40-43 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=40)）。在這個示範中，[檢視的產物（PDF 第 44 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=44)是修訂後的指示，並未主張小模型的權重有所改變。這個結果說明，*針對指定的指標*進行最佳化，在這個例子上能做到什麼；20 個測試案例並不能證明它在所有電子郵件或下游動作上的一般表現。

**課堂問答：最佳化的成本是多少？示範為什麼這麼快就完成？** 講者說現場執行重用了快取的結果，沒有快取的最佳化會花更久。被問到 token 用量時，他明確表示不知道這次執行的確切數字，並說成本取決於最佳化預算（[課堂錄影，31:38](https://youtu.be/q0Q-Hy8TTps?t=1898)；[課堂錄影，32:28](https://youtu.be/q0Q-Hy8TTps?t=1948)）。後來他解釋，相同的模型呼叫可以重用磁碟快取中的回應，而沒有快取、重新執行時，不一定會產生相同的最佳化提示詞（[課堂錄影，33:50](https://youtu.be/q0Q-Hy8TTps?t=2030)）。因此，畫面上短短的執行時間，並不是實測的冷啟動延遲或 token 預算；重複取用快取，也不能證明重新呼叫模型時可以重現。

**課堂問答：提示詞最佳化會過度擬合嗎？** 會。講者說，即使最佳化的是指示而非權重，仍須遵守 train/dev/test 的劃分紀律。在這個示範中，最佳化使用訓練用的電子郵件，報告的 100% 則來自保留的測試郵件。他也指出，最後得到的提示詞沒有包含範例，不過其他 DSPy 最佳化器可以最佳化放在上下文中的示範（[課堂錄影，33:04](https://youtu.be/q0Q-Hy8TTps?t=1984)）。這個小例子在保留資料上的結果，並不表示可以省略對更廣泛輸入的測試。

**課堂問答：如果最佳化器寫出奇怪的提示詞怎麼辦？** 講者回憶一個較早的數學最佳化例子，產生了精心編造的虛構角色。他把這當成軼事，接著強調資料與指標是否抓住了預期任務：不尋常的提示詞可能在有意義的評估中得到好成績，而薄弱或可鑽漏洞的評估則可能獎勵錯誤的行為（[課堂錄影，34:21](https://youtu.be/q0Q-Hy8TTps?t=2061)）。光憑提示詞好不好讀，不能證明品質；在不充分的指標上拿高分，同樣不能。

### 代理人模組是實現 signature 的另一種方式

課堂最後介紹 `dspy.ReAct` 與 `dspy.RLM`。前者接收任務契約與工具，處理行事曆請求；後者逐步處理很長的收件匣來回答問題（[PDF 第 45-50 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=45)）。[總結（PDF 第 51 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=51)把它們與 `Predict`、`ChainOfThought` 及其他模組歸在一起。重點是，signature 可以由簡單的預測、多次呼叫的程式，或會使用工具的代理人來實現；選用的模組會改變控制行為與成本。

[![Recursive Language Model 把長提示詞當成環境，用程式碼檢視它，並把子任務委派給遞迴的模型呼叫](../resources/lecture-05/rlm-figure-2.png)](../resources/lecture-05/rlm-figure-2.png)

*圖 2，取自 Alex L. Zhang et al. 的 [Recursive Language Models](https://arxiv.org/abs/2512.24601)，也出現在[第 50 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=50)。由論文裁切而來；[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。*

**課堂問答：RLM 會把整個收件匣讀進模型上下文嗎？** 講者澄清，收件匣是程式碼執行環境中的一個變數。模型可以寫程式碼檢視該變數，例如搜尋建築物名稱，而不必在 token 上下文中直接收到每封郵件（[課堂錄影，39:14](https://youtu.be/q0Q-Hy8TTps?t=2354)）。課堂示範只有 50 封郵件，規模很小，本身並不能證明超出一般上下文視窗時的表現；重點在於與輸入互動的介面不同（[課堂錄影，38:00](https://youtu.be/q0Q-Hy8TTps?t=2280)）。他提到的搜尋操作，是說明模型可能怎麼做，不是這次執行經查證的執行紀錄。

**帶著走的重點：** DSPy 把任務契約、執行策略與最佳化目標分開。它可以協助組合或調整語言模型程式，但資料、指標、動作驗證與核准邊界仍由開發者負責。可重用的概念請見[LM 程式與指標導向的最佳化](../concepts/lm-programs-and-optimization.md)。

**學習檢核：** 如果行事曆萃取器的日期、開始時間與時間長度全部正確，卻捏造活動名稱，投影片的指標會報告什麼？在用這項指標最佳化會寫入行事曆的工作流程之前，你會改變什麼？

<a id="part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77"></a>

## 第 3 部分：LangGraph：狀態、節點與邊（PDF 第 52-77 頁）

DSPy 透過 signature 與模組描述模型任務。LangGraph 則提供另一種方式，讓開發者表達模型呼叫周圍的*控制流*：用一張圖，其中的步驟會讀取並更新共享狀態。[逐步展開的圖（PDF 第 53-58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=53)一次介紹一個元件：

| 元件 | 給初學者的想像 | 在圖中的角色 |
| --- | --- | --- |
| **狀態（State）** | 共用的工作區 | 攜帶後續步驟需要的值，例如輸入的電子郵件與萃取出的細節。 |
| **節點（Node）** | 工作流程中的一個步驟 | 讀取目前狀態、執行工作，並傳回它改變的欄位。 |
| **邊（Edge）** | 步驟之間的路徑 | 決定接下來執行哪個節點；條件邊可以依狀態分支。 |
| **開始／結束（Start / End）** | 入口與出口 | 標示執行從哪裡開始、路徑在哪裡結束。 |

圖中把狀態稱為由圖修改的共享物件。在備用程式碼中，節點傳回的是*部分更新*，例如 `{"details": ...}`；不必每次都建構全新的狀態（[PDF 第 62-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=62)）。第一張圖刻意做得很小：`START -> extract -> END`。它的狀態存放電子郵件與萃取出的活動細節。`extract` 節點呼叫一個設定為輸出結構化 `ExtractEvent` 的模型，編譯後的圖則同時傳回原始郵件與新的細節（[PDF 第 61-65 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=61)）。與 DSPy 的例子一樣，結構化結果讓下游程式碼有具名欄位可用，但並不證明那些值是正確的。

**課堂問答：圖要由誰定義？不同節點可以用不同模型嗎？** 講者區分了使用 LangGraph 的開發者，與使用最終應用程式的人。圖由開發者定義；終端使用者只提供輸入，不編輯節點或邊（[課堂錄影，47:07](https://youtu.be/q0Q-Hy8TTps?t=2827)）。在後來的對話中，他確認不同節點可以使用不同模型，因為節點裡的工作就是開發者提供的程式碼（[課堂錄影，53:41](https://youtu.be/q0Q-Hy8TTps?t=3221)）。圖負責組織這些工作，並不會自動選擇圖的結構，也不會自動為每個節點選擇模型。

<a id="a-conditional-calendar-workflow"></a>

### 帶條件的行事曆工作流程

投影片在那張圖上加入 `pick_emoji` 與 `add_to_calendar` 節點（[PDF 第 66-70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=66)）。萃取之後，一個 Python 路由函式會檢查活動是否有名稱、日期與開始時間。路徑如下：

```text
START -> extract -> 缺少必要欄位？ -> END
                 -> 欄位齊全？ -> pick_emoji -> add_to_calendar -> END
```

第一條路徑會停止，不寫入行事曆活動。第二條請模型選擇 emoji，再呼叫行事曆工具。[兩次執行（PDF 第 71 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=71)顯示，一個預約走第二條路徑，一封與活動無關的郵件走第一條。沒有活動的結果不含 `status` 欄位，因為那條分支從未寫入它；呼叫端必須處理兩種可能的輸出形狀。[PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=72)的行事曆畫面則顯示活動路徑的副作用。

**下一步由誰選擇？** 在這張圖中，萃取之後是否繼續由 Python 決定。模型提供細節與 emoji，但不選擇路徑。這是用 LangGraph 建構的工作流程，不會因為用了圖函式庫就自動變成代理人。路由會檢查欄位是否存在；欄位的*值*是否正確，以及是否允許寫入行事曆，仍是另外的問題。

<a id="an-agent-loop-uses-a-different-edge-decision"></a>

### 代理人迴圈的邊由另一種方式決定

[代理人圖（PDF 第 58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)使用可以包含訊息歷史的狀態，加上 LLM 節點與工具節點之間的迴圈。每個模型步驟之後，系統不是執行模型要求的工具呼叫、把觀察傳回模型，就是結束。這裡由模型的輸出協助決定走哪條路。這就是[第 1 部分](#where-does-control-flow-live)與[工作流程與代理人](../concepts/workflows-vs-agents.md)介紹的控制流區別。

![共享狀態下的兩張 LangGraph 圖。左側是行事曆工作流程：START、extract，接著在缺少欄位時直接到 END，否則經過 pick_emoji、add_to_calendar 再到 END；分支由 Python 的路由函式選擇。右側是代理人迴圈：START，接著 LLM 節點要不是把工具呼叫送到工具節點並收到觀察，就是走到 END；路徑由模型輸出選擇。](../resources/lecture-05/langgraph-workflow-vs-agent.svg)

*重繪自 [PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=70)的行事曆圖與 [PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)的代理人概要。*

備用示範使用從 `langchain.agents` 匯入的 `create_agent`，建立一個預先組好、會使用工具的行事曆代理人（[PDF 第 73-75 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=73)）。這與前面的行事曆工作流程手動把每個節點加進 `StateGraph` 不同。這個例子展示的是預建代理人*做了什麼*，並不表示每張圖都必須使用那個輔助函式，也不表示模型可以不經驗證或核准就執行所有可用動作。投影片的程式片段記錄的是課堂範例；函式庫的介面可能會改變。

**實務延伸：** [Gemini LangGraph 研究迴圈的實務筆記](../field-notes/gemini-langgraph-research-agent.md)追蹤一張開源的圖：由模型判斷證據是否充足，由程式碼定義搜尋迴圈及其最大迭代次數。這是實作研究，不是課堂投影片中的例子。

<a id="recap-dspy-langgraph-and-langchain"></a>

### 回顧：DSPy、LangGraph 與 LangChain

[回顧（PDF 第 77 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=77)對照了 DSPy 與 LangGraph 的主要抽象：DSPy 強調 signature、模組，以及針對指標的最佳化；LangGraph 強調狀態、節點與邊。兩者都能用程式邏輯組合模型呼叫。兩者都不會替開發者選好控制邊界或評估目標。

**課堂問答：應該依結構化輸出的一致性來決定用哪一個嗎？** 有人問，大型資料處理任務需要一致的輸出時，該用哪個框架。講者說兩者都支援結構化格式。他認為，考慮 LangGraph 的理由是編排需求，並建議在提示詞最佳化有用時，把 DSPy 呼叫放進圖的節點裡（[課堂錄影，52:37](https://youtu.be/q0Q-Hy8TTps?t=3157)）。這是關於兩者側重點不同的建議，不是經過量測的擴展能力比較，也不要求把兩個函式庫結合使用。

**實務延伸：** 以下的餐廳比喻複習 DSPy 與 LangGraph，並加入 LangChain 作為背景。這是對課堂的補充，投影片中並沒有。

| 框架 | 餐廳比喻 | 在 AI 系統中 |
| --- | --- | --- |
| **[LangChain](https://docs.langchain.com/oss/python/langchain/overview)** | 為廚房配備器具與標準用法，包括一套現成的接單流程。 | 連接模型與工具，並用預建的模型與工具迴圈組裝代理人。 |
| **[DSPy](https://dspy.ai/)** | 撰寫可重用的食譜，再依試吃分數測試並改進。 | 透過輸入／輸出 signature 定義模型任務，用模組實作，並可選擇依指標最佳化其指示或範例。 |
| **[LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)** | 協調一張訂單在廚房中的流程，追蹤進度並在各工作站之間傳遞。 | 定義步驟與路徑、攜帶共享狀態，並協調執行，包括分支、迴圈與暫停。 |

**界線會重疊。** LangChain 與 DSPy 都支援模型呼叫、結構化輸出，以及會使用工具的代理人。LangChain 的預建代理人在 LangGraph 上執行，而 LangGraph 也可以不搭配 LangChain 直接使用。這個比喻描述的是側重點，不是互斥的功能劃分。

以行事曆為例，一個 LangGraph 工作流程可以呼叫 DSPy 模組萃取活動細節、驗證細節、暫停等待核准，再用 LangChain 工具建立活動。這說明它們可以如何搭配，並不是課堂示範過的整合實作；三者全用也不是必要條件。

**帶著走的重點：** 圖讓狀態與路由變得明確。檢視每個分支，看是由誰選擇、寫入哪些欄位、可能觸發什麼副作用，以及如何檢查這些效果。固定的圖可以實作工作流程，模型與工具的迴圈則可以實作代理人。

**學習檢核：** 在行事曆圖中，如果缺少開始時間，萃取之後會發生什麼？如果萃取出的開始時間存在但錯誤，條件邊會抓到這個錯誤嗎？預建代理人是否呼叫行事曆工具，由誰決定？

<a id="part-4-open-source-agent-harnesses-pdf-pages-78-89"></a>

## 第 4 部分：開源代理人 harness（PDF 第 78-89 頁）

[harness 圖（PDF 第 80 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)回到第 1 講的代理人迴圈：模型觀察環境，可以使用工具與記憶，並產生動作。*harness*（代理人執行框架）是讓這個迴圈運作的周邊軟體。它決定有哪些工具可用、模型看到哪些歷史、命令如何執行，以及何時繼續或停止。[設計問題（PDF 第 81 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=81)涉及工具、記憶、上下文管理與執行；取捨則包括任務成功、成本、延遲與使用者控制。

<a id="four-different-design-choices"></a>

### 四種不同的設計選擇

以下是**課堂投影片所描述**的快照，不是目前功能的比較，也不是這些專案的排名。

| Harness | 課堂強調的選擇 | 需要考慮的影響 |
| --- | --- | --- |
| [Mini SWE-Agent（PDF 第 82 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=82) | 單一 bash 工具、線性訊息歷史，每個動作使用獨立的子行程。 | 迴圈小而容易檢視；shell 工作階段的狀態不會在命令之間延續。 |
| [OpenHands（PDF 第 83 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=83) | 每個步驟都存成事件，訊息由事件重建。持續存在的 tmux 終端機保留 shell 狀態；重複出現相同的動作／結果組合時會觸發停止。 | 持續性的執行有助於多命令任務，事件日誌與重複偵測器則支援檢視與停止。 |
| [Pi Agent（PDF 第 84 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=84) | 四個工具（讀取、寫入、編輯、bash）、簡短的系統提示詞，以及樹狀歷史，可從先前訊息分支。投影片說它沒有內建權限系統、計畫模式或子代理人工具。 | 小巧的工具介面與可分支的歷史讓介面保持簡單；存取控制必須來自啟動它的方式。 |
| [OpenClaw（PDF 第 85 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=85) | 長期執行的 Gateway、排程的 heartbeat 回合、以 Markdown 檔注入身分與記憶，以及背景的記憶整合工作。 | 持續執行的助理，需要明確選擇何時醒來、何時保持安靜，以及保留什麼。 |

這些例子都能把 LLM 放進迴圈，做法卻不同。例如，持續存在的 shell 會讓 `cd` 或環境變數影響後續命令，獨立的子行程則不保留這種 shell 狀態。同樣地，線性訊息清單、事件日誌與可分支的歷史，提供了不同方式來重建或回顧發生過的事。這些是*系統行為*，不是模型權重的性質。

<a id="the-harness-can-change-the-result"></a>

### Harness 可能改變結果

[Terminal-Bench 2 圖表（PDF 第 86 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=86)在投影片中註明出自 [Arena 的 harness 比較](https://arena.ai/blog/coding-agents-harness-tax)，比較數個 Claude 模型在 Pi、Codex 與 Claude Code 中的表現。同一個模型在不同 harness 中，圖示的成功率與每次 rollout 的成本都不同。例如，Claude Fable 5 在這三個 harness 中的成功率分別為 71.1%、72.2% 與 75.6%，成本也不同。排序並非對每個模型都一樣：Claude Opus 4.8 那一列顯示 Pi 與 Codex 同為 72.2%，Claude Code 則為 68.9%。這應解讀為「*模型加上 harness* 會影響所量測任務」的證據，而不是找出普遍的贏家，也不是對其他工作負載的預測。

### Harness 本身也可以是最佳化目標

[meta-harness 迴圈（PDF 第 87 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=87)出自 [Meta-Harness 論文](https://arxiv.org/pdf/2603.28052)：它提出 harness 程式碼，搭配模型在任務上評估，並儲存程式碼、執行紀錄與分數，供下一次提案使用。[下一張投影片（PDF 第 88 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=88)報告該論文在文字分類與 TerminalBench-2 實驗中的改善。有用的概念比那些特定分數更廣：工具介面、提示詞、歷史處理與執行政策，都是可以測試的設計變數。改過的 harness，仍然需要在你真正關心的任務與限制下評估。

[![Meta-Harness 迴圈提出 harness 程式碼，用 LLM 在任務上評估該 harness，並儲存程式碼與執行紀錄供下一次提案使用](../resources/lecture-05/meta-harness-figure-2.png)](../resources/lecture-05/meta-harness-figure-2.png)

*圖 2，取自 Yoonho Lee et al. 的 [Meta-Harness](https://arxiv.org/abs/2603.28052)，也出現在[第 87 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=87)。由論文裁切而來；[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。*

**口頭說明的比較注意事項：** 講者提醒，針對特定基準測試最佳化一個 harness，再拿它與通用的程式開發 harness 比較，可能並不對等。這些系統的設計與最佳化範圍本來就不同（[課堂錄影，1:00:28](https://youtu.be/q0Q-Hy8TTps?t=3628)）。他的重點是限制結果可以推廣到多大範圍，並未證明有人把測試範例拿來訓練。針對特定任務的改善，就應該當成特定任務的改善來評估，而不是說成普遍優於通用助理。

**帶著走的重點：** 比較 harness 時，要看工具介面、狀態與歷史、執行環境、停止規則與權限邊界。把這些選擇與模型選擇一起評估，並用你自己任務的成功率、成本、延遲與使用者控制來衡量。比較檢查清單請見[代理人 harness 設計](../concepts/agent-harness-design.md)。

**學習檢核：** 如果同一個模型在某個程式開發 harness 中成功，在另一個卻反覆失敗，在換模型之前，你會檢視工具存取、shell 持續性、歷史或停止行為上的哪些差異？

<a id="part-5-orchestration-and-telemetry-pdf-pages-90-122"></a>

## 第 5 部分：編排與遙測（PDF 第 90-122 頁）

[課堂的動機（PDF 第 92-93 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=92)是，執行時間越長的代理人，越需要可靠的基礎設施，以及能幫助人們除錯的紀錄。這裡有兩項相關但不同的考量：

| 考量 | 回答的問題 | 本節的例子 |
| --- | --- | --- |
| **編排與持久性** | 多步驟的執行在失敗或等待之後能否繼續？ | 持久保存的工作流程歷史、活動重試、持久化計時器。 |
| **遙測與可觀測性** | 我們能否看到執行了什麼、花了多久、在哪裡失敗？ | 執行時間軸、模型呼叫的輸入與輸出、延遲與成本檢視。 |

**口頭澄清圖表：任務時長軸上是誰的時間？** 講者特別說明，用來說明動機的圖表量測的是**人類的任務時間**，不是代理人實際執行了多久（[課堂錄影，1:02:26](https://youtu.be/q0Q-Hy8TTps?t=3746)）。它描述的是人類做這項工作所需的時間，不該解讀為模型實際經過時間的量測。課堂用這個趨勢說明，越來越艱難的任務需要可靠的基礎設施，並不是在提供代理人執行時間的估計。

<a id="temporal-keep-progress-outside-a-single-process"></a>

### Temporal：把進度放在單一行程之外

[Temporal 執行圖（PDF 第 95-98 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)把**活動**（activity）與**工作流程**（workflow）分開：前者是可能失敗的工作單位，後者把活動串起來。Worker 執行工作流程與活動的任務。伺服器保存任務佇列與執行歷史，所以執行進度不只存在某個 worker 的記憶體裡。以行事曆的例子來說，可以想成：

```text
電子郵件 -> 萃取活動 -> [沒有活動：結束]
                     -> 選擇 emoji -> 加入行事曆 -> 結束
```

![Temporal 的執行模型。用戶端這一側，工作流程連接可能失敗的活動（萃取、emoji、行事曆），由活動 worker 與工作流程 worker 執行。伺服器這一側，任務佇列包含活動佇列與工作流程佇列，執行歷史與狀態則保存在儲存空間中。](../resources/lecture-05/temporal-execution-model.svg)

*重繪自 [PDF 第 98 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=98)的執行圖。投影片中的活動沒有標籤；這裡的標籤依照行事曆的例子。*

[備用示範（PDF 第 101-104 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)把先前的 DSPy 萃取與 emoji 模組重用為活動，並把相同的條件序列放進 Temporal 工作流程。工作流程設定一分鐘的活動逾時，以及最多嘗試五次的重試政策。Worker 在任務佇列上註冊工作流程與活動；用戶端啟動兩次執行，一次加入活動，一次沒有找到活動。這仍是第 2-3 部分中固定的行事曆**工作流程**。Temporal 在外圍加上持久化執行，並不會讓模型來選擇下一個節點。

**為什麼工作流程程式碼要保持確定性？** Worker 恢復執行時，Temporal 可能會依記錄的歷史重播工作流程。重播時，工作流程應該做出相同的排程決策；模型呼叫、外部 API 呼叫與其他不可預測的 I/O 應放在活動中。重播期間，已完成活動的結果會取自歷史，而不是只為了重建工作流程狀態就重新執行那些活動。[Temporal 的工作流程文件](https://docs.temporal.io/workflow-definition)解釋了這項限制；課堂程式碼的註解也在 [PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)特別提到。

<a id="retries-and-waits-solve-different-failures"></a>

### 重試與等待解決的是不同的失敗

[不穩定活動的示範（PDF 第 107-111 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)讓選擇 emoji 失敗兩次，第三次嘗試才成功。成功之後，才加入行事曆活動。這個例子說明，可以重試失敗的*活動*，而不必從頭重跑整個工作流程。重試政策有助於處理暫時性失敗，但不會讓錯誤的模型解讀變正確。對於 `add_to_calendar` 這類外部寫入，逾時或確認訊息遺失，可能讓呼叫端無法確定副作用是否已經發生。這類活動要設計成冪等（idempotent），或使用外部的去重鍵，讓重試不會產生多餘的重複。這是重試帶來的工程含意，不是投影片中小型行事曆實作所做的保證；請見 [Temporal 的冪等性指引](https://docs.temporal.io/glossary#idempotency)。

[計時器示範（PDF 第 113-117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)啟動一個提醒工作流程，它先執行子層的行事曆工作流程，再於 `workflow.sleep` 等待。等待期間 worker 被停掉，工作流程仍處於執行中。Worker 回來後，提醒便完成，先前的模型步驟不會只為了恢復工作流程而再次呼叫。這就是持久化等待的價值：行程不必在整段延遲期間一直存活。

![兩條時間軸。上方：extract_event 成功，select_emoji 失敗兩次、第三次嘗試成功，接著執行 add_to_calendar。下方：工作流程執行行事曆步驟，接著在仍屬執行中的狀態下休眠；worker 在休眠期間停止又回來，最後工作流程完成。](../resources/lecture-05/temporal-retries-and-timers.svg)

*為本導讀繪製，依據不穩定活動的示範（[PDF 第 107-111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）與計時器示範（[PDF 第 113-117 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)）。長條的長度未依比例。*

<a id="what-telemetry-shows"></a>

### 遙測能看到什麼

Temporal 的[執行時間軸（PDF 第 106、111 與 117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=106)讓活動順序、重試次數與等待一目了然。課堂也展示了 [MLflow（PDF 第 119 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=119)，用來看模型呼叫的輸入與輸出；[LangSmith（PDF 第 120 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=120)，用來看各次執行、延遲與回饋篩選；以及 [Langfuse（PDF 第 121 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=121)，用來看用量、成本、執行紀錄與分數。這些是檢視方式的例子，並不要求三種工具全都採用。執行紀錄說明*發生了什麼*；所得的建議或動作*好不好*，仍須由評估來判斷。無人看管的工作如何可能回報成功，卻沒有產出任何有用的東西，請見[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#telemetry-is-not-evaluation)。

**帶著走的重點：** 課堂的回顧把兩者並列：編排「讓代理人保持可靠」，可觀測性「讓除錯與監控得以進行」（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=122)）。持久化編排在重試與長時間等待中保護進度。遙測則讓你檢視呼叫、時間、狀態與失敗。兩者都不能取代領域專屬的驗證、對重複副作用的安全處理、人工核准，或對答案品質的評估。重播與重試的區別，請見[持久化執行與重試](../concepts/durable-execution-and-retries.md)。

**學習檢核：** 某個行事曆活動剛寫入活動就逾時。重試可能造成什麼？你會如何避免重複？另外，如果 worker 在提醒等待期間停止，是什麼讓執行在 worker 回來後得以繼續？

<a id="part-6-best-practices-and-challenges-pdf-pages-123-132"></a>

## 第 6 部分：最佳實務與挑戰（PDF 第 123-132 頁）

課堂以一個工程循環作結：**建構 -> 執行 -> 評估 -> 改進**，然後重複（[PDF 第 130 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=130)）。重點是，讓觀察到的失敗與任務結果，成為下一次設計變更的理由，而不是假定更複雜的框架就會有幫助。

<a id="start-with-the-simplest-control-flow-that-fits"></a>

### 從符合需求的最簡單控制流開始

[保持簡單的投影片（PDF 第 124 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=124)重溫第 1 部分中從模型到工作流程再到代理人的光譜。如果程式碼已經知道順序，工作流程可能就夠了。當模型確實需要選擇動作時，開發者仍要決定它可以使用哪些工具。資料充足時，端到端的模型最佳化是另一條可能的路。這些是要依任務測試的替代方案，不是每個系統都必須經歷的階段。

<a id="make-failures-visible-and-recoverable"></a>

### 讓失敗看得見、也能恢復

[談失敗的投影片（PDF 第 125 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=125)主張要記錄模型呼叫、工具呼叫、狀態改變與錯誤的執行紀錄，另外還要有逾時、重試上限、執行預算、日誌與系統監控。執行紀錄有助於找出失敗的位置：是模型選錯工具、工具失敗、狀態意外改變，還是最終答案誤讀了正確的證據？恢復需要自己的政策；把錯誤呈現給代理人，有時可以促成重試，但如果重複執行不安全的動作，卻沒有上限或防止重複的保護，情況可能更糟。[Shepherd 圖（PDF 第 126 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=126)呈現一個後設代理人，觀察代理人的執行，並可能將它還原或分叉。這是一個介入方式的研究例子，並不要求每個工作流程都加入第二個代理人。

<a id="evaluate-the-task-you-actually-have"></a>

### 評估你實際要做的任務

[談評估的投影片（PDF 第 127-128 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=127)強調有代表性的任務、邊界案例、失敗，以及準確率、成本與延遲等指標。研究通用的程式開發代理人或 harness 時，標準的程式開發基準測試很有用；但對於維運警示工作流程，它可能說明不了什麼。請依照你的系統要面對的決策與後果，建立領域專屬的評估。即使在範圍狹窄的指標上得到高分，指標之外的東西仍然沒有量測到，[第 2 部分](#optimizers-need-data-and-a-metric)的 DSPy 行事曆例子就是如此。任務會重試、等待或執行數小時時，該記錄哪些量測，請見[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。

<a id="understand-the-abstractions-you-adopt"></a>

### 理解你採用的抽象

[談限制的投影片（PDF 第 129 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=129)提醒，框架可能隱藏系統細節，並增加相依套件。執行失敗時，請檢視實際提供給模型的提示詞或狀態、工具的輸入與輸出、路由、重試，以及核准邊界。只知道框架的名稱，不足以診斷行為。[回顧（PDF 第 130 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=130)把這一點與其他原則結合：複雜度要有理由、設計時就考慮恢復，並用證據評估品質、成本與延遲。

**帶著走的重點：** 選擇符合任務的控制結構，讓每個有重大後果的步驟都可檢視、可恢復，並用有代表性的領域案例評估。先改善量測到的失敗，再考慮增加另一層抽象。

**學習檢核：** 某個警示工作流程使用了正確的查詢與有效的動作參數，卻提出一項證據並不支持、但語氣很有把握的建議。你會檢視哪份執行紀錄？缺少哪項評估檢查？光換一個框架，能解決問題嗎？

<a id="practical-connection-a-langgraph-alert-workflow"></a>
<a id="practical-connection-the-alert-investigation-harness"></a>
<a id="practical-connection-the-alert-workflow"></a>

*原本指向本筆記中警示工作流程各節的連結，會連到這裡。案例本身在[警示調查的實務筆記](../field-notes/alert-investigation.md)。*

## 實務連結

**實務延伸：** 這些案例取自第一手的維運經驗，以及一位貢獻者在合成評估中對提示詞所做的對照改動。

| 課程概念 | 案例與證據 | 帶進你自己系統的問題 |
| --- | --- | --- |
| 讓失敗看得見，包括缺少證據的情況。 | [無聲的資料補充失敗](../field-notes/silent-failures-in-a-bug-fixing-pipeline.md)：一起未公開的權限事故傳回空的上下文，而周邊管線仍繼續執行。 | 哪個訊號能區分「正常但查無資料」與「證據無法讀取」？ |
| 遙測與評估回答不同的問題。 | [測試非確定性的代理人](../field-notes/testing-non-deterministic-agents.md)：一份正式環境的記述，記錄了呼叫／執行紀錄的評分器，以及仍然存在的最終狀態驗證缺口。 | 有效的呼叫與有依據的敘述，是否仍可能描述對錯誤帳號執行的動作？ |
| 為遵循程度評分之前，先檢查任務的各項指示能否同時滿足。 | [評估中的指示衝突](../field-notes/instruction-conflict-in-evaluation.md)報告一項合成的委派測試：縮小其中一項衝突指示的範圍後，執行器觀察到的行為就改變了。在同一個技能版本上，部分失敗仍然存在。 | 你會改變哪一項指示並重跑，以區分是任務本身衝突，還是沒有遵循技能？ |
| 更換 harness，也會考驗它周圍的系統。 | [更換代理人 harness 與模型](../field-notes/agent-owns-one-step-parser-pipeline.md#changing-the-agent-harness-and-model-as-an-unplanned-stress-test)：一條撰寫解析器的管線從 Claude Code 換到 Pi，模型也不同；三天內四次失敗，暴露出周邊管線的相依關係，包括一個只寫在技能文件、沒有寫在提示詞裡的外掛註冊步驟，以及一個會丟掉平行工具呼叫引數的閘道錯誤；harness 與模型是同時更換的。 | 如果 harness 或模型明天就換掉，你的管線中哪些假設會失效？ |

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture05.pdf
