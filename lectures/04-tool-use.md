# 第 4 講：工具使用

**課程教材：** [第 4 講投影片][lecture-slides] | [課堂錄影](https://youtu.be/s0S38lz6O7M) | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：代理人迴圈](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)和[第 3 講第 1 部分：為什麼需要 RAG](03-rag-and-agents.md#part-1-why-rag-and-how-the-pipeline-works-slides-9-22)，因為本講從 RAG 的不足之處接著談。

本筆記分成五個部分：工具為什麼有幫助、模型如何學會呼叫工具、工具使用如何擴大規模、標準介面，以及評估。

<details>
<summary>本頁如何引用資料來源</summary>

以下投影片連結使用 PDF 頁碼。

口頭說明和課堂問答會附上時間戳記連結，例如「課堂錄影 28:36」。這些補充內容是根據影片的自動字幕改寫，字幕可能有辨識錯誤。每個連結都從相關說明附近開始播放，請從那裡往下看，以掌握前後脈絡。實務延伸仍會另外標示。

</details>

## 第 1 部分：從 RAG 到工具（PDF 第 4-20 頁）

<a id="what-rag-still-cannot-guarantee"></a>

### RAG 仍然無法保證什麼

第 3 講說明了如何檢索證據，並用在答案裡。第 4 講一開始，把剩下的問題歸到 RAG 系統可能失敗的三個地方（[PDF 第 4 和 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)）：

| 問題出在哪裡 | 投影片中的例子 | 該問的問題 |
| --- | --- | --- |
| **檢索** | 漏掉需要的段落、索引過期，或搜尋結果露出使用者不該存取的資料。 | 正確、最新、獲准使用的證據，有沒有送到讀取端？ |
| **閱讀** | 相關事實埋在很長的上下文裡、附近不相關的文字讓模型分心，或來源互相矛盾。 | 模型有沒有正確使用證據？ |
| **迴圈** | 早期的錯誤影響後面的選擇、系統缺少停止規則，或檢索到的文字試圖改變系統的行為。 | 系統知不知道何時該繼續、停止，或拒絕來源中的指示？ |

增加文件並不能同時解決這三類問題。投影片中的三個實驗說明了原因。

**位置實驗（[PDF 第 5-6 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=5)）**

- **設定：** 其中一個段落含有答案，其餘是相關的干擾段落。每題提供 10、20 或 30 個段落（約 2K、4K 或 6K token），並把含答案的段落移到不同位置（第 6 頁的 x 軸）。
- **問題：** 在確定答案就在上下文裡的情況下，它的位置和周圍的干擾內容，會不會影響模型能否使用它？
- **結果：** 圖中的曲線可以用兩條基準線來對照：沒有文件時（closed-book），最好的模型 GPT-3.5-Turbo 得分約 56%；只提供含答案的段落時（oracle），約為 88.5%。加入干擾段落後，含答案的段落靠近上下文開頭或結尾時準確率最高，位在中間時則下降。在 20 份和 30 份文件的設定中，GPT-3.5-Turbo 在最差位置的得分低於 closed-book 基準線。長上下文版本的模型，表現和標準版本幾乎相同（[Liu et al., 2023](https://arxiv.org/abs/2307.03172)）。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的對應問題（實務延伸）：** 讀取端：Lost in the middle（中間內容遺失）、Distraction（分心）。

**檢索數量實驗（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=7)）**

- **設定：** 檢索器（Contriever）為每題回傳前 *k* 個段落，*k* 從 5 到 50（x 軸）。黃線是檢索器的召回率，其他線是各模型的答題準確率。
- **問題：** 如果系統檢索更多段落，答題準確率會持續提升嗎？
- **結果：** 隨著 *k* 增加，檢索器的召回率持續上升，但圖中模型的答題表現大約在 10-20 個段落後就趨於平緩；論文回報，超過 20 個段落只多出約 1-1.5%（[Liu et al., 2023](https://arxiv.org/abs/2307.03172)）。這些是特定實驗設定下的結果，不是該檢索多少份文件的通用規則。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的對應問題（實務延伸）：** 檢索端：Recall ceiling（召回上限）；讀取端：Lost in the middle、Distraction。

**引用研究（[PDF 第 8-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=8)）**

- **設定：** 四個生成式搜尋引擎（Bing Chat、NeevaAI、perplexity.ai、YouChat）回答相同的查詢，再由人評定回應（[Liu, Zhang, and Liang, 2023](https://arxiv.org/abs/2304.09848)）。
- **問題：** RAG 的答案可以引用來源，但引用本身也是模型生成的。這些引用有多常真正支持答案？
- **結果：** YouChat 在感知有用程度（5 分中得 4.62）和流暢度（4.59）的評分最高，但它生成的句子只有 11.1% 得到引用的完整支持（引用召回率），而它的引用有 63.6% 支持對應的句子（引用精確率）。答案可以看起來流暢又有用，生成的引用卻不一定能支持它。請同時檢查：引用的來源是否存在，以及引用的段落是否支持那項具體的說法。
- **相關概念：** [檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)。
- **補充閱讀（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=10)）：** 同樣的問題也出現在學術發表中。[GPTZero](https://gptzero.me/news/neurips/) 回報，NeurIPS 2025 錄取的論文中至少有 100 則幻覺引用。[ICLR 2026](https://blog.iclr.cc/2026/03/31/a-retrospective-on-the-iclr-2026-review-process/) 用書目資料庫和網路搜尋檢查投稿的參考文獻；由於自動檢查產生許多偽陽性，被標記的論文至少由三個人審查，經確認含有幻覺參考文獻的論文則直接退稿（desk reject）。

**大海撈針測試（needle-in-a-haystack，[PDF 第 11-12 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=11)）**

- **設定：** 把一項事實放在文件的不同深度（y 軸），上下文長度則從 1K-200K token（Claude 2.1）和 1K-128K（GPT-4）變化（x 軸）。綠色格子表示模型有取回該事實。
- **問題：** 如果事實放得進上下文視窗，模型就能找到並使用它嗎？
- **結果：** Claude 2.1 的準確率隨上下文變長而下降。GPT-4 則是在上下文很長，且事實放在文件 10-50% 的位置時開始變差。把事實放進上下文視窗，並不保證模型會使用它。
- **實務延伸：** Anthropic 後來回報，Claude 2.1 的失誤有一部分是因為它不願意根據格格不入的句子作答，並把原因追溯到避免無依據回答的訓練。在模型回應的開頭加上一句話，準確率就從 27% 提高到 98%（[Anthropic](https://claude.com/resources/articles/claude-2-1-prompting)）。
- **[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=4)的對應問題（實務延伸）：** 讀取端：Lost in the middle。

**課堂問答：為什麼位置會影響答案？** 有人想知道直觀的解釋，講者提到模型不容易處理長距離的相依關係，也觀察得到位置偏誤，並以人類的近因偏誤作類比（[課堂錄影 14:56](https://youtu.be/s0S38lz6O7M?t=896)）。這些是可能的解釋，並未證明每個模型行為的因果關係。在接下來的問答中，她仍然建議用檢索取得外部知識，同時針對任務做消融實驗，並檢查位置效應和不安全的檢索內容（[課堂錄影 16:13](https://youtu.be/s0S38lz6O7M?t=973)）。這些失敗例子是要提醒我們測試管線，而不是放棄檢索。

### 為什麼要給模型工具？

工具在三種不同的邊界上擴充模型（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=17)）：

| 限制 | 工具範例 | 工具帶來什麼 |
| --- | --- | --- |
| 模型在精確計算或大量計算上可能不可靠。 | 計算機、程式碼直譯器、符號求解器 | 可以執行、結果可以檢查的運算。 |
| 答案取決於模型訓練時沒有的資訊。 | 搜尋、內部檢索、即時 API | 最新、長尾或私有的證據。 |
| 任務需要存取模型以外的東西。 | 資料庫查詢、瀏覽器、時鐘、感測器 | 觀察或操作外部系統的方法。 |

[任務複雜度圖表（PDF 第 16 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=16)說明，隨著問題規模變大，要求模型用文字完成所有計算或多步推導，為什麼可能很脆弱。有了工具，不代表整個代理人就自動正確：它仍可能選錯工具、給錯引數，或誤讀正確的結果。本講後面的部分會檢視這些失敗。

檢索本身就是一種工具使用。從 RAG 走向工具，是擴大系統能做的事，不是在搜尋和呼叫工具之間二選一。

<a id="what-happens-in-a-tool-call"></a>

### 工具呼叫時發生了什麼？

課堂把語言模型使用的工具描述為透過函式介面提供的外部程式：模型產生呼叫和引數，程式在模型外執行，再把結果傳回來（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=18)）。[情境表（PDF 第 19 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=19)包括取得知識、計算、與外界互動、非文字任務和專門模型。

以[計算機範例（PDF 第 20 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=20)來說：

1. 使用者詢問 `17,423 * 892` 的結果。
2. 模型用這個算式請求呼叫計算機。外圍的應用程式執行它，並回傳 `15,541,316`。
3. 模型在答案中使用回傳的值。

![第 4 講的計算機範例分成四個步驟：使用者詢問 17,423 × 892，模型提議呼叫計算機但沒有執行任何東西，應用程式執行呼叫並回傳 15,541,316，模型再用回傳值作答。](../resources/tool-call-proposal-and-execution.svg)

**實務延伸：** [你的第一個代理人迴圈](../examples/first-agent/README.md)用本地模型、計算機和詞彙表查詢執行這段互動，並印出每次提議的呼叫及其結果。

模型的請求並不等於執行。外圍的應用程式決定有哪些工具可用，並把結果傳回去。在限制較多的[工作流程](../concepts/workflows-vs-agents.md)中，可以由程式碼選擇呼叫，再讓模型解讀結果；由誰選擇呼叫，是另一項設計決定。

**課堂問答：型別檢查和介面版本管理怎麼了？** 一位學生問，文字形式的工具呼叫是否失去了具型別介面的保護，尤其是語意改變的時候。講者承認，模型可能捏造函式名稱或引數，就像可能捏造引用一樣；外部的型別檢查可能會拒絕生成的呼叫（[課堂錄影 28:36](https://youtu.be/s0S38lz6O7M?t=1716)）。這段對話指出了一種失敗模式，但沒有提供完整的語意版本管理解法。用文字描述工具，不代表主機端就不需要檢查；第 3-4 部分會區分結構驗證，以及用來提供工具的介面。

**課堂問答：模型能自己建立工具嗎？** 講者說，模型不一定只能選擇既有的工具，也可以即時生成介面或程式。她隨即提醒，生成的工具可能含有幻覺，看起來像發明的東西，也可能是重現先前學過的內容（[課堂錄影 29:46](https://youtu.be/s0S38lz6O7M?t=1786)）。這比下面固定工具的例子涵蓋更廣的可能。**實務延伸：** 生成的程式碼仍然需要執行邊界、測試和適當的權限；提議一個新工具，並不代表獲准執行它。

### 帶著走的重點

- 檢索更多文字，可以提高找到證據的機會，卻不會提升模型使用證據的能力。
- 工具提供模型以外的計算、資訊和動作，但呼叫及其結果仍然需要檢查。
- 請區分模型提議的呼叫，以及應用程式對該呼叫的執行。

**學習檢核：** 如果代理人需要今天的匯率，接著還要計算總額，它需要哪兩種工具能力？即使兩個工具都回傳有效的結果，還可能出什麼錯？

<a id="part-2-learning-to-call-tools-pdf-pages-22-35"></a>

## 第 2 部分：學習呼叫工具（PDF 第 22-35 頁）

第 1 部分說明了工具呼叫的樣子。本部分要問的是：模型如何學會**請求哪個工具、何時請求、提供什麼引數，以及如何使用結果**。課堂用兩種研究方法 Toolformer 和 ToolkenGPT 來說明。它們是訓練工具使用行為的方法，並不表示每個應用程式都必須讓模型選擇所有呼叫。

<a id="toolformer-keep-calls-that-help"></a>

### Toolformer：保留有幫助的呼叫

[Toolformer（PDF 第 22-28 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=22)從一般文字和每個 API 的少量範例開始，再透過三個步驟建立訓練資料：

1. **提出候選呼叫。** 在文字中可能的位置，由模型取樣 API 呼叫和引數。在投影片的例子裡，它考慮詢問問答工具：Pittsburgh 還有什麼別稱。
2. **執行呼叫。** API 回傳實際結果。關於 Pittsburgh 的問題回傳「Steel City」；另一個候選問題則回傳「United States」。
3. **依有用程度篩選。** 比較模型在有結果和沒有結果的情況下，預測*實際後續文字*的表現。如果回傳的資訊幫助夠大，就保留該呼叫，再用保留的範例做微調。

[方法圖（PDF 第 24 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=24)依這三個步驟，一路走到擴增後的訓練資料。

![Toolformer 在「Pittsburgh is also known as the Steel City」這段文字上的三個步驟：取樣兩個候選呼叫，執行後得到 Steel City 和 United States，只保留答案有幫助的那個呼叫。下方顯示「the Steel City」的損失：沒有呼叫時為 2.5，有呼叫但沒有答案時為 2.1，有答案時為 0.8，因此有用程度是 min(2.5, 2.1) 減去 0.8，也就是 1.3。](../resources/lecture-04/toolformer-filtering.svg)

*依 [PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=24)的方法圖和 [PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=28)的計算範例重繪。投影片展示的是 [Schick et al., Toolformer](https://arxiv.org/abs/2302.04761) 的圖 2 及其篩選範例。*

#### 損失和有用程度如何計算？

Toolformer 已經從訓練文字中取得實際的後續內容。對每個下一個 token，它會查看模型根據前文，給了*正確* token 多高的機率。該 token 的損失是 `-log(probability of the correct token)`：機率越高，損失越低。[篩選公式（PDF 第 27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=27)會加總後續文字的加權 token 損失。損失值不是由人指定的。

**口頭說明：為什麼要為後面的 token 加權？** 講者解釋，權重會隨距離遞減：緊接在呼叫後面的 token 比較重要，距離遠的 token 比較不重要（[課堂錄影 38:24](https://youtu.be/s0S38lz6O7M?t=2304)）。白話來說，篩選重視的是回傳資訊對模型接下來要寫的文字有沒有幫助，而不是把後面每個 token 看得一樣重要。

在[計算範例（PDF 第 28 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=28)中，實際的後續文字是「the Steel City」。Toolformer 計算三次損失，每次改變模型事先看到的內容：

| 後續文字之前的上下文 | 損失 |
| --- | ---: |
| 「Pittsburgh is known as」（沒有呼叫） | `2.5` |
| 同一段文字，加上提議的問答呼叫，但沒有答案 | `2.1` |
| 同一段文字，加上呼叫及其答案「Steel City」 | `0.8` |

即使工具什麼都沒回傳，光是提議的問題就可能暗示接下來的字。為了量測*答案*帶來的增益，Toolformer 拿執行過的呼叫，和兩個基準線中較好（損失較低）的那個比較：`min(2.5, 2.1) - 0.8 = 1.3`。這項改善稱為**有用程度（usefulness）**。如果達到篩選門檻，Toolformer 就把這個呼叫保留在訓練資料中。像「United States」這種結果，對預測「the Steel City」沒有幫助，就會被篩掉。有用程度是**挑選訓練資料的分數**，不是事實查核、安全檢查，也不是用來核准實際動作的分數。

**課堂問答：這會受 API 實際回傳的內容影響嗎？** 一位學生問到，如果外部伺服器可能提供快取答案，這個方法是否穩健。講者確認，呼叫會真的執行，篩選也使用回傳的結果；她還提到伺服器停機、請求格式錯誤、執行錯誤和值不正確等複雜情況（[課堂錄影 41:12](https://youtu.be/s0S38lz6O7M?t=2472)）。她在這裡並沒有保證快取內容是最新的，也沒有提出復原政策。篩選分數反映的是觀察到的回應對預測的影響，所以不應該當成對外部服務的獨立驗證。

[結果（PDF 第 29-31 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=29)顯示，幾項受測任務有所提升，包括事實補全、問答和數學。圖表也顯示，提升幅度會因任務和模型大小而異；它們並不能證明 Toolformer 總是勝過更大的模型，也不能證明工具使用對每個問題都有幫助。

### ToolkenGPT：用 token 代表工具

[ToolkenGPT（PDF 第 32-34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)為每個工具指定一個特殊 token，稱為 *toolken*，並學習它的表示。模型預測下一個 token 時，可以選擇 toolken，而不是一般的字詞。選中後會觸發以下流程：

1. 生成暫停，系統切換到工具模式的提示詞。
2. 模型利用提示詞中的範例，填完工具的引數。
3. 工具在模型外執行。
4. 回傳值放回上下文，讓模型繼續完成答案。

例如，[圖解（PDF 第 32 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)顯示模型選擇 `square` toolken，填入 `16`，收到 `256`，再繼續寫關於面積的句子。

![ToolkenGPT 的循環：在推理模式中，下一個 token 是 toolken [square]；步驟 1 切換到工具模式，由模型補完 square(16)；步驟 2 在模型外執行，回傳 256；步驟 3 把 256 放回文字中，文字接著寫成「the area is 256 square feet」。](../resources/lecture-04/toolkengpt-mode-switch.svg)

*依 [PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=32)的圖重繪，原圖出自 [Hao et al., ToolkenGPT](https://papers.nips.cc/paper_files/paper/2023/file/8fd1a81c882cd45f64958da6284f4a3f-Paper-Conference.pdf)。這裡簡化為只畫 square 步驟；在投影片上，模型會先對 (64, 48) 呼叫 GCD toolken。*

#### 模型怎麼知道何時該切換？

訓練範例會標出工具呼叫該出現的位置。在[訓練投影片（PDF 第 34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=34)中，一般文字和對應的工具使用目標是對齊的：

| | 結果之前 | 結果的第一個 token | 結果的其餘 token | 結果之後 |
| --- | --- | --- | --- | --- |
| 原始文字 | `the area is` | `2` | `5`, `6` | `square feet` |
| 訓練目標 | `the area is` | `[square]` | `[N/A]`, `[N/A]` | `square feet` |

這個範例告訴模型，在結果 `256` 即將出現的**前一刻**預測 `[square]`。`[N/A]` 表示計算訓練損失時忽略結果的其餘 token：這個值由工具提供，不是由模型提供。這類成對的範例可以來自標註過的工具呼叫，也可以來自生成的示範。訓練會調整 toolken 的表示，讓它在該執行那個工具的上下文中更容易被選到；[ToolkenGPT 論文](https://papers.nips.cc/paper_files/paper/2023/file/8fd1a81c882cd45f64958da6284f4a3f-Paper-Conference.pdf)說明，原本模型的參數保持凍結。

推論時，模型從一般字詞和可用的 toolken 中選擇下一個 token（[PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=33)）。預測出 `[square]` 就是切換：外圍系統暫停生成，在工具模式中要求引數，執行 `square(16)`，插入 `256`，再繼續生成。模型裡沒有另一條規則先決定要不要切換，而這項預測也可能出錯。

[比較圖表（PDF 第 35 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=35)回報 ToolkenGPT 在數學和函式呼叫任務上的結果，並畫出可用工具數量增加時的表現。這些是論文設定下的基準測試（benchmark）結果，不保證在其他系統增加工具仍能維持準確率。

**課堂問答：為什麼多跳的工具使用比較難？** 這裡的*多跳（multi-hop）*，是指需要連續使用多個工具，而不是只呼叫一次。講者提出兩個困難的原因：可能的呼叫序列數量會快速成長，而且訓練範例通常只展示個別呼叫，沒有展示部署時預期的較長序列。她強調，搜尋空間的大小是主要的顧慮（[課堂錄影 49:11](https://youtu.be/s0S38lz6O7M?t=2951)）。這說明了為什麼個別呼叫成功，不能證明模型有能力選擇並完成整條呼叫鏈；但這段說明並沒有指出一個經過證實、適用於所有多跳失敗的原因。

### 比較兩種做法

| | Toolformer | ToolkenGPT |
| --- | --- | --- |
| 如何學會使用工具 | 產生候選呼叫、執行它們，保留*結果*有助於預測文字的呼叫，再做微調。 | 為每個工具學習一個特殊 token；預測到該 token，模型就切換到工具模式。 |
| 引數出現在哪裡 | 在取樣後保留為訓練文字的 API 呼叫裡。 | 選中 toolken 之後，利用工具模式的提示詞填入。 |
| 應用程式仍要做什麼 | 執行請求的工具，並回傳結果。 | 切換模式、執行選中的工具，並回傳結果。 |

**課堂問答：token 層級的工具使用，和代理人迴圈一樣嗎？** 一位學生問，目前的代理人是在生成過程中切換到工具，還是跨回合選擇工具。講者區分了正在介紹的 token 觸發方法，和更廣義的代理式系統；後者會選擇工具、檢查結果，還可能再試另一個工具（[課堂錄影 43:54](https://youtu.be/s0S38lz6O7M?t=2634)）。這兩者描述的是系統的不同層次：模型如何發出請求，以及反覆的請求與觀察如何組織。學會一種呼叫表示方式，並沒有同時指定外圍代理人的控制流。

**給開發者的重點：** 學會請求工具，和決定應用程式該不該接受請求，是兩件事。如果工作流程已經知道要執行哪個工具或查詢，這個選擇可以留在程式碼中，讓模型專心解讀回傳的證據。更廣的設計選擇，請見[工作流程與代理人](../concepts/workflows-vs-agents.md)。

這些方法共通、可以重複使用的設計決定，請見[學習與選擇工具](../concepts/learning-and-selecting-tools.md)。

**學習檢核：** 一次計算機呼叫的引數有效，但結果對預測後面的文字沒有幫助。Toolformer 會把它保留為訓練範例嗎？在 ToolkenGPT 中，從預測 toolken 到收到工具結果之間，會發生什麼事？

<a id="part-3-scaling-to-many-tools-pdf-pages-37-45"></a>

## 第 3 部分：擴展到大量工具（PDF 第 37-45 頁）

可用的 API 有數千個時，模型會面臨另一個問題：找出相關的介面，並使用真正的名稱和引數。投影片介紹 ToolLLM 和 Gorilla，作為處理這種規模問題的兩種做法。兩者都使用關於 API 的訓練資料；檢索也可以縮小針對特定請求所顯示的文件範圍。

<a id="toolllm-retrieve-candidate-apis"></a>

### ToolLLM：檢索候選 API

[ToolLLM 圖解（PDF 第 37-38 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=37)區分了三個部分：

[![ToolBench 概覽：左側是 API 蒐集與訓練；右側是 API 檢索、反覆的工具呼叫和評估](../resources/toolbench/overview.png)](../resources/toolbench/overview.png)

*ToolBench 概覽，未經修改轉載自 [OpenBMB/ToolBench](https://github.com/OpenBMB/ToolBench/blob/d56fdd89faf8c91fa135090b212bb9057ee5cfc2/assets/overview.png)，採用 [Apache License 2.0](../resources/toolbench/LICENSE) 授權。點選圖片可檢視完整尺寸。課堂在 PDF 第 37-38 頁分別展示了左右兩半。*

1. **ToolBench** 蒐集超過 16,000 個真實世界的 API，並建立用於訓練和評估的指令與解題紀錄。
2. **ToolLLaMA** 是用這些工具使用紀錄微調過的 LLaMA 模型。
3. **API 檢索器**為新指令推薦相關的 API。接著 ToolLLaMA 使用檢索到的候選，在給出最終答案之前可能呼叫多次。

檢索器之所以重要，是因為有了它，模型就不必在每個提示詞中都收到完整的 API 目錄。這類似[第 3 講的檢索管線](03-rag-and-agents.md)：先找出有用的子集，再讓模型使用。它也帶來相依：如果檢索器漏掉需要的 API，模型可能永遠看不到它的文件。

**課堂問答：看不到大型模型的隱藏推理，小模型還能向它學習嗎？** 有人問到，拿不到內部推理紀錄時，如何建立特定領域的訓練資料。講者描述了一個分階段的合成資料流程：產生涉及選定工具的使用者請求，問能力強的模型會如何解決這項具體任務，再把得到的範例用於 SFT（監督式微調）。她把這裡所說的*蒸餾*和傳統的知識蒸餾區分開來，並明確表示這個流程不需要取得內部推理紀錄（[課堂錄影 53:26](https://youtu.be/s0S38lz6O7M?t=3206)）。生成的任務解說是拿來當示範的輸出，並不是取得模型內部計算的特殊權限。這段討論提出的是建立資料的方法，不保證學生模型能趕上教師模型，也不保證合成示範是正確的。

<a id="gorilla-use-documentation-without-blindly-trusting-it"></a>

### Gorilla：使用文件，但不盲目相信

[Gorilla 範例（PDF 第 39-41 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=39)呈現了這種失敗模式：API 呼叫可能看似合理，卻用了不支援的引數，甚至是錯誤的函式庫。Gorilla 的訓練集含有 1,645 筆 API 條目，來自 Hugging Face、PyTorch Hub 和 TensorFlow Hub，欄位包括名稱、引數、需求、範例和描述。GPT-4 根據這些條目，產生合成的指令／API 配對（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=41)）。

在[檢索感知訓練（PDF 第 42 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=42)中，模型在微調時也會看到檢索來的 API 文件。檢索到的文件有些相關，有些不相關，但目標答案始終是正確的 API 呼叫。目的是學會何時使用檢索到的文件，何時忽略不相符的文件。推論時，Gorilla 可以只根據請求產生 API 呼叫，也可以搭配檢索到的文件。如果 API 變動的速度快過模型重新訓練的速度，這一點就很重要，但它並不會讓每份檢索到的文件都變得可靠。

<a id="check-the-calls-structure-not-just-its-appearance"></a>

### 檢查呼叫的結構，不只是外觀

課堂的 [AST 圖（PDF 第 43 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=43)把 API 呼叫轉成*抽象語法樹（abstract syntax tree）*：以結構化方式表示函式路徑和引數。把這棵樹和 API 目錄比對，可以檢查呼叫是否使用真實存在的介面和必要引數，同時允許選用引數不同。在 Gorilla 的評估中，呼叫捏造的 API 算是**幻覺**；錯誤地呼叫真實 API 則是**錯誤**。一次呼叫可以是合法的 Python，卻仍無法通過其中任一項檢查。

[結果（PDF 第 44 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=44)比較了不同檢索設定下的準確率和幻覺。在投影片的 GPT 檢索器結果中，Gorilla 在 Torch Hub 和 Hugging Face 上略高於圖中其他模型，在 TensorFlow Hub 上則是 GPT-3.5 略高。檢索品質會改變結果，所以閱讀每張圖時，請連同它的 API 集合和檢索器設定一起看，不要當成通用排名。結構比對在這裡是評估方法，不能取代執行期的授權或動作驗證；請見[結構化輸出與驗證](../concepts/structured-output-and-validation.md)。

[總結表（PDF 第 45 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=45)把第 2-3 部分的四種做法並列：

| 做法 | 呼叫如何表示 | 訓練什麼 | 回報的工具規模 |
| --- | --- | --- | --- |
| Toolformer | 含有 API 呼叫的文字 | 用篩選過的呼叫範例微調的模型 | 5 個工具 |
| ToolkenGPT | 每個工具一個特殊 token | 工具 token 的嵌入 | 234 個工具 |
| ToolLLM | ReAct 風格的工具使用紀錄 | ToolLLaMA，並搭配 API 檢索器 | 超過 16,000 個 API |
| Gorilla | API 呼叫文字或程式碼 | 用指令／API 配對微調的模型，可選擇搭配檢索到的文件 | 約 1,600 個 API |

這些數字描述的是各論文受測的設定，不是容量上限，也不是主張某種方法永遠勝出。**學習檢核：** 如果代理人必須從數千個不斷變動的 API 中選擇，檢索幾份候選 API 文件有什麼幫助？模型提議呼叫之後，該檢查哪兩種不同的錯誤？

<a id="part-4-standard-interfaces-pdf-pages-47-56"></a>

## 第 4 部分：標準介面（PDF 第 47-56 頁）

第 2-3 部分著重於教模型認識工具。[轉場投影片（PDF 第 47 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=47)問的是另一個問題：應用程式如何在執行期*描述並連接*工具，而不必為每個 API 訓練新模型？[三種介面的比較（PDF 第 48 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=48)從 REST 談到函式呼叫，再談到 Model Context Protocol（MCP）。

### 三種介面，一個可能的工作流程

假設使用者詢問 Stanford 的天氣。這些介面可以是同一個系統的不同層：

| 層 | 投影片中的例子 | 誰使用它？ |
| --- | --- | --- |
| **REST API** | `GET /v1/current?city=Stanford` 透過 HTTP 回傳天氣資料（[PDF 第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=49)）。 | 應用程式的程式碼與天氣服務溝通。 |
| **函式呼叫** | 模型依照工具 schema，提議用 `{"city":"Stanford"}` 呼叫 `get_weather`（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=50)）。 | 主機應用程式檢查引數、派發呼叫，再把結果回傳給模型。 |
| **MCP** | 用戶端用 `tools/list` 詢問伺服器提供哪些工具，再用 `tools/call` 呼叫其中一個（[PDF 第 53-54 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=53)）。 | 主機可以發現並呼叫相容 MCP 伺服器提供的工具。 |

它們不是只能擇一的替代品。MCP 伺服器可以提供 `get_weather` 工具，而這個工具的實作會呼叫 REST API。函式呼叫描述的是模型提議的動作；模型的輸出和 MCP 請求，都不是天氣服務的 HTTP 回應。單純的 REST 端點本身不會提供模型可以直接使用的工具描述，不過服務*可以*發布機器可讀的 [OpenAPI 規格](https://spec.openapis.org/oas/latest.html)。

### 實務延伸：讓工具選擇清楚易懂

介面告訴主機如何呼叫工具，但模型仍然要能分辨自己可以請求哪些工具。在任務排程器中，`task.create` 和 `task.cancel` 的描述應該說明各自適用的時機，schema 則要指定必要引數。一致的命名可以讓目錄更容易瀏覽，但描述和範例仍要釐清重疊的操作。這是實務上的設計考量，不是第 4 講投影片證明的結果。

[工具可讀性概念筆記](../concepts/tool-legibility.md)把這個問題延伸到選擇以外：代理人能不能發現某項能力、正確呼叫它、解讀大小有限的結果、從失敗中復原，並驗證效果？內容取自一篇外部的 harness 工程文章，不是課堂投影片。

<a id="mcp-host-client-server"></a>

### MCP：主機、用戶端、伺服器

在[架構圖（PDF 第 52 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=52)中，**主機（host）** 是 AI 應用程式，**MCP 用戶端（client）** 管理主機建立的一條連線，**MCP 伺服器（server）** 則提供各種能力。一個主機可以連接多個本地或遠端伺服器。伺服器可以提供工具、資源和提示詞；本講這一部分只談工具。

![一個 MCP 主機（AI 應用程式）含有四個 MCP 用戶端。用戶端 1 連接本地伺服器 A，例如檔案系統；用戶端 2 連接本地伺服器 B，例如資料庫；用戶端 3 和 4 都連接遠端伺服器 C，例如 Sentry。](../resources/lecture-04/mcp-architecture.svg)

*依 [PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=52)的架構圖重繪。*

**口頭釐清圖解：四個用戶端代表四個使用者嗎？** 講者強調，圖中的四個用戶端代表連線，不是四個人。其中兩條連線可以指向同一個伺服器。用戶端處理協定工作，例如交握、列出工具、轉送呼叫和回傳結果（[課堂錄影 1:10:14](https://youtu.be/s0S38lz6O7M?t=4214)）。請把這張圖讀成 AI 應用程式內的連線管理，不要當成使用者或獨立代理人的數量。

工具流程有兩個步驟：

1. **發現：** `tools/list` 回傳可用的工具，附上名稱、描述和輸入 schema（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=53)）。這會告訴主機每個工具預期哪些引數。
2. **執行：** `tools/call` 指定一個列出的工具，並提供符合 schema 的引數。伺服器的結果經由主機回到模型（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=54)）。

這個協定把相容用戶端和伺服器之間的發現與呼叫標準化。主機仍然要決定連接哪些伺服器、把哪些工具提供給模型，以及提議的呼叫該不該執行。schema 描述輸入的形狀，但它本身不會授權呼叫，也不能證明其中的值恰當。

<a id="practical-extension-mcp-and-agent-skills"></a>

### 實務延伸：MCP 與 agent skill

**agent skill** 提供特定任務的指示，例如何時執行檢查、如何解讀結果。**MCP** 則提供標準方式，讓主機發現並呼叫伺服器提供的能力。兩者回答不同的問題，也可以結合：skill 可以告訴代理人如何調查問題，檢查則透過 MCP、其他工具介面或應用程式的程式碼提供。單靠 skill 或 MCP，都無法驗證提議的動作，也不會授予執行它的權限。

<a id="wrapping-a-course-api-two-permission-boundaries"></a>

### 包裝課程 API：兩道權限邊界

[課程 LMS（學習管理系統）範例（PDF 第 55 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=55)把 `GET /assignments` 和 `POST /grade` 這類 REST 路由對應到 MCP 工具。投影片用 LMS 的 OpenAPI 描述建立包裝層。這說明了如何重用既有的服務介面；路由與工具的對應和生成的名稱仍然需要審查，尤其是評分這類寫入操作。

[驗證身分的圖解（PDF 第 56 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=56)區分了兩種憑證：

| 邊界 | 投影片中的憑證 | 它回答的問題 |
| --- | --- | --- |
| 代理人／主機到 MCP 伺服器（**傳入**） | `AGENT_TOKEN` | 這個呼叫方可以使用伺服器嗎？ |
| MCP 伺服器到 LMS REST API（**傳出**） | `LMS_TOKEN` | 這個伺服器可以存取 LMS 嗎？ |

![代理人用 AGENT_TOKEN 跨過傳入邊界，連到課程的 MCP 伺服器：這個呼叫方可以使用伺服器嗎？伺服器用 LMS_TOKEN 跨過傳出邊界，連到 LMS REST API：這個伺服器可以存取 LMS 嗎？](../resources/lecture-04/mcp-two-tokens.svg)

*依 [PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=56)的圖重繪。各邊界旁的問題取自上表。*

MCP 伺服器驗證傳入的呼叫方，LMS 則授權伺服器傳出的請求。即使兩個憑證都有效，在 `post_grade` 這類工具更改資料之前，應用程式仍可要求另外驗證或由人核准。這項核准政策是系統設計上的選擇，介面不會自動賦予。

這些層之間的關係，以及 agent skill 的位置，請見[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

**學習檢核：** 代理人用有效的 JSON 引數物件提議呼叫 `post_grade`。哪個元件會執行這個呼叫？除了 JSON 的形狀之外，還必須檢查什麼？傳入和傳出的憑證為什麼不同？

<a id="part-5-evaluating-tool-use-pdf-pages-58-68"></a>

## 第 5 部分：評估工具使用（PDF 第 58-68 頁）

看起來有效的工具呼叫，只是任務成功的一部分。最後幾張投影片比較了不同的評估方式：檢查呼叫本身、檢查較長的工具使用紀錄，以及檢查對話結束後留下的狀態。[BFCL 排行榜圖片（PDF 第 58 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=58)是 **2025 年 11 月的快照**，不是目前的排名。

<a id="three-benchmarks-three-views-of-success"></a>

### 三個基準測試，三種看待成功的角度

| 基準測試 | 讓代理人經歷什麼 | 檢查什麼 |
| --- | --- | --- |
| **BFCL** | 從函式中選擇、進行單一或平行呼叫、沒有適用函式時不呼叫，並處理多回合或有狀態的任務（[PDF 第 59-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=59)）。 | 依任務而定，用抽象語法樹（AST）比對呼叫、執行函式，或檢查產生的狀態。 |
| **ToolBench／ToolEval** | 利用大量真實 API 的目錄完成指令，包括單一工具和多工具任務（[PDF 第 61-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=61)）。 | ToolEval 用自動評估器估計指令是否完成，並比較答案／執行紀錄的品質（[ToolBench 來源](https://github.com/OpenBMB/ToolBench#evaluation-with-tooleval)）。 |
| **τ-bench** | 與模擬使用者對話，同時使用領域工具並遵守政策，例如航空公司的訂位規則（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=63)）。 | 比較最終資料庫狀態和標註的目標狀態；重複試驗以量測一致性。 |

[BFCL 範例（PDF 第 60 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=60)具體呈現了一項容易忽略的能力：正確的回應可能是**不呼叫工具**。如果使用者要求乘法，但只有 `add(a, b)` 可用，捏造 `mult` 或呼叫 `add` 都是錯的。另一個例子需要呼叫兩次 `add`，所以只選對一次函式仍不完整。除了較簡單的呼叫比對案例，BFCL 也包含多回合和代理式評估（[BFCL 論文](https://proceedings.mlr.press/v267/patil25a.html)）。

ToolBench 的 [API 階層（PDF 第 62 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=62)把類別、工具和個別 API 分組。它的任務可能需要一個 API，也可能需要依序使用多個 API。[ToolBench 專案](https://github.com/OpenBMB/ToolBench)說明，ToolEval 的通過率和偏好／勝率判定，是對最後的答案或動作序列所做的自動評估。這些判定有助於比較長的執行紀錄，但不等於檢查獨立的資料庫目標狀態。投影片的標題寫 **16k APIs**，項目符號卻寫 **6000+**；連結的專案回報，其公開目錄有 16,464 個 API，所以看確切數字時要留意資料集版本。

<a id="τ-bench-did-the-conversation-achieve-the-right-state"></a>

### τ-bench：對話有沒有達成正確的狀態？

在[航空公司範例（PDF 第 63 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=63)中，使用者要求更改航班。代理人讀取訂位資料，發現這種票價不能更改。它說明可行的替代方案並詢問使用者；使用者把請求縮小為取消訂位後，代理人呼叫取消工具。好的評估必須考慮**政策**、**使用者更新後的指示**，以及**最後的訂位狀態**，而不只是看 `cancel_reservation` 的引數格式是否正確。原始的 [τ-bench 論文](https://arxiv.org/abs/2406.12045)主要是拿最終資料庫狀態和標註的目標比對來計分；單靠最終狀態檢查，無法證明每個中間步驟都安全。

**實務延伸：** [τ²-Bench：使用者也能透過工具行動時](04a-tau2-bench-dual-control.md)用一個電信領域擴充這種單方控制的設定，讓模擬使用者也能透過工具採取動作。它的消融實驗比較了代理人單獨工作、與使用者協作，以及遵循標準計畫（oracle plan）這三種情況，幫助區分推理失敗和協調失敗。

<a id="why-repeat-the-same-task-passk"></a>

### 為什麼要重複同一項任務？`pass^k`

[可靠性投影片（PDF 第 64-65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)針對 `k` 次嘗試，區分了兩個問題：

- **`pass@k`：** *至少一次*嘗試成功了嗎？這獎勵的是多次嘗試後找到好結果。
- **`pass^k`：** *全部* `k` 次嘗試都成功了嗎？這獎勵的是可重複性。

舉個簡單的例子：假設一項任務有四次執行紀錄，其中三次成功。從中選兩次，`pass^2 = C(3,2) / C(4,2) = 3/6 = 0.5`；而 `pass@2 = 1`，因為沒有任何一組是兩次都失敗。[投影片的公式](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)會把這類估計值對所有任務取平均。因此，`pass@k` 很高的同時，單次執行仍可能不可靠。[演進投影片（PDF 第 66 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=66)也顯示，τ-bench 系列已經超出原本零售和航空的設定；請只在版本和領域都明確相同的情況下比較結果。

![第 1 到 3 次執行通過，第 4 次失敗。選兩次執行共有六種組合，其中三種是兩次都通過，六種全都至少有一次通過，所以 pass^2 是 3/6 = 0.5，pass@2 是 6/6 = 1。](../resources/lecture-04/pass-at-k-vs-pass-hat-k.svg)

*本導讀根據上述例子繪製。*

同一項任務的重複試驗，和一次執行內的重試有什麼不同，請見[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。

<a id="failure-modes-to-test-explicitly"></a>

### 應該明確測試的失敗模式

[失敗模式投影片（PDF 第 67 頁）](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=67)依照錯誤牽涉的工作流程範圍來分組：

| 範圍 | 例子 | 有用的檢查 |
| --- | --- | --- |
| **單次呼叫** | 工具選錯或是捏造的；欄位是編造的；型別或單位錯誤。 | 需要這個工具嗎？它存在嗎？引數對這項任務有效嗎？ |
| **多步驟鏈** | 跳過先決條件、順序錯誤，或反覆執行失敗的呼叫而沒有復原。 | 執行紀錄是否顯示，它在採取動作前蒐集了必要的證據，並對錯誤做出回應？ |
| **對話** | 違反政策、擅自假設使用者的意圖，或通過一次但重試時失敗。 | 代理人是否在必要時發問、留下正確狀態，並能反覆成功？ |

<a id="practical-extension-recovery-and-runtime-evidence"></a>

### 實務延伸：復原與執行期證據

**依失敗類型來復原。** 遇到速率限制或暫時性的服務錯誤，可以合理地做有上限的重試，並搭配退避（backoff）。引數無效，就要先修正再嘗試；證據不足，就要蒐集證據或詢問人。如果寫入呼叫逾時，先檢查它是否已經改變狀態。只有在能防止重複生效時才重試，例如使用冪等鍵（idempotency key），或確認過狀態。盲目重複同一個有副作用的呼叫，可能讓一次失敗變成兩次動作。

**保留評估和核准用的證據。** 記錄提議的工具和引數、驗證結果、實際呼叫與結果、任何重試、核准決定，以及最終狀態。請分別比較這些項目：最終答案正確，不能證明中間動作獲得許可。實用的權限政策會隨風險調整：唯讀檢查可以自動執行，更改外部系統則可能需要預覽和人工核准。這些是實務上的實作考量；上述基準測試衡量的是工具使用的特定面向，並未涵蓋所有執行期防護。形狀、意義和權限這三種不同的檢查，請見[結構化輸出與驗證](../concepts/structured-output-and-validation.md)。

[工具可讀性概念筆記](../concepts/tool-legibility.md#results-and-recovery)補充了工具設計的角度：精簡的結果應該保留真實的執行狀態，以及取得完整證據的途徑；影響重大的動作，則需要有方法檢查執行後的狀態是否符合預期。

**帶著走的重點：** 選擇符合實際工作流程風險和長度的評估方式。檢查呼叫的形狀可以抓到一些錯誤；工具執行紀錄、政策檢查、最終狀態檢查和重複執行，則回答不同的問題。這些都不該只憑一段流暢的最終回應來推斷。

這些檢查的精簡比較，請見[評估工具使用](../concepts/evaluating-tool-use.md)。

**學習檢核：** 代理人用有效的 JSON 呼叫了真實的工具，但帳號 ID 是錯的，接著寫出一段很有說服力的摘要。本節哪些檢查能偵測出這個錯誤動作？重新執行一次而且成功，就足以信任它嗎？

## 實務連結

**實務延伸：** 這些貢獻者案例，把介面和驗證的概念應用到課堂基準測試以外的情境。

| 課程概念 | 案例與證據 | 可以帶回自己系統的問題 |
| --- | --- | --- |
| 指示和執行關卡的權力不同。 | [hook 與 skill 的差異](../field-notes/hooks-as-guardrails-skills-as-advice.md)：一個外掛的模擬情境和主機測試，區分了建議、阻擋和詢問。 | 你的規則中，哪些部分由主機強制執行，哪些仍然靠模型或人？ |
| 有效的值仍可能需要審查。 | [從 OCR 到 ERP 的驗證](../field-notes/ocr-to-erp-validation-gates.md)：私有的批次資料和程式碼證據顯示，一個流程會阻擋不明的銀行，另一個流程卻會替換值，而且只記錄警告。 | 在機器人寫入之前，核准者看得到被替換的欄位嗎？ |

接著閱讀[控制與權限](../STUDY_GUIDE.md#control-and-authority)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture04.pdf
