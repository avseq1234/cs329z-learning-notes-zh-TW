# 第 18 講：程式開發與軟體代理人

**課程教材：** [第 18 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 45 分鐘。**建議先讀：** [第 6 講：ReAct](06-agent-design-patterns-and-scaffolds.md#react-think-act-observe-repeat) 與 [第 13 講：評估基礎與基準測試設計](13-evaluation-fundamentals-and-benchmark-design.md)。

[PDF 第 2 頁的課堂路線圖](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=2)分成五個部分：什麼是程式開發代理人、會寫程式的機器簡史、早期評估、程式開發代理人與 harness 設計，以及較新的基準測試。

**口頭說明：如何閱讀這一講。** 講者提到，班上同學已經從作業認識 HumanEval、SWE-bench 與 Terminal-Bench 等基準測試（[錄影，1:22](https://youtu.be/kx6314HoVPI?t=82)），因此請學生不要把這一講當成新教材，而是當成貫穿其中的研究主軸及其演變來讀，這樣就能理解為什麼一個基準測試接著另一個出現。學生現在使用的簡單 harness（mini-SWE-agent），並不代表從來沒有人試過複雜的 harness：SWE-agent 的工具嘗試過許多變化，最後走到這個簡單的 harness 是刻意的結果。

相關閱讀：[第 6 講的 ReAct](06-agent-design-patterns-and-scaffolds.md#react-think-act-observe-repeat)、[代理人 harness 設計](../concepts/agent-harness-design.md)，以及[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)。

概念參考：[以執行為基礎的程式碼評估](../concepts/execution-based-evaluation-of-code.md)與[用於程式撰寫的代理人與電腦介面](../concepts/agent-computer-interfaces-for-coding.md)。

<details>
<summary>本頁如何引用資料來源</summary>

錄影標題寫的是「Lecture 15」。本筆記依照課程投影片的編號。

投影片連結使用 PDF 頁碼。

有些內容來自講者的口頭說明，而不是投影片。這些地方會以附時間戳記的連結引用[課堂錄影][lecture-video]，例如「錄影，47:38」。引用標示的是該段談話開始的位置，之後的文字都依循講者的說法，直到出現下一個引用為止；直接引述講者的語句則各自附上引用。每個時間戳記都是一行自動字幕的起點（各行起點大約相隔 8 秒，所引用的行與下一行起點的間隔不超過 13 秒），因此該段談話會在連結時間之後的 13 秒內開始。由於字幕是機器產生的，含有辨識錯誤，所以口頭內容以改寫方式呈現，只引述簡短且明確的語句。講者的意見與帶有保留的說法都會標明出自講者，不會當成已報告的研究結果。

</details>

## 第 1 部分：什麼是程式開發代理人？（PDF 第 3-11 頁）

### 從產生程式碼到在環境中工作

[PDF 第 3-4 頁的開場投影片](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=3)先從一個類別談起，其中包括 OpenHands、Claude Code、Codex 與 Cursor 等工具。接著課堂把焦點縮小到要研究的行為：模型可以在工作環境中採取動作、看到結果，並用該結果決定下一步。

[PDF 第 5-6 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=5)重新回顧 **ReAct**。在第 5 頁的搜尋範例中，一次搜尋的結果會影響下一次查詢。第 6 頁的圖以更一般的方式呈現同樣的概念：代理人把動作送往環境，環境回傳觀察。在程式開發中，搜尋資訊只是眾多可能動作之一，其他動作還包括讀取檔案、編輯檔案或執行測試。

[![語言代理人對環境採取動作，並接收用來決定下一個動作的觀察](../resources/lecture-18/coala-action-observation.png)](../resources/lecture-18/coala-action-observation.png)

*Theodore R. Sumers et al.，[CoALA，Figure 1B，PDF 第 2 頁](https://arxiv.org/pdf/2309.02427v3#page=2)，出現在第 18 講 PDF 第 6 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。圖 B 由原論文裁切並轉為點陣圖。*

### 以終端機為基礎的定義包含哪些內容

[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=7)為這一講定義程式開發代理人：它是 ReAct 設定的一種版本，透過終端機運作，並以 Bash 表達動作。頁面上的 SWE-agent 圖可以這樣解讀：

[![SWE-agent 透過代理人與電腦介面，和電腦交換命令與回饋](../resources/lecture-18/swe-agent-interface.png)](../resources/lecture-18/swe-agent-interface.png)

*John Yang et al.，[SWE-agent，Figure 1，PDF 第 1 頁](https://arxiv.org/pdf/2405.15793v3#page=1)，出現在第 18 講 PDF 第 7 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

| 元件 | 在迴圈中的角色 |
| --- | --- |
| **模型** | 根據任務與到目前為止的觀察，選擇下一個動作。 |
| **代理人與電腦介面（agent-computer interface，ACI）** | 提供瀏覽 repo、搜尋、檢視與編輯檔案等動作的命令，也決定如何把回饋呈現給模型。 |
| **環境** | 存放命令所操作的終端機、檔案與程式。一次編輯可能改變後續命令讀到或執行的內容。 |

這是這一講的研究設定。ACI 讓模型能夠使用終端機，也讓研究人員在比較代理人時有東西可以變化。第 4 部分會回頭說明命令設計與回饋格式為什麼重要。[PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=8)介紹的任務，範圍從修正現有 repo 中的 issue，到從零開始打造一個程式。

**口頭說明：這個定義固定的是場景，不是任務。** 講者把 ReAct 描述為一種概念框架，它並不規定環境、動作或觀察是什麼（[錄影，4:41](https://youtu.be/kx6314HoVPI?t=281)）。在講者的定義中，程式開發代理人就是把 ReAct 具體落實到終端機：環境是命令列，動作是 Bash 命令，觀察是標準輸出，而且模型可以四處查看哪些檔案改變了。任務範圍起初比較窄，包括補完函式，以及撰寫程式碼讓單元測試通過這類傳統軟體工程工作。由於終端機場景能容納許多種任務，範圍後來擴展到更多領域。

### 逐步閱讀 ProgramBench 的執行紀錄

[PDF 第 9-11 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=9)展示 ProgramBench 某次執行中連續的三個動作。代理人列出工作區內容，找到 README、素材與一個可執行檔。接著它閱讀專案資料，了解程式的用途。之後，它查詢可執行檔的說明與版本資訊，進一步認識其介面。投影片呈現的是這次執行開頭的探索步驟。

區分**觀察**與**狀態變更**很重要。目錄清單或說明訊息會提供資訊給模型；寫入檔案的命令則還會改變工作區，影響後續命令操作的對象。在這兩種情況下，下一個決策都可能取決於前一個動作揭露或改變了什麼。

**帶著走的重點：** 程式開發代理人利用環境的回饋來選擇下一步。介面決定它能採取哪些動作，以及會得到哪些證據。把代理人當作一個系統來評估時，這些細節很重要。

**學習檢核：** 代理人執行測試、看到失敗、編輯檔案，再執行一次測試。哪些步驟是動作、哪些結果是觀察、哪個步驟改變了環境？第二次的測試結果能告訴你這次編輯的什麼資訊？

## 第 2 部分：會寫程式的機器簡史（PDF 第 12-25 頁）

### 從編譯程式到合成程式

[PDF 第 12-15 頁的歷史概覽](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=12)從編譯器談起，把它視為自動程式設計的早期形式。編譯器接收人們以 Fortran 等較高階語言寫成的程式，翻譯成組合語言等較低階的表示。**程式合成**（program synthesis）則從描述期望的行為開始，產生滿足該描述的程式。描述的類型決定了系統必須推斷什麼，以及它可以如何檢查結果。

<a id="inductive-and-deductive-synthesis"></a>

### 歸納式與演繹式合成

| | 歸納式合成 | 演繹式合成 |
| --- | --- | --- |
| **核心原則** | 搜尋符合範例的程式。 | 從形式規格推導出程式。 |
| **系統得到什麼** | 輸入／輸出範例，例如 `1 → 2`、`2 → 5` 與 `3 → 10`。 | 形式規格，例如「對每個整數 `x`，回傳 `x*x + 1`。」 |
| **如何產生程式** | 搜尋可能程式的空間，並以範例檢查候選程式。 | 以證明或保持正確性的改寫來引導推導。 |
| **保證什麼** | 程式符合給定的範例。 | 有效的推導能證明程式滿足規格。 |
| **挑戰** | 範例可能無法完整表達預期行為。 | 形式規格本身可能沒有正確表達預期行為。 |

在**歸納式合成**中，規格由輸入／輸出範例構成。系統搜尋可能程式的空間，並以範例檢查候選程式。[PDF 第 16-18 頁的一系列內容](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=16)從遞迴的 Lisp 程式開始，接著展示遺傳程式設計（genetic programming）在搜尋修補時的相關應用，再說明如何組合兩個候選程式的片段，得到更好的程式。

在 [PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=18)，目標配對是 `1 → 2`、`2 → 5` 與 `3 → 10`。候選程式 `x*x + x` 和 `x + 1` 各自只符合第一組配對。圖中取第一個候選的平方項與第二個候選的常數，得到 `x*x + 1`，三組配對全部符合。這說明了以分數引導的搜尋：保留有希望的候選、變化其結構，然後再次檢查。符合範例，能確立程式在這些輸入上的行為。其他程式也可能符合同樣的範例，卻在新的輸入上表現不同。

在 [PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=19)，**演繹式合成**從形式化的需求開始，例如限制條件或不變量（invariant）。不變量是在計算過程的指定位置必須保持成立的性質。證明或保持正確性的改寫會引導推導。**建構即正確**（correct by construction）的意思是：相對於所陳述的規格與假設，正確性來自這個推導過程。規格仍必須準確捕捉使用者想要的行為。

**口頭說明：演繹式合成在哪些地方仍然重要。** 講者的比喻是用 Lean 寫證明，或為最佳化問題設定限制條件（[錄影，10:57](https://youtu.be/kx6314HoVPI?t=657)）：先確立限制條件，再找出程式並證明它滿足這些條件。講者認為，演繹式合成至今仍存在於數學與其他形式化領域，以及把衛星送上月球這類高精度程式設計中（[錄影，12:48](https://youtu.be/kx6314HoVPI?t=768)）。在這些場合，輸入／輸出配對若無法窮盡涵蓋預期行為，後果是無法承受的；程式應該可以證明是正確的，也就是輸入空間中沒有任何輸入會處理錯誤。講者說明，這一講不會再深入介紹背後的形式方法。

### 自然語言與神經模型拓寬了程式設計任務

[PDF 第 20-21 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=20)介紹以自然語言描述期望行為的方式，並區分神經模型的兩種角色。依這一講的說法，**神經程式歸納**（neural program induction）學習表現得像某個程式，例如對新的輸入產生預期的輸出。**神經程式合成**（neural program synthesis）則產生可以檢視與執行的明確程式。

**口頭說明：「軟體的自然性」論點。** 講者介紹一篇語言模型出現之前的論文，當時神經方法主要在電腦視覺領域興起；講者說這是個有趣的想法（[錄影，13:45](https://youtu.be/kx6314HoVPI?t=825)）。它的概念是「軟體的自然性」（the naturalness of software）（[錄影，14:02](https://youtu.be/kx6314HoVPI?t=842)）：數十年來，程式語言從適合機器的形式逐漸轉向適合人的形式，出現了軟體最佳實務、文件，以及 Python 與 JavaScript 等為可讀性而設計的語言。依講者的轉述，這篇論文主張，以自然語言作為規格可能已經不遠；尚未解決的問題是如何補上最後一層，也就是軟體工程師把自然語言規格轉成可運作程式的那一層。

接下來的四張投影片，說明語言模型方法延伸到程式碼時，研究人員探索過的幾種任務：

| 範例 | 做什麼 |
| --- | --- |
| [code2vec，PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=22) | 學習方法本體的數值表示，並用它預測方法名稱。投影片展示的是一個反轉陣列的方法。[論文](https://arxiv.org/abs/1803.09473) |
| [NL2Bash，PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=23) | 把英文描述對應到 shell 命令。投影片顯示，有些要求可以對應到多種命令寫法。[論文](https://arxiv.org/abs/1802.08979) |
| [CodeBERT，PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=24) | 學習自然語言與程式碼的表示，支援以文字查詢尋找程式碼等任務。投影片把一個函式與它的文件配成一對。[論文](https://arxiv.org/abs/2002.08155) |
| [CodeBLEU，PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=25) | 依 token 重疊程度、語法結構，以及值在程式中的流動方式，把產生的程式碼與參考程式碼比較後評分。[論文](https://arxiv.org/abs/2009.10297) |

**口頭說明：早期神經方法論文嘗試了什麼。** 依講者的說法，最早的論文使用專為特定任務設計的模型（[錄影，15:40](https://youtu.be/kx6314HoVPI?t=940)），例如辨識程式碼屬於哪種語言的分類器，或預測接下來會出現哪種實體（型別定義、變數名稱、賦值）的分類器，並以啟發式方法作為比較基準。BERT 與 ELMo 在 2017 至 2018 年左右出現後，自然會有人問：程式碼也是文字，如果把同樣的訓練目標用在程式碼上，會怎麼樣？例如能不能讓程式碼檢索更容易？講者指出，code2vec 的想法就來自 word2vec。

**口頭說明：NL2Bash 仍然只生成一次，沒有來回互動。** NL2Bash 從自然語言要求端到端地產生 Bash 命令（[錄影，17:42](https://youtu.be/kx6314HoVPI?t=1062)），但講者強調，這時仍是序列到序列（sequence-to-sequence）的時代，離代理人還很遠。模型不會在環境中嘗試任何東西：它只生成一次，輸出則以模糊文字比對的方式，與作者撰寫的命令比較後評分。

**口頭說明：編碼器、解碼器，以及如何證明指標合理。** 編碼器模型把程式碼與自然語言轉成向量（[錄影，18:36](https://youtu.be/kx6314HoVPI?t=1116)），探討嵌入空間中的相似度是否比文字比對更能檢索到程式碼；講者說，那個時期的論文大致上都發現確實如此。解碼器與編碼器－解碼器模型則探索填補程式中的空白。講者提到 Daniel Fried 在 Meta 撰寫的一篇論文，主題是以中間填空（fill-in-the-middle）作為訓練目標：因果語言建模預測下一個 token，這種模型則同時使用空缺前後的程式碼；而程式碼正是展示這個目標有效的好場域。CodeBLEU 改造 BLEU，把幾種相似度量測加權組合起來（[錄影，20:08](https://youtu.be/kx6314HoVPI?t=1208)）。要證明這類指標合理，就要顯示：對於人類判斷或實際執行認定一致的配對，它給高分；對於做的事情並不相同的配對，它給低分。

**帶著走的重點：** 程式可以符合範例、滿足形式規格，或近似參考程式碼。每一項都告訴我們關於程式行為的不同資訊。第 3 部分要問的是：基準測試開始執行產生的程式碼並檢查結果後，有什麼改變？

**學習檢核：** 有兩個程式都符合第 18 頁的三個範例。一個使用公式，另一個在表格中查詢這三個輸入。關於這兩個程式，範例能告訴你什麼？還需要哪些證據，才能幫助你區分它們？

<a id="part-3-evaluation-i---from-code-similarity-to-real-software-tasks-pdf-pages-26-50"></a>

## 第 3 部分：評估 I：從程式碼相似度到真實軟體任務（PDF 第 26-50 頁）

[PDF 第 26-27 頁的設定](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=26)承接第 2 部分的結尾。神經模型已經能產生程式，而評分方式之一是把程式與參考程式碼比較。接著課堂提出三個問題：程式碼的行為正確嗎？模型能不能利用回饋加以改進？它能不能在現有的 repo 中做到？

### 觀察 1：執行程式碼來檢查行為

在 [PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=29)，一個遞迴的階乘解法看起來與以迴圈撰寫的參考解法很不一樣，但對 `factorial(5)` 仍回傳 `120`。另一個候選與參考解法非常相似，迴圈卻漏掉最後一個因數，回傳了 `24`。相似度分數可能漏掉的差異，執行檢查能夠抓到。

**口頭說明：像人一樣寫程式，還是把任務解決。** 講者說，階乘範例也帶出一個在使用 Claude Code 與 Codex 等工具時值得重新思考的問題（[錄影，23:38](https://youtu.be/kx6314HoVPI?t=1418)）：你希望模型像人類開發者那樣寫程式，還是希望它解決問題？講者認為沒有單一的正確答案。講者舉的例子是大約一年前對 Claude Code 的抱怨：它加了太多 try/except 陳述式；講者轉述的假設是，強化學習設定下的後訓練獎勵了不讓錯誤浮現的行為，結果只是壓下錯誤，並沒有解決問題。講者形容這是一個鐘擺，在「針對人類程式風格與可讀性最佳化」和「針對解決問題最佳化」之間擺盪，兩邊都有很好的論點。

**HumanEval** 把這個想法用在 164 個獨立的 Python 任務上。模型根據含有 docstring 的提示詞補完函式，再由測試套件執行產生的程式碼。通過的解答滿足了受測的案例。至於能從中對這份實作再推斷多少，取決於測試套件的涵蓋範圍。[PDF 第 30-32 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=30) · [HumanEval 論文](https://arxiv.org/abs/2107.03374)

**口頭說明：Codex 先是模型，後來才是 harness。** 講者說這篇論文出自 2021 年，由 OpenAI 的作者撰寫（[錄影，25:24](https://youtu.be/kx6314HoVPI?t=1524)），並指出今天的 Codex 是程式開發 harness 的名稱，在 2021 年則是程式碼模型的名稱，HumanEval 就是隨它一起發布的基準測試。題目看起來像 LeetCode，相當簡單，數量也不多。依講者的說法，重大的轉折在於改以輸入／輸出配對實際執行來評分，而不是用 BLEU 式的相似度。

同一個提示詞，模型可以產生不同的候選。[PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=33)為這個情境介紹 `pass@k`。它問的是：取樣 `k` 個候選時，至少有一個通過的可能性有多高。在這個協定中，每個樣本都是全新的候選。下一節會改變設定，讓後面的動作可以使用先前的回饋。估計量請見[第 15 講](15-llm-as-judge-and-evaluation-infrastructure.md#passk-count-groups-with-at-least-one-success)。

**口頭說明：為什麼要取樣不只一次。** 講者說，作業中讓模型對同一題執行多次，原因並不是它是代理人（[錄影，26:29](https://youtu.be/kx6314HoVPI?t=1589)）；這種做法來自語言建模。符號方法接近確定性，神經方法則每次執行都會有變化，因此只產生一個解答，變異太大。作者為每一題產生許多解答，而 pass@k 的計算方式讓樣本順序不影響結果：依講者的描述，它是一種與順序無關的指標，衡量模型在 k 次 rollout 內解決任務的可能性。

### 觀察 2：讓模型在工作過程中使用回饋

[PDF 第 34-39 頁的對照](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=34)從評分單一的最終提交，轉向評估「撰寫、執行、修訂」的迴圈。**InterCode** 把程式碼視為動作，把執行結果視為觀察。在 SQL 範例中，單回合模型只提交一個命令；互動式模型則可以在回合預算內，利用命令回傳的內容決定接下來要嘗試哪個命令。

[![InterCode 比較 Single Turn、Try Again、ReAct 與 Plan and Solve，它們使用執行回饋與停止的方式各不相同](../resources/lecture-18/intercode-prompting-strategies.png)](../resources/lecture-18/intercode-prompting-strategies.png)

*John Yang et al.，[InterCode，Figure 2，PDF 第 6 頁](https://arxiv.org/pdf/2306.14898v3#page=6)。Single Turn 與 ReAct 兩個子圖出現在第 18 講 PDF 第 38-39 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**口頭說明：InterCode 必須自己打造什麼。** InterCode 取用現有的靜態單回合基準測試，給模型一個終端機，再於其上執行 ReAct 迴圈（[錄影，29:16](https://youtu.be/kx6314HoVPI?t=1756)）。講者以自身經驗表示，困難的地方在於接線：把模型呼叫接到終端機，在當時並不簡單，只是 Harbor 等以 Docker 為基礎的設定讓它如今看來理所當然。當時引入的基本元件包括 ReAct 迴圈、定義環境的 Dockerfile，以及作為該環境啟動的容器。

**課堂問答：如何獎勵多回合互動？** 講者從過程獎勵與結果獎勵的角度回答（[錄影，31:03](https://youtu.be/kx6314HoVPI?t=1863)）。結果獎勵只檢查最終解答好不好；過程獎勵還要求以正確的方式得到解答，例如為軌跡評分。在程式開發領域，目前為止結果獎勵比較普遍。講者的解釋是，過程獎勵在足夠強的強化學習壓力下會誘發奇怪的行為：如果依行數獎勵撰寫文件，模型就會寫上一整段來領獎勵。對於希望模型的程式碼可讀且像人寫的人，講者仍認為過程獎勵是個誘人的想法，但總結說現在大多是結果獎勵。

**課堂問答：關於設計獎勵的追問。** 有人接著追問，但字幕沒有收錄問題的內容。講者回答時以 τ-bench 作為這方面的例子（[錄影，33:04](https://youtu.be/kx6314HoVPI?t=1984)），並說它仍使用結果獎勵：檢視代理人所操作的資料庫，確認要求是否得到滿足；如果顧客想取消訂單，訂單的狀態就應該是已取消，這可以用單元測試表達。[τ-bench 論文（§3）](https://arxiv.org/html/2406.12045#S3)把獎勵定義為兩項都必須通過的檢查：對話結束時的資料庫必須符合標註的目標狀態；如果任務要求代理人提供資訊給使用者，代理人的回應中也必須包含該資訊。這兩項檢查評的都是結果。依講者的說法，τ-bench 沒有加上「十個回合內完成」或「對顧客友善」之類的要求。講者沒有在比較熱門的基準測試中看過這類要求，並推測人們不喜歡對「如何完成任務」規定過細的基準測試。

[PDF 第 40-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=40)的結果使用 InterCode 的 **Try Again** 設定，它給模型執行回饋，最多十個回合。GPT-4 的整體 Bash 成功率從單回合設定的 34.0% 提升到 Try Again 的 48.5%。圖表顯示，增益會隨模型、任務與回合預算而變。InterCode 另外評估了 ReAct 提示。這裡呈現的比較所測試的互動協定，除了提供回饋，也給了更多採取動作的機會。[InterCode 論文，§5](https://arxiv.org/html/2306.14898#S5)

**口頭釐清：這個設定為什麼叫 Try Again。** 講者回顧時說，Try Again 其實是 ReAct 設定的一個版本，只是名字取得不好（[錄影，34:39](https://youtu.be/kx6314HoVPI?t=2079)）。它之所以另有名稱，是因為模型得到了提示：模型會被告知解答不正確、應該繼續努力，但不會被告知程式碼是怎麼失敗的。講者補充，細心的審查者會認為這是一點資訊洩漏，有些不公平。在 [InterCode 論文 §4](https://arxiv.org/html/2306.14898#S4) 中，Try Again 的一次執行會持續到獎勵達到 1 或回合用完為止；在 ReAct 與 Plan & Solve 下，則由代理人自行決定何時停止，論文也把它們當成不同的策略分別回報。

**口頭說明：當時的模型還沒有為此受過訓練。** 由於增益確實存在，但離完全解決還很遠，講者得出的一項心得是：當時的模型還沒有完全準備好面對互動式設定（[錄影，35:37](https://youtu.be/kx6314HoVPI?t=2137)）。講者提到先前 SWE-bench 的客座演講，回憶打造 SWE-agent 時，必須大量調整提示詞與觀察，讓終端機輸出看起來更像對話，因為那些模型是以聊天模型的方式訓練的。依講者的說法，這類基準測試暴露了落差，促使前沿實驗室針對這種設定訓練模型，之後這個問題就消失了。

**口頭說明：早期的測試階段運算圖表。** 講者把「成功率對回合數」的圖解讀為早期的測試階段運算（test-time compute）圖表（[錄影，36:32](https://youtu.be/kx6314HoVPI?t=2192)）：給模型越多回合，表現會好多少？較弱的模型到某個點就趨於平坦，但講者覺得 GPT-4 的趨勢特別令人振奮；[InterCode 論文 §5](https://arxiv.org/html/2306.14898#S5) 也描述了成功率進入停滯的現象。講者認為，後來人們對以強化學習方法處理這類任務產生興趣，這樣的曲線可能是早期的靈感來源之一：如果模型在一百次 rollout 中有些能解決任務、有些不能，也許就能把它的權重往正確解答的方向移動。

### 觀察 3：把模型放進真實的 repo

[PDF 第 42-45 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=42)把任務從補完函式擴大到維護軟體。一個 repo 可能有龐大的 API 範圍、彼此相依的檔案，以及修補必須遵守的慣例。代理人必須先找到相關程式碼並理解周邊行為，才能進行編輯並加以檢查。

**口頭舉例：早期的代理人四處遊蕩。** 面對的是整個程式碼庫而不是單一檔案（[錄影，41:18](https://youtu.be/kx6314HoVPI?t=2478)），講者回憶，早期模型把軌跡的大部分（講者粗估為 90%）花在漫無目的地四處查看，卻找不到需要的東西。首先要找出正確的檔案，這稱為定位（localization），是補完函式時並不存在的子問題。

**SWE-bench** 把過去的 GitHub issue 與其已合併的 pull request 轉成評估任務。模型取得 issue，以及修正之前的 repo 快照。它產出修補，基準測試再對套用修補後的 repo 執行測試。**由失敗轉為通過**（fail-to-pass）的測試檢查目標行為，**維持通過**（pass-to-pass）的測試則檢查原本就正常的部分行為。歷史修正用來協助建構基準測試，而候選修補可以用不同的實作滿足測試而通過。[PDF 第 46-47 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46) · [SWE-bench 論文](https://arxiv.org/abs/2310.06770)

**口頭說明：選擇 SWE-bench 也是因為它能擴大規模。** 講者再次強調動機：找到一個自然存在、又符合設定的測試場域，是很大的優勢（[錄影，39:38](https://youtu.be/kx6314HoVPI?t=2378)）。以人工撰寫任務是可行的，講者說 Terminal-Bench 就是這麼做，也沒有什麼不對；但當時的 MMLU 與 SuperGLUE 等基準測試有數百到數千個任務，要手寫一千個會花非常久的時間。issue 與 pull request 的配對本來就自然存在，因此可以大規模地圍繞它們建立環境。講者認為，這個可擴展性的重點如今有點被忽略了。

[![SWE-bench 把 GitHub issue 與 repo 快照交給模型，再以單元測試檢查它的修補](../resources/lecture-13/swe-bench-overview.png)](../resources/lecture-13/swe-bench-overview.png)

*Carlos E. Jimenez et al.，[SWE-bench，Figure 1，PDF 第 1 頁](https://arxiv.org/pdf/2310.06770v3#page=1)，出現在第 18 講 PDF 第 46 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

[PDF 第 47 頁的 SymPy 範例](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=47)並列展示一個任務的各個部分。Issue 回報一個與單位矩陣有關的錯誤結果；測試修補寫明預期行為；標準修補（gold patch）則記錄歷史上的實作。模型的工作是從 issue 與程式碼庫推斷該如何修復，測試則用來評判它提交的內容。

[PDF 第 48-49 頁的資料集與早期結果](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=48)說明了規模上的躍升。最初的基準測試從 12 個 Python repo 取得 2,294 個任務。在第 49 頁的歷史表格中，Claude 3 Opus 在 46.56% 的任務中產生了可以套用的修補，但只解決了 3.79%。可以套用的修補，只表示它在機械層面上能對應到 repo 快照。「已解決」欄位衡量的則是修補後的程式碼是否通過基準測試的檢查。

**帶著走的重點：** [PDF 第 50 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=50)沿著一條演進路線走：從把產生的程式碼與參考程式碼比較，到評估在執行環境中完成的工作。HumanEval 改變了評分規則，InterCode 改變了模型在嘗試過程中可以使用的回饋，SWE-bench 則改變了任務的範圍。

**學習檢核：** 某個模型能寫出正確的獨立函式。在一項 repo 任務中，它產出的修補可以套用，但回歸測試失敗。這兩個結果各自確立了什麼？在提交之前，互動式迴圈能讓模型做些什麼？

<a id="part-4-coding-agents-and-harness-design-pdf-pages-51-73"></a>

## 第 4 部分：程式開發代理人與 harness 設計（PDF 第 51-73 頁）

**口頭說明：從 harness 設計到遞迴自我改進。** 在講者的時間軸中，2024 年是程式開發代理人 harness 誕生的一年（[錄影，43:48](https://youtu.be/kx6314HoVPI?t=2628)），當時大家在探索 harness 應該是什麼樣子、應該有哪些工具。2025 年的問題則是：如果把 harness 對準它自己，會發生什麼事（講者提到 Darwin Gödel Machine 與 Meta-Harness）？那一年也產生了許多可供模型學習的執行紀錄。講者把關於 RSI（遞迴自我改進，recursive self-improvement）的論點追溯到這裡：這些論點建立在程式開發代理人之上，先從遞迴改進最接近評估的 harness 層開始，再往回推進到後訓練，並出現 PostTrainBench 等評估，現在則推進到預訓練。在課堂的另一處，講者說這個詞歸根究柢是問：模型能不能做 AI 研究任務（[錄影，1:18:41](https://youtu.be/kx6314HoVPI?t=4721)），例如正確執行一次預訓練、修改演算法或資料以降低損失，或對模型進行後訓練，使它在某個基準測試上表現更好。

### 從檢索檔案到探索 repo

[PDF 第 51-53 頁的早期 SWE-bench 基準線](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=51)以檢索選出與 issue 相關的檔案，再把這些檔案提供給模型產生修補。在互動式設定中，模型可以循著一個檔案中的線索找到另一個檔案、檢視編輯的效果，或先執行測試，再決定下一步。

**口頭說明：檢索基準線為什麼很弱。** 這個基準線沿用 InterCode 的基礎設施，但並不是代理人式的做法（[錄影，46:07](https://youtu.be/kx6314HoVPI?t=2767)）。學生在作業一打造的代理人會把索引當作工具使用；這裡則不同，BM25 檢索只挑出與 issue 最相關的檔案，模型編輯一次就產生修補，沒有反覆修改的機會。講者回顧時稱它是非常弱的基準線。講者補充，最初的設定要求模型自己產生修補（[錄影，1:02:22](https://youtu.be/kx6314HoVPI?t=3742)），採用 `git diff` 印出的那種加減號格式，而這種格式很棘手；有了 SWE-agent，模型只要編輯檔案，diff 由系統代為取得。[SWE-agent 論文 §4](https://arxiv.org/html/2405.15793v3#S4) 同樣把這個基準線描述為先做 BM25 檢索，再要求模型直接產生修補檔。

[PDF 第 54-57 頁的原始終端機比較](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=54)探討：對早期以文字為基礎的代理人來說，發出 Bash 命令並回傳輸出，為什麼會有困難。傾印一個很長的檔案，可能擠掉有用的上下文；編輯命令即使成功，也可能什麼都不回傳。**SWE-agent** 把第 3 部分的互動式迴圈應用到 SWE-bench，並為模型重新設計命令與回饋。論文把這一層稱為**代理人與電腦介面（ACI）**。Harness 也可以管理更大範圍的執行迴圈，並決定哪些觀察要留在上下文中。[SWE-agent 論文](https://arxiv.org/abs/2405.15793)

**口頭舉例：把沒有輸出解讀成使用者沉默。** 把難得多的問題，也就是整個程式碼庫而非單一檔案，放進 InterCode 的設定之後，出現了新的失敗模式（[錄影，47:38](https://youtu.be/kx6314HoVPI?t=2858)）。`rm` 之類的命令不會印出任何東西；如果把空白輸出原封不動傳回去，以聊天方式訓練的模型會把它當成使用者什麼都沒說。講者回憶一份早期的執行紀錄：模型斷定使用者一定是不高興了，一直試圖刪除同一個檔案，十個回合之後還在自責。講者歸納的一般教訓是，把語言模型放進新的設定時，它通常缺少合適的動作，或無法正確吸收觀察；harness 則是「第一道防線」（[錄影，49:04](https://youtu.be/kx6314HoVPI?t=2944)），介入措施會先用在這裡。這裡的解法是明確說出沒有輸出；[SWE-agent 論文 §3](https://arxiv.org/html/2405.15793v3#S3) 給出的訊息是「你的命令已成功執行，沒有產生任何輸出」（Your command ran successfully and did not produce any output）。

### 讓編輯與搜尋結果更容易解讀

**[帶有回饋的編輯，PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=58)。** 顯示編輯位置周圍受影響的區域。如果提議的編輯會引入語法錯誤，就說明錯誤發生在哪裡，並讓原始檔案保持不變，使模型可以重試。

[![SWE-agent 比較只用 shell 的編輯、專用的編輯命令，以及會拒絕語法錯誤的編輯命令](../resources/lecture-18/swe-agent-edit-interfaces.png)](../resources/lecture-18/swe-agent-edit-interfaces.png)

*John Yang et al.，[SWE-agent，Figure 6，PDF 第 7 頁](https://arxiv.org/pdf/2405.15793v3#page=7)，改編後出現在第 18 講 PDF 第 58 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**口頭說明：編輯器為什麼需要 linter。** 沒有編輯器時，模型必須在終端機中用 `sed` 編輯檔案（[錄影，49:36](https://youtu.be/kx6314HoVPI?t=2976)）。這是一個尋找並取代的命令，對空白與分隔符號非常挑剔，而當時的模型既不擅長 Bash，也沒有受過從長檔案中準確取出正確部分的訓練。改用接受起始行、結束行與取代文字的編輯命令後，編輯更常成功，但模型會搞不清楚結束行是否包含在內，這種混淆又引入新的 bug。因此才有了 linter：它在編輯後的檔案上執行，擋下會引入錯誤的編輯，並告知模型。講者也回憶了這個設計的失敗模式：有一條軌跡連續出現 17 個右大括號，模型一再犯同樣的錯。

**[摘要搜尋結果，PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=59)。** 如果結果集放得下，就在一次回應中回傳所有符合項目及其檔案位置；如果太多，就要求模型縮小查詢範圍。相較於逐一瀏覽符合項目，這樣可以節省回合。

[![SWE-agent 比較只用 shell 的搜尋、逐筆翻閱符合項目，以及符合項目的摘要清單](../resources/lecture-18/swe-agent-search-interfaces.png)](../resources/lecture-18/swe-agent-search-interfaces.png)

*John Yang et al.，[SWE-agent，Figure 5，PDF 第 7 頁](https://arxiv.org/pdf/2405.15793v3#page=7)，改編後出現在第 18 講 PDF 第 59 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**[管理觀察歷史，PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=60)。** 投影片顯示：較舊的觀察被摺疊起來，舊的格式錯誤從模型的上下文中移除，命令沒有輸出時則提供明確訊息。目的是避免先前的錯誤遮蔽下一個動作所需的證據。

**口頭說明：把錯誤留在上下文中，還是移除？** 講者提出一個關於記憶管理的設計問題（[錄影，52:49](https://youtu.be/kx6314HoVPI?t=3169)）：如果模型採取了錯誤動作，之後又恢復過來，錯誤與恢復過程該不該留在上下文中？講者說明了兩邊的論點：保留下來，模型可以回頭參考，知道自己在那裡犯過錯；移除則可以避免模型過度擬合這種模式，彷彿正確做法就是先犯錯再更正。講者說，模型已經進步很多，這不再是問題，但這類設計選擇正是會內建到 harness 裡的東西。

語法檢查可以避免無效的編輯成為下一個動作的起點。基準測試仍需要行為測試，才能知道修復是否有效。

### 比較 harness 的改動並檢視執行紀錄

在 [PDF 第 61 頁的 SWE-bench Lite 歷史比較](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=61)中，GPT-4 Turbo 使用檢索基準線時解決 2.67% 的任務，使用附有示範的純 shell 代理人時為 11.00%，使用 SWE-agent 時為 18.00%。這張表比較的是完整的設定。[PDF 第 62 頁的消融實驗](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=62)則每次只改變一個元件，看哪些介面選擇有影響。在該設定中，以逐筆搜尋取代摘要式搜尋，解決率從 18.0% 降到 12.0%；回傳整個檔案而非 100 行的視窗，則降到 12.7%。這些結果只適用於受測的模型、基準測試與介面。

**口頭說明：完整基準測試的數字。** 講者引用的是完整基準測試，而不是 Lite 子集（[錄影，53:50](https://youtu.be/kx6314HoVPI?t=3230)）：同一個模型在 2,294 個問題中，解決的比例從 1.31% 提升到 12.47%，與 [SWE-agent 論文](https://arxiv.org/html/2405.15793v3) Table 1 中完整 SWE-bench 欄位的數字相符（RAG 1.31%，SWE-agent 12.47%）。那是 2024 年初，Devin 剛推出不久，講者認為這是程式開發代理人真正起飛的時刻。

**口頭說明：視窗不能太小，也不能太大。** 談到檔案檢視器的消融實驗時，講者說當時存在一個「剛剛好」的數字（[錄影，55:05](https://youtu.be/kx6314HoVPI?t=3305)）：只顯示檔案的一小部分並不夠，但模型如果把上千行的檔案整個印出來，會讓自己難以負荷。講者指出，現在的模型會在自己的命令中做同樣的決定，先計算檔案有幾行，或用 `head` 和 `tail` 只印出一段。講者的解讀是：模型在 harness 上做過後訓練之後，harness 層級的設計決策最後會變成模型自身的行為。

**課堂問答：如何正確執行主要實驗與消融實驗？** 字幕中學生的用詞辨識不清，但講者重述了問題（[錄影，56:50](https://youtu.be/kx6314HoVPI?t=3410)）並回答：先做主要實驗；代理人實驗要執行三到五次，讓讀者看到重跑時的變動有多大。消融實驗則是以有意義的方式改變主要設定，可以在測試集的一部分或全部上執行。講者說，這些消融實驗使用較小的子集，純粹是因為完整資料集太貴；依講者的記憶，它們是在約 300 個任務的子集上執行五次，以證明增益並非偶然。[SWE-agent 論文 §4](https://arxiv.org/html/2405.15793v3#S4) 說明，消融實驗與分析是在 SWE-bench Lite 上進行，該子集有 300 個實例。

[PDF 第 63 頁的執行紀錄分析](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=63)統計成功的執行在不同時間點使用了哪些命令。對於未解決的執行，則以語言模型標記失敗類型，例如實作不正確，或編輯後未能恢復。這些是從軌跡中得出的診斷標籤。除了整體解決率之外，它們還有助於說明該往哪裡調查。

**口頭說明：第一個回合顯示了什麼。** 講者推薦做軌跡分析（[錄影，58:25](https://youtu.be/kx6314HoVPI?t=3505)），用來確認任務值得研究，以及模型是在有條理地做事，而不是隨機行動。在這些執行中，第一個回合通常是兩者之一：以搜尋找出問題所在，或使用 `create`，這是用來建立新檔案的簡寫命令。後者之所以出現，是因為有些 issue 附有重現用的程式碼，模型會把它放進新檔案並執行，以重現問題；[SWE-agent 論文 §5.2](https://arxiv.org/html/2405.15793v3#S5) 同樣指出，軌跡一開始不是 `create`（重現），就是 `find_file`/`search_dir`（定位）。講者也提出一個未解問題：約 2,000 個軌跡檔案時還能這樣分析，但如果評估或訓練每天產生數百萬次 rollout，該如何大規模監控軌跡？這不只關乎能力，也關乎安全。

### 後來的系統移動了模型與 harness 之間的界線

[PDF 第 64-73 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=64)比較了幾種做法，差異在於工作流程有多少是固定的、執行時做多少搜尋，以及提供哪些工具。

| 系統 | 改變了什麼 |
| --- | --- |
| [AutoCodeRover，PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=66) | 限制模型搜尋程式碼庫、定位問題的方式。 |
| [OpenHands，PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=67) | 以更廣泛的工具組與涵蓋更多任務類型的評估，擴充互動式程式開發。 |
| [Agentless，PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=68) | 把高層次的順序固定為定位、修復，再驗證。模型仍在這些階段內發揮作用。 |
| [SWE-search，PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=69) | 投入更多運算，探索其他軌跡，並從死路回溯。 |
| [mini-SWE-agent，PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=70) | 使用以 Bash 為中心的小型鷹架（scaffold），測試能力強的模型在更簡單的介面下能做到多少。 |
| [live-SWE-agent，PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=71) | 讓模型在執行任務途中，遇到需要時自行建立工具。 |

**口頭說明：計畫要規定到什麼程度。** SWE-agent 把計畫交給模型（[錄影，1:00:42](https://youtu.be/kx6314HoVPI?t=3642)）：系統不會告訴它要先重現還是先搜尋，而是給它一個終端機，由它決定。以工作流程為基礎的系統則會告訴模型每個階段該做什麼。緊接在 SWE-agent 之後出現的 AutoCodeRover 採取工作流程的立場；依講者的摘要，它的前提是模型還沒有能力決定整體計畫，但只要給對資訊，就能完成特定的事。講者說，當時對此有些爭論，而隨著模型進步，以代理人為基礎的系統變得流行得多。

**口頭說明：程式開發代理人就是通用代理人。** 講者認為，OpenHands 展示了 harness 層可以建立多少基礎設施（[錄影，1:03:08](https://youtu.be/kx6314HoVPI?t=3788)），包括串接網頁瀏覽與影像檢視等工具的管道。給模型新工具，就能看出它可以用來做什麼，而這又促成了超出原始範圍的基準測試；講者舉的例子是 SWE-bench Multimodal，其中的 issue 是視覺性的。這暗示程式開發代理人就是通用代理人，因為許多種基準測試都能帶進終端機場景；講者說，這個想法在過去兩年已經得到印證。

**口頭說明：如果只讀一篇工作流程論文。** 關於工作流程取向，如果只讀一篇論文，講者會選 Agentless（[錄影，1:04:54](https://youtu.be/kx6314HoVPI?t=3894)）。它出自 UIUC 由 Lingming Zhang 帶領、具有程式語言研究背景的團隊；講者覺得有意思的地方，在於它把較傳統的程式語言技術帶進管線。講者認為 Agentless 表現非常好（[錄影，1:06:00](https://youtu.be/kx6314HoVPI?t=3960)），而且 OpenAI 有很長一段時間都以這類限制解題空間的工作流程取向來執行其推理模型，而不是使用代理人式的 harness。講者補充，這種做法後來逐漸式微，取而代之的是介入更少的 harness。

**口頭說明：推論階段的 pass@k。** 講者把 SWE-Search 與 CodeMonkeys 和 pass@k 連結起來（[錄影，1:06:30](https://youtu.be/kx6314HoVPI?t=3990)）：如果模型在多次 rollout 中至少有一次能解決任務，就在推論時產生許多 rollout，再加上一個從中挑選的步驟。講者介紹 CodeMonkeys 時提到它的 Stanford 作者；[CodeMonkeys 論文](https://arxiv.org/abs/2501.14723)是 Stanford 與牛津大學的合作成果。使用這個類比時，挑選步驟需要小心。只要有任何候選通過，pass@k 就算任務已解決，論文把這稱為涵蓋率（coverage）。但系統仍必須在看不到基準測試判定的情況下提交一份編輯，因此 CodeMonkeys 會以模型撰寫的測試投票，再執行一條專門用來挑選的軌跡（[§2.3](https://arxiv.org/html/2501.14723#S2.SS3)）。論文回報，在 SWE-bench Verified 上的涵蓋率為 69.8%，而它實際提交的編輯解決了 57.4% 的 issue，因此挑選後的結果低於涵蓋率。依講者的說法，這些論文顯示，花在一個問題上的測試階段運算與 token 越多，表現就越好，而這自然會引出嘗試後訓練的想法。

**口頭說明：模型吸收了 harness。** 講者描述過去一兩年出現回歸簡單的趨勢（[錄影，1:07:51](https://youtu.be/kx6314HoVPI?t=4071)）。人們曾擔心，帶有特定工具與提示詞的 harness 可能只對某一系列的模型過度擬合。講者認為，前沿實驗室內部的情況是：他們希望模型搭配任何人的 harness 都能運作良好，因此讓模型透過許多不同的 harness 解決同樣的問題，藉此做後訓練。講者認為，結果就是模型逐漸吸收了 harness：harness 是針對模型不擅長之處的權宜措施，一旦足夠的後訓練消除了弱點，harness 就能簡化。講者說，對程式開發代理人而言，能寫 Bash 並連上網際網路的模型，就已經擁有大部分所需的東西（[錄影，1:11:24](https://youtu.be/kx6314HoVPI?t=4284)）。

**口頭說明：兩個小型 harness 說明了什麼。** 講者介紹 mini-SWE-agent 時說，它是 SWE-agent 的直系後代，證明 harness 可以只有約 100 行，既簡單又能自訂（[錄影，1:11:40](https://youtu.be/kx6314HoVPI?t=4300)），並指出現在有許多基準測試使用它。Live-SWE-agent 則是在 mini-SWE-agent 上加一條指示：如果模型發現自己需要某個工具，例如因為一直重複同樣的動作，就應該寫一個腳本，把好幾個回合的工作一次做完。[Live-SWE-agent 論文](https://arxiv.org/abs/2511.13646)把這描述為修改初始提示詞，並在每次環境回饋之後附加一則反思訊息，而不改變代理人迴圈。講者說它的表現優於 mini-SWE-agent，並解讀為一種跡象：打造工具可能不需要人類的歸納偏誤（inductive bias）。

**帶著走的重點：** [PDF 第 72-73 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=72)描述模型與鷹架一起進步。介面設計可以幫助模型完成過去難以應付的任務。隨著模型進步，它們也許能處理以往需要專門介面的工作。請在你在意的任務上比較模型與 harness 的組合。

**學習檢核：** 某個代理人花了好幾個回合逐頁翻閱搜尋結果，然後提交了帶有語法錯誤的編輯。SWE-agent 的哪兩項設計選擇能處理這些問題？在模型與任務固定的情況下，你會如何測試每項改動的效果？

## 第 5 部分：評估 II：較新的基準測試衡量什麼（PDF 第 74-82 頁）

### 更好的評估會揭露新的缺口

[PDF 第 74-75 頁的循環](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=74)從找出目前的代理人難以應付的真實任務開始。研究人員大規模建立類似的環境與任務，用於後訓練。代理人進步之後，新的評估再去尋找先前的評估沒有測到的能力。訓練任務所需的技能可以與評估相似，但評估實例必須保留在訓練之外。請見[第 13 講關於把測試回饋與最佳化分開的說明](13-evaluation-fundamentals-and-benchmark-design.md#honest-keep-testing-distinct-from-optimization)。

[PDF 第 76 頁的時間軸](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=76)把 HumanEval、SWE-bench 各種變體與 Terminal-Bench 各版本，和各代模型並列。請把它當成「當時使用哪些評估」的歷史來讀。各列代表不同的任務與協定，因此並不構成一條連續的表現尺度。

**口頭說明：程式開發評估還有空間嗎？** 講者說，基本的 GitHub issue 任務場景已經「接近解決」（[錄影，1:13:45](https://youtu.be/kx6314HoVPI?t=4425)），並提問程式開發評估是否還有空間（[錄影，1:14:08](https://youtu.be/kx6314HoVPI?t=4448)）。講者的答案是有，不過現在要想出好問題困難得多，因為模型在許多方面已經超越人類。講者認為這條時間軸顯示各項評估是在何時出現在模型卡上，並由此給出建議：想在接近前沿的地方工作的人，從打造一個好的評估著手是不錯的起點。

<a id="compare-benchmarks-by-the-work-they-ask-agents-to-do"></a>

### 依照基準測試要求代理人做的工作來比較

**[更廣泛的 repo 修復，PDF 第 77 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=77)。** SWE-bench Verified 使用經人工驗證的子集，其他後續工作則擴大了涵蓋的語言、repo 或 issue 類型。投影片也提到蒐集新任務的工作。

**[終端機工作，PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=78)。** Terminal-Bench 涵蓋一組精選的命令列任務，範圍不限於編輯 repo。代理人在準備好的環境中工作，再由各任務專屬的測試檢查結果。請見[第 10 講關於 Terminal-Bench 與 Harbor 的說明](10-evaluating-agents-terminal-bench-and-harbor.md)。

[![Terminal-Bench 提供指示與容器給代理人，再以任務專屬的測試檢查成果](../resources/lecture-13/terminal-bench-overview.png)](../resources/lecture-13/terminal-bench-overview.png)

*Mike A. Merrill et al.，[Terminal-Bench，Figure 2，PDF 第 3 頁](https://arxiv.org/pdf/2601.11868v1#page=3)，出現在第 18 講 PDF 第 78 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**口頭說明：Terminal-Bench 的任務如何改變。** 講者認為是 Terminal-Bench 引入了版本化（[錄影，1:15:29](https://youtu.be/kx6314HoVPI?t=4529)），也就是把基準測試視為持續演進、需要修補漏洞的東西，例如獎勵作弊或任務本身的問題。它是人工策劃的；講者認為，手寫題目在未來能走多遠仍有爭議，並說就連 Terminal-Bench 現在也更偏向與 AI 共同設計任務。講者鼓勵大家比較第一版與後來的版本（提到第 2 版與第 4 版），並回憶第一篇論文中有一張表顯示軟體工程問題占多數，後來的版本則較少是「為了更好的軟體而做軟體」（[錄影，1:16:49](https://youtu.be/kx6314HoVPI?t=4609)），更多是在測試模型能否處理大型產物。講者提出的論點是：任何以數位形式存在、能透過程式碼接觸到的產物，都可能成為評估，而程式碼就是動作空間；講者舉的例子包括用 Blender 製作的影片、一幅畫，以及從零打造的 Mac app。

**[ML 工程與研究，PDF 第 79 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=79)。** MLE-bench 為離線 Kaggle 任務的提交評分；PaperBench 評估重現研究的嘗試；PostTrainBench 給代理人一個基礎模型，衡量它在運算預算內透過後訓練能達到什麼成果。

**[打造程式，PDF 第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=80)。** Commit0 提供起始 repo，並檢查完成的函式庫是否通過測試。NL2Repo 評估 repo 的生成。ProgramBench 提供可執行檔與文件，再檢查代理人重新實作的行為。

[![ProgramBench 把程式及其文件交給代理人，再比較原始程式與代理人實作的行為](../resources/lecture-18/programbench-overview.png)](../resources/lecture-18/programbench-overview.png)

*John Yang et al.，[ProgramBench，Figure 1，PDF 第 1 頁](https://arxiv.org/pdf/2605.03546v1#page=1)，出現在第 18 講 PDF 第 80 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**口頭說明：從評測 vibe coding 到大型產物。** 講者個人喜歡「從零開始寫程式」這一系列工作（2024 年的 Commit0、2025 年的 NL2Repo、2026 年的 ProgramBench）（[錄影，1:19:09](https://youtu.be/kx6314HoVPI?t=4749)），它們以逐漸提高的難度，探問模型能否從零寫出一個程式碼庫。最初的動機是想知道 vibe coding 能不能做成基準測試。講者現在的解讀是，ProgramBench 暗示：只要能以程式碼表示，模型或許就能創造各種大型產物。

**[資安評估，PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=81)。** CyBench 與 CyberGym 在基準測試環境中衡量模型執行資安任務的能力。它們的分數所回答的問題，與一般 repo 修復的分數不同。

**口頭說明：為什麼資安適合競爭式評估。** 講者喜歡資安領域的競爭成分（[錄影，1:20:04](https://youtu.be/kx6314HoVPI?t=4804)）：評估可以不使用單元測試指標，而是讓模型互相對抗，一方維護網站，另一方攻擊它。課程在幾週前討論過，競爭式評估飽和的速度慢得多；講者認為資安具有一部分這樣的特質。

**[發現並修復 bug，PDF 第 82 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=82)。** SWE-sweep 與 SWEeper-Bench 把找出具體 bug 的工作留給代理人。圖中比較了主動尋找問題，以及從他人已回報的 issue 開始這兩種情況。

[![SWE-sweep 讓代理人探索一個 repo，並要求它針對發現的任何 bug 提交修補](../resources/lecture-18/swe-sweep-overview.png)](../resources/lecture-18/swe-sweep-overview.png)

*Kilian Lieret et al.，[SWE-sweep，Figure 1，PDF 第 2 頁](https://arxiv.org/pdf/2611.35250v1#page=2)，出現在第 18 講 PDF 第 82 頁。依 [CC BY 4.0][cc-by-4] 授權重複使用。由原論文裁切並轉為點陣圖。*

**口頭說明：把主動性納入任務。** 講者介紹同事的論文 SWE-sweep，說它是 SWE-bench 風格的基準測試，題目經過審核，確保在沒有問題敘述的情況下，合理期待模型能找出問題（[錄影，1:20:50](https://youtu.be/kx6314HoVPI?t=4850)），因此模型必須自己到程式碼庫裡尋找。[SWE-sweep 論文](https://arxiv.org/html/2611.35250v1)建立了自己的資料集：從 22 種語言的 100 個 repo 蒐集 issue 與 pull request 配對，讓每個任務從同時存在最多 bug 的 commit 開始，而且不向代理人透露任何 bug 的位置、描述或測試。講者對目前實務的描述是：模型像一匹勞役馬，人們用一個接一個的提示詞推著它往前走。講者提出的未解問題是：如何打造動機充分的主動式評估，讓「決定該修什麼」成為問題的一部分。

這些任務的差別在於代理人一開始拿到什麼，以及驗證器能觀察到什麼。在 SWE-bench 中，issue 已經描述了症狀。在 SWE-sweep 中，發現問題就是任務的一部分。在 ProgramBench 中，可執行檔提供了代理人必須重現的行為範例。受測行為與你打算委派的工作相符時，基準測試分數最有用。

### 課堂回顧

[PDF 第 83-84 頁的結尾摘要](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=83)把三項改變串連起來。測試讓程式行為成為評估的核心。互動式環境讓模型能在提交前使用回饋。Repo 與終端機任務則擴大了可用來評量代理人的工作範圍。Harness 與模型一起進步；當先前的測試能提供的資訊變少，基準測試也隨之擴展。

**帶著走的重點：** 閱讀程式開發代理人的結果時，要問：代理人拿到了什麼、它能如何行動與修訂，以及什麼證據算是完成。這些細節決定了分數能支持什麼結論。

**學習檢核：** 某個團隊希望代理人檢視一個陌生的程式碼庫，並修復還沒有人回報的問題。哪一類基準測試最接近這項工作？如果代理人還要根據文件打造新的命令列工具，你需要另外衡量什麼？

## 實務連結

**實務延伸：** 以下貢獻者案例，把這一講關於 harness 設計與驗證的問題應用到程式開發工作流程。

| 課程概念 | 案例與證據 | 帶回自己系統的問題 |
| --- | --- | --- |
| 把實作嘗試與驗收檢查分開。 | [程式開發代理人的驗證關卡](../field-notes/agent-pipeline-verification-gates.md)：執行分階段開發管線並獨立重新驗證的第一手經驗。筆記回報了事件與設計選擇，沒有對這些關卡做對照比較。 | 撰寫程式的代理人說修補已經完成時，harness 或另外的驗證器應該直接檢查什麼？ |
| 用已知結果來評估 harness 的改動。 | [用刻意植入的缺陷測試程式碼審查規則](../field-notes/code-review-rules-planted-defects.md)：以一個小型測試樣本，比較審查規則的不同版本，其中有七個已知問題。結果顯示審查發現的分流與重複方式有所改變，但關於召回率的證據有限。 | 哪些結果能區分「更會找出缺陷」與「更會回報同樣的缺陷」？ |
| 以觀察到的行為作為重寫的參考。 | [黑箱契約測試](../field-notes/black-box-contract-tests-as-an-oracle.md)描述一次服務重寫的第一手經驗。團隊對舊服務與重寫後的服務執行同一套契約測試。測試套件涵蓋選定的行為，底層紀錄則不公開。 | 在代理人開始實作替代服務之前，你會從原服務擷取哪些回應與副作用？ |

接著可以前往[檢查改進是否有效](../STUDY_GUIDE.md#checking-an-improvement)，做相關的評估練習。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture18.pdf
[lecture-video]: https://www.youtube.com/watch?v=kx6314HoVPI
[cc-by-4]: https://creativecommons.org/licenses/by/4.0/
