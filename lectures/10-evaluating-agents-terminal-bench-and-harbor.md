# 第 10 講：用 Terminal-Bench 與 Harbor 評估代理人

**課程教材：** [第 10 講投影片][lecture-slides] | [第 10 講影片][lecture-video] | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 45 分鐘。**建議先讀：** [第 4 講：工具使用](04-tool-use.md)與[第 5 講：框架與編排](05-frameworks-and-orchestration.md)。

**客座講者：** Ryan Marten 與 Alex Shaw（Laude Institute），Terminal-Bench 的共同創造者。課程時程表把這堂課列為「客座演講：Terminal-Bench」。

**課程讀物：** [Terminal-Bench 專案網站](https://www.tbench.ai/)（排行榜、任務與 harness）；Merrill et al., [Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868), ICLR 2026。

[PDF 第 1 頁的標題投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=1)將這場演講命名為「EVALUATING AGENTS」（評估代理人），副標題是「TERMINAL-BENCH AND HARBOR」，日期為 2026 年 10 月 26 日。以下七個學習部分依照演講的順序排列：從演繹式開發到歸納式開發；從規格到評估；以 Terminal-Bench 為例；從 Terminal-Bench 到 Harbor；撰寫任務；評估與 rollout 基礎設施；維護基準測試。這份投影片沒有議程頁。前四個部分各從引入新主題的投影片開始，第 5 到第 7 部分則對應第 55 頁和第 58 頁路線圖投影片上的三個階段（見[第 6 部分](#a-roadmap-for-building-evals)）。七個部分的草稿都已寫在下方。

相關閱讀：[第 4 講：工具使用](04-tool-use.md)；[第 5 講：框架與編排](05-frameworks-and-orchestration.md)；[第 9 講：最佳化](09-optimization.md)；[第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)；[第 12 講：資料選擇與品質](12-data-selection-and-quality.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)；[獎勵作弊與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md)；[代理人 harness 設計](../concepts/agent-harness-design.md)。

<details>
<summary>本頁如何標註資料來源</summary>

以下投影片連結使用 PDF 頁碼。

</details>

## 第 1 部分：從演繹式開發到歸納式開發（PDF 第 2-22 頁）

### 軟體工程的興起：由人撰寫規則

演講先以「軟體工程的興起」為題，簡短回顧歷史（[PDF 第 2 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=2)）。每張介紹年代的投影片後面，都接著一行範例：

| 投影片上的年代 | 下一張投影片的範例 |
| --- | --- |
| 「1940 年代：直接為 CPU 撰寫數字指令」（[PDF 第 3 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=3)） | `48 83 C0 05`（[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=4)） |
| 「1950 年代初期：撰寫組合語言」（[PDF 第 5 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=5)） | `add rax, 5`（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=6)） |
| 「1950 年代晚期：撰寫高階程式碼」（[PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=8)） | `x += 5`（[PDF 第 9 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=9)） |

**CPU** 是執行程式指令的處理器。最早，程式設計師直接用數字寫這些指令。**組合語言**（assembly）為每道指令取一個簡短的名稱，例如 `add`；**高階程式碼**則讓程式設計師使用具名變數和熟悉的運算子。每走一步，程式設計師就離機器本身的編碼更遠一些。

**實務延伸：** 在 x86-64 處理器上，位元組 `48 83 C0 05` 就是 `add rax, 5` 的機器碼形式，作用是把暫存器 `rax` 加 5。**暫存器**（register）是 CPU 內部一個容量小、速度快的儲存位置。這樣看來，三個範例是同一個「加 5」步驟在三種層次上的寫法：機器碼、組合語言和高階語言。投影片並沒有說這些範例等價。此外，x86-64 處理器家族遠比 1940 和 1950 年代晚出現，所以這些範例是用現代程式碼呈現各年代的程式設計風格，而不是當時的程式碼。

這一節穿插了三張引言投影片，前兩張勾勒出那個時代。在組合語言與高階語言的投影片之間，引用了 John Backus 的話：「在無拘無束的 1950 年代，許多程式設計師開始把自己視為祭司階層的一員，守護著凡夫俗子遠遠無法理解的技藝與奧祕。」（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=7)）。另一段引言出自 C.A.R. (Tony) Hoare 1969 年的論文 *An Axiomatic Basis for Computer Programming*，提供了這個部分的關鍵詞：「電腦程式設計是一門精確科學，因為程式的所有性質，以及在任何給定環境中執行它的所有後果，原則上都能單憑演繹推理（deductive reasoning），從程式本身的文字中得知。」（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=10)）。

下一張投影片把這種模式命名為**演繹式技術創造**（deductive technology creation），並概括為「規則 + 輸入 → 輸出」：人把規則寫成程式碼，程式再把規則套用到新的輸入（[PDF 第 11 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)）。演繹推理是從已知規則推導出結果。在這裡，規則就是程式，所以照 Hoare 的說法，讀程式就能知道它會做什麼。

第三張引言投影片以 1954 年 IBM FORTRAN 初步報告中的一項預測為這一節作結：「FORTRAN 應能幾乎完全消除寫程式與除錯的工作。」（[PDF 第 12 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=12)）。FORTRAN 是早期的高階程式語言。投影片只列出這項預測，沒有加上評論。

### 機器學習的興起：由訓練推導規則

下一節的標題是「機器學習的興起」（[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=13)）。開頭是一張螢幕截圖，內容是 Chris Anderson 2008 年的文章 "The End of Theory: The Data Deluge Makes the Scientific Method Obsolete"（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=14)）。畫面上看得到的節錄引用統計學家 George Box 的話：「所有模型都是錯的，但有些很有用。」接著說，過去似乎只有模型能夠「一致地，儘管並不完美地」解釋我們周遭的世界，最後補上一句：「直到現在。」投影片只呈現標題和節錄，沒有加上評論。

**歸納式技術創造**（inductive technology creation）把先前的公式反過來：「輸入 + 輸出 → 規則」。人提供範例（資料與標籤），由訓練推導出規則，這些規則就構成模型（[PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=15)）。歸納推理是從範例推導出一般規則。

| | 演繹式（[PDF 第 11 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)） | 歸納式（[PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=15)） |
| --- | --- | --- |
| 投影片上的公式 | 規則 + 輸入 → 輸出 | 輸入 + 輸出 → 規則 |
| 人提供什麼 | 寫成程式碼的規則 | 範例：資料與標籤 |
| 過程產生什麼 | 新輸入對應的輸出 | 規則，以訓練好的模型呈現 |

[PDF 第 16 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=16)把這項對比畫成兩種生命週期：

- **SWE 生命週期**標示為演繹式，只朝一個方向前進：規格 → 實作 → 測試 → 部署。SWE 是軟體工程（software engineering）的縮寫。
- **ML 生命週期**標示為歸納式，順序是目標 → 評估 → 實驗 → 最佳化。一個標著「iterate」（反覆改進）的箭頭從最佳化回到評估。

在 ML 生命週期中，評估緊接在目標之後，早於任何實驗，而且迴圈每走一遍都會回到評估。在 SWE 生命週期中，測試則排在實作之後。

![軟體工程生命週期單向前進，從規格到實作、測試與部署。歸納式生命週期從目標到評估、實驗與最佳化，並有一個反覆改進的箭頭從最佳化回到評估。](../resources/lecture-10/development-lifecycles.svg)

*依 [PDF 第 16 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=16)和 [PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)的生命週期圖重繪，採用第 22 頁的標籤。*

<a id="agents-continue-the-progression"></a>

### 代理人延續這個演進

一張只有一行字的投影片延伸了這個序列：「軟體 → 機器學習 → LLM → 代理人」（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=17)）。接著引用 Claude Shannon 的話：「我最深切的夢想，是有朝一日打造出一台真正會思考、會學習、能與人溝通，並以相當精細的方式操控環境的機器。」（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=18)）。

演講隨後提出主張：「所有數位技術的開發都正在變成歸納式」（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=19)）。[PDF 第 20 頁的清單](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=20)列出三種事物，以及各自的開發方式：

1. 模型：從資料中學習而來。
2. 代理人：透過評估開發而來。
3. 軟體：由代理人產生。

François Chollet 的一則貼文把同樣的想法套用到程式碼：「代理式寫程式是機器學習的一種形式。產生的程式碼最好當成黑箱產物看待，它的行為與泛化能力應該透過實證評估來管理，就像對待任何機器學習模型一樣。」（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=21)）。所謂**黑箱**（blackbox），就是只看輸入和輸出來判斷，不依賴對內部運作的了解。

生命週期圖在 [PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)再次出現，但換了標籤。上排現在是「舊的 SWE 生命週期」，歸納式那一排則是「模型、代理人與軟體的開發生命週期」。換上新標籤後，第 16 頁為 ML 畫的評估迴圈就適用於模型、代理人，以及代理人撰寫的軟體。第 9 講「用代理人做最佳化」的範例同樣會執行實驗並由評估來評判，其總結也把評估視為關鍵控制點（[第 9 講](09-optimization.md#why-the-evaluation-becomes-the-critical-control)）。

**帶著走的重點：** 演講對比了兩種開發方式。演繹式開發由人撰寫規則，再由程式套用規則；歸納式開發由人提供範例或目標，再由訓練或反覆改進產生行為。演講把代理人，以及代理人撰寫的軟體，歸在歸納式這一邊；在這一邊，評估位於反覆改進迴圈的中心。

**學習檢核：** 比較 PDF 第 11 頁和第 15 頁的公式。哪個元素從輸入端移到了輸出端？在 PDF 第 22 頁的圖中，反覆改進的箭頭回到哪個階段？這對開發代理人時該把力氣花在哪裡有什麼啟示？

## 第 2 部分：從規格到評估（PDF 第 23-28 頁）

### 以規則還是以輸出作為事實依據

下一個概念獨占一張投影片：「以規則還是輸出作為事實依據（source of truth）」（[PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=23)）。接著兩張程式碼投影片，用一個擷取電話號碼的 Python 函式來說明。在 [PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=24)，規則是一個**正規表達式**（regular expression），也就是用來比對文字的樣式。這個樣式比對三位數字、一個連字號、三位數字、一個連字號，再加四位數字。[PDF 第 25 頁的 LLM 版本](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=25)以 diff 呈現同一個函式的修改，刪除的行是紅色，新增的行是綠色：

```diff
 def extract_phone_number(text):
-    match = re.search(r"\d{3}-\d{3}-\d{4}", text)
-    return match.group()
+    response = OpenAI().responses.create(
+        model="gpt-5.5",
+        input=f"Extract the phone number:\n\n{text}",
+    )

     return response.output_text
```

投影片沒有為最後一行 `return response.output_text` 標上顏色，但第 24 頁的版本並沒有這一行；它是 LLM 版本新增的。兩個版本中，`main()` 都以「My number is 555-123-4567」這段文字呼叫該函式。

對照第 23 頁的標題來看，兩個版本把事實依據放在不同的地方。第一個版本把規則寫了下來：讀樣式就能確切知道哪些字串會符合。第二個版本沒有寫下任何規則。函式會回傳模型對每個輸入產生的任何結果，所以要了解它的行為，就得拿輸入實際執行，再檢查回傳的內容。

<a id="specification--evaluation"></a>

### 規格 → 評估

三張簡短的投影片點出後果。「規格 → 評估」（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=26)）為這項轉變命名。在第 22 頁的圖中，規格是舊生命週期的第一個階段，評估則是新迴圈不斷回到的階段。「制定規格的人 = 軟體工程師」（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=27)）把撰寫規格的人等同於軟體工程師。「評估的人 = ？」（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=28)）問的是評估這一邊由誰扮演對應的角色；投影片沒有印出答案。[第 4 部分](#from-one-benchmark-to-tools-for-many)會再談到由誰製作評估。

[代理人驅動最佳化指南](../concepts/agent-driven-optimization-loops.md#activity-is-not-improvement)從第 9 講提出相關的觀點：改了程式碼，或給出有說服力的解釋，都不能證明有改進；結果必須滿足事先定義的評估。

**帶著走的重點：** 如果行為來自模型而不是寫好的規則，讀程式碼就不再能告訴你系統會做什麼。系統的輸出成為事實依據，而這些輸出必須靠評估來檢查。演講把這項轉變稱為「規格 → 評估」，然後問「評估的人 = ？」；那張投影片沒有印出答案，整份投影片中最接近答案的是第 39 頁的「YOU MAKE THE EVAL」（評估由你來做）。

**學習檢核：** 光讀 PDF 第 24 頁正規表達式版本的程式碼，你能知道什麼？如果要對 PDF 第 25 頁的 LLM 版本知道同樣的事，你需要什麼？你會納入哪些輸入？在你自己的專案中，PDF 第 28 頁留作問號的角色由誰扮演？

<a id="part-3-terminal-bench-as-an-example-pdf-pages-29-38"></a>

## 第 3 部分：以 Terminal-Bench 為例（PDF 第 29-38 頁）

### 代理人的訓練資料與測試資料長什麼樣子？

這個部分以一張提問的投影片開場：「代理人的訓練資料與測試資料長什麼樣子？」（[PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=29)）。下一張投影片用一個例子回答：「範例：Terminal-Bench」（[PDF 第 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=30)）。第 11 講之後會討論這個問題的訓練面，見該講的[任務與環境的結構](11-what-data-do-agents-need.md#anatomy-of-a-task-and-environment)。

### 一項洞見：bash 是統御一切的工具

一張投影片上有個大大的「1」和「insight」（洞見）一詞，提出 Terminal-Bench 背後的一項洞見：「bash 是統御一切的那一個工具」（bash is the one tool to rule them all，[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=31)）。**Bash** 是常見的命令列 shell，也就是讀取使用者輸入的命令並執行的程式，通常在終端機視窗中使用。投影片把 AWS EC2 網頁主控台的截圖（使用者在其中逐頁點選，管理租用的雲端伺服器）和一道啟動伺服器的終端機命令並列對照：

```bash
aws ec2 run-instances \
 --image-id ami-0abcdef1234567890 \
 --instance-type t2.micro \
 --key-name my-key \
 --security-groups ssh-access \
 --associate-public-ip-address
```

行尾的反斜線表示命令延續到下一行。這些選項指定機器映像檔、執行個體類型、登入用的金鑰對、安全群組（防火牆規則），以及公開 IP 位址。這項對照顯示，同一類工作可以透過圖形介面完成，也可以用代理人打得出來的單一命令完成。第 5 講的 harness 範例包含 Mini SWE-Agent，它只給模型一個 bash 工具（[第 5 講](05-frameworks-and-orchestration.md#four-different-design-choices)）。

### Terminal-Bench 的使用有多廣？

第 31 頁那個大大的「1」之後，是一連串各自展示一個大數字的投影片。接下來五張都遵循同樣的模式：

| 投影片 | 主打數字 | 數字背後的內容 |
| --- | --- | --- |
| [PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=32) | 64 份模型卡 | 一張以模型為欄、基準測試為列的圖表，每一列標示為代理式或聊天。Terminal-Bench 在第一列，圖中幾乎每個模型都有標記。 |
| [PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=33) | 171 位貢獻者 | 依字母順序排列的名單，包含個人與組織。 |
| [PDF 第 34 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=34) | 1k+ 位 GitHub 參與者 | 由 GitHub 大頭貼拼成的馬賽克圖。 |
| [PDF 第 35 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=35) | 5k+ 位 Discord 社群成員 | Discord 頻道群組，名稱為 General、Terminal-Bench、Terminal-Bench-Science、Harbor、Adapters 和 OpenThoughts-Agent，其中包含任務提案用的頻道。 |
| [PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=36) | 7M+ 次基準測試執行 | 一張「回報的歷來總下載次數」折線圖，座標軸日期從 2025-09 到 2026-09，曲線升至 7,798,899。內嵌小圖是一份資料集清單，標題為「Datasets 1,060,638」，依「Most downloads」（最多下載）排序；排在最前面的項目顯示 3.3M 次下載。 |

**模型卡**（model card）是模型開發者針對模型發布的文件，通常會列出基準測試結果。投影片把 64 標為模型卡的數量，但沒有說這是圖表中的所有模型卡，還是只算有回報 Terminal-Bench 的模型卡，而且圖表看起來在投影片邊緣被截掉了。投影片也沒有說明儲存格深淺代表什麼。第 36 頁的標題寫的是「基準測試執行」，圖表畫的卻是下載次數，投影片也沒說下載的是什麼、為什麼放那張內嵌小圖。整體來看，這些投影片呈現了這個基準測試的使用規模和周邊社群。第 12 講的 [OpenThoughts-Agent 圖](12-data-selection-and-quality.md#reading-the-post-training-data-comparison)出自第 35 頁擁有頻道群組的專案之一，其中一個評估圖格使用的就是 Terminal-Bench 2.0。

### 時間軸

[PDF 第 37 頁的時間軸投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=37)上下排列兩則標有日期的說明。「Terminal-Bench 的第一個 commit（2025 年 1 月）」下方是一個標題為「Initial commit」的 GitHub commit，作者是 alexgshaw，日期為 2025 年 1 月 17 日。「Claude Code 發布（2025 年 2 月）」下方是 Claude Code 研究預覽版的歡迎畫面。另有一張團體照，搭配 Stanford 和 Laude Institute 的標誌；投影片沒有說明這兩個機構各扮演什麼角色。從日期可見，Terminal-Bench 的第一個 commit 早於 Claude Code 研究預覽版。

**口頭說明。** Alex Shaw 把這個想法追溯到 K Prize 在 SWE-bench 上的工作。團隊在建立全新的軟體工程任務時開始思考：代理人任務能不能涵蓋在電腦上做的任何工作？講者在問答中說明，SWE-bench 的任務可以用 Terminal-Bench 的任務格式表示。兩個基準測試取樣的工作不同：SWE-bench 專注於真實 repo 中的軟體工程，Terminal-Bench 還包含資料科學和系統管理等任務。[課堂影片，20:40](https://youtu.be/7GW-9ug2nvw?t=1240) · [問答，1:00:01](https://youtu.be/7GW-9ug2nvw?t=3601)

<a id="anatomy-of-an-example-task"></a>

### 範例任務的構成

[PDF 第 38 頁的範例任務投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)展示一個完整的任務，分成三個部分：

- **指示**（`INSTRUCTION.MD`）：「請在 /app/out.step 輸出一個 STEP 檔案，內容是 /app/schematic.png 這張 2D 示意圖所描述的物件。」**STEP 檔案**是在電腦輔助設計（CAD）程式之間交換 3D 模型的標準格式。投影片在指示旁邊放了示意圖：一張標有尺寸的支架工程圖，外加兩張成品的 3D 算繪圖。
- **環境**（`ENVIRONMENT/DOCKERFILE`）：`FROM python:3.12-slim` 和 `COPY schematic.png /app/schematic.png`。**Dockerfile** 是建置容器映像檔的配方。**容器**（container）是一個隔離的環境，有自己的檔案和已安裝的軟體，因此每次嘗試都從相同的設定開始。這個容器從裝有 Python 3.12 的小型映像檔開始，並把示意圖複製到 `/app`。
- **測試**（`TEST/TEST_OUTPUTS.PY`）：對代理人產出的檔案所做的斷言：`valid_step_file()`、`watertight()`、`correct_volume()`、`correct_surface_area()`、`correct_principal_inertia()`、`correct_convex_hull_volume()`、`correct_convex_hull_area()`、`correct_topology()` 和 `correct_mean_curvature()`。

每個斷言檢查的都是物件本身的性質，例如表面是否封閉無縫（watertight）、體積是多少，或凸包的體積是多少；凸包（convex hull）是能包住物件的最小凸形。沒有任何斷言去看代理人是怎麼做到的。同樣的三個組成部分（指示、環境和驗證器）也出現在[可驗證任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)。

**帶著走的重點：** Terminal-Bench 建立在「bash 是統御一切的那一個工具」這項洞見上。它的任務由三者組成：一段簡短的自然語言指示、定義環境的容器，以及檢查結果的測試。投影片顯示它有龐大的社群，使用也很廣泛。

**學習檢核：** 在 STEP 檔案任務中，哪個部分告訴代理人要做什麼，哪個部分定義它在哪裡工作，哪個部分決定是否成功？為什麼測試可能會選擇檢查體積、表面積和拓撲，而不是拿代理人的命令和參考順序比對？

## 第 4 部分：從 Terminal-Bench 到 Harbor（PDF 第 39-42 頁）

<a id="from-one-benchmark-to-tools-for-many"></a>

### 從一個基準測試，到服務眾多基準測試的工具

[PDF 第 39 頁從 TBENCH 到 Harbor 的投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=39)畫了一個從 TBENCH 指向 harbor 的箭頭，並把兩邊的文字逐行配對：

| TBENCH | harbor |
| --- | --- |
| 約一個基準測試（~ONE BENCHMARK） | 讓數百萬個基準測試成為可能（ENABLE MILLIONS OF BENCHMARKS） |
| 評估由我們來做（WE MAKE THE EVAL） | 評估由你來做（YOU MAKE THE EVAL） |
| 經驗（LESSONS） | 工具（TOOLS） |

投影片沒有寫出 TBENCH 的全名；從前後的投影片看來，指的是 Terminal-Bench。左邊，Terminal-Bench 大約是一個基準測試，「評估由我們來做」。右邊，Harbor 的目標是「讓數百萬個基準測試成為可能」，「評估由你來做」。最後一組把「經驗」和「工具」並列；投影片對此沒有更多說明。

<a id="harbor-tools-for-eval-driven-development"></a>

### Harbor：評估驅動開發的工具

[PDF 第 40 頁的 Harbor 投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=40)介紹 Harbor（[harborframework.com](https://harborframework.com/)），稱它為「評估驅動開發的工具」，協助人們「了解並改進代理人」。投影片以前後對照的方式，重述了第 1 和第 2 部分的論點：

| 【過去】傳統軟體 | 【現在】代理人的世界 |
| --- | --- |
| 以程式碼為事實依據 | 以評估為事實依據 |
| 確定性 | 隨機性 |
| 演繹式 | 實證式 |
| 軟體靠手工打造 | 軟體靠學習而來 |

**確定性**（deterministic）是指相同的輸入永遠得到相同的輸出。**隨機性**（stochastic）是指每次執行的輸出可能不同，例如模型以取樣產生回應的情況。**實證式**（empirical）是指透過觀察和測量得知，而不是從規則推導。第一列重述了第 23 頁的主題：現在的事實依據是評估，不是程式碼。

<a id="single-turn-versus-agent-evaluation"></a>

### 單回合評估與代理人評估

[PDF 第 41 頁的比較圖](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=41)標題為「比較：單回合評估與代理人評估」，出自 Anthropic 的文章 [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)，文章連結印在投影片上。這張圖比較兩種評估：

- **單回合：** 提示詞樣板「How many toes does a {ANIMAL} have?」（{ANIMAL} 有幾根腳趾？）填入資料（ANIMAL = Cat）後送給 LLM。評分邏輯檢查那一次回應：`response == 18`。
- **代理人：** 代理人得到工具（`web_search_tool()`、`file_edit_tool()`、`database_mcp_tool()`）、環境（已安裝 python、已設定好開發環境、可存取網際網路、置於沙箱中），以及一項任務：「寫一個 MCP 伺服器來連接我的應用程式」。它經過許多步驟，例如讀取檔案、搜尋網頁、編輯檔案，以及執行 `bash(pytest)`（pytest 是 Python 的測試工具），而它的動作會更新環境。最後它宣布「我做到了！」。評分邏輯和這項宣稱是分開的：「執行一系列測試，確認 MCP 伺服器真的能運作」。

**MCP**（Model Context Protocol）是把模型連接到工具與資料的標準方式，見[第 4 講](04-tool-use.md#mcp-host-client-server)。**置於沙箱中**（sandboxed）是指代理人的動作在隔離的環境中執行，與外部系統分開。這張圖要對比的是分數從何而來：單回合的評分檢查一次回應；這個例子裡的代理人評分則檢查代理人留下的狀態，而不是它自稱成功的回報。[評估工具使用](../concepts/evaluating-tool-use.md#evaluate-at-several-levels)中的各個層級，也同樣區分看似合理的最終答案和實際產生的狀態。

<a id="a-shared-vocabulary"></a>

### 共通詞彙

[PDF 第 42 頁的定義投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)引用同一篇文章，定義了演講後續使用的術語：

| 術語（投影片上的其他名稱） | 投影片上的定義 |
| --- | --- |
| 任務（Task） | 具有明確輸入與成功標準的單一測試 |
| 試驗（Trial） | 對一項任務的一次嘗試 |
| 基準測試（Benchmark，又稱 evaluation suite） | 衡量特定能力的一組任務 |
| 驗證器（Verifier，又稱 grader） | 為代理人表現評分的邏輯 |
| 軌跡（Trajectory，又稱 trace、transcript） | 一次試驗的完整紀錄 |
| 評估 harness（Evaluation harness） | 從頭到尾執行評估的基礎設施 |
| 代理人 harness（Agent harness） | 讓模型能以代理人身分行動的系統 |

這些術語環環相扣。一項任務可以有多次試驗。每次試驗都會留下一條軌跡，再由驗證器為試驗評分。同一任務執行多次試驗，才有辦法計算多次嘗試的指標：`pass@k` 問的是 `k` 次試驗中是否至少成功一次，`pass^k` 問的則是 `k` 次是否全部成功，因此會獎勵可重複性；見[第 4 講](04-tool-use.md#why-repeat-the-same-task-passk)和[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。[第 11 講](11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks)以同樣的意義使用「軌跡」一詞；另見[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md#a-trajectory-records-an-attempt)。

![評估 harness 執行由多項任務組成的基準測試。任務 1 有三次試驗；每次試驗中，代理人 harness 和模型在環境中行動，並留下一條軌跡。驗證器檢查每次試驗的最終狀態：通過、失敗、通過。因此 pass@3 為 1，pass^3 為 0。](../resources/lecture-10/evaluation-vocabulary.svg)

*依 [PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)的定義為本導讀繪製。通過與失敗的結果是虛構的範例。*

最後兩列指的是不同的系統。評估 harness 從頭到尾執行評估。代理人 harness 則是包在模型外圍、讓模型能以代理人身分行動的軟體，也就是[代理人 harness 設計](../concepts/agent-harness-design.md#what-the-harness-decides)的主題。

**帶著走的重點：** 演講從 Terminal-Bench 走到 Harbor。前者大約是一個基準測試，「評估由我們來做」；後者是一套工具，「評估由你來做」。投影片把「經驗」和「工具」配成一對，但沒有解釋。代理人評估和單回合評估不同，因為代理人會在環境中經過許多步驟行動。在圖中的例子裡，代理人的動作改變了環境，所以分數來自對結果的測試，而不是代理人的回報。其他代理人評估也可能改為評最終答案、產出的成品或軌跡；例如 BrowseComp 評的是多步驟瀏覽嘗試最後的文字答案（[第 13 講，PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=48)）。這套詞彙把任務和試驗、試驗和軌跡，以及評估 harness 和代理人 harness 區分開來。

**學習檢核：** 代理人嘗試同一項任務五次，通過三次。依 PDF 第 42 頁的定義，這裡涉及多少任務、試驗和軌跡？要換一個代理人試試，你會改哪個 harness？要同時執行這五次嘗試，又該改哪個？PDF 第 39 頁的「YOU MAKE THE EVAL」這一行，與 PDF 第 28 頁提出的問題有什麼關係？

<a id="part-5-writing-tasks-pdf-pages-43-54"></a>

## 第 5 部分：撰寫任務（PDF 第 43-54 頁）

### 任務格式

[PDF 第 43 頁的任務格式投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)在「TASK」標題下列出五項特性（不綁定代理人、容易定義、可攜、表達力強、獨立），旁邊是一個任務的資料夾結構。投影片沒有說這些特性描述的是每個任務，還是任務格式。

```text
my-task/
├── instruction.md
├── task.toml
├── environment/
│   ├── Dockerfile
├── solution/
│   ├── solve.sh
│   └── ...
└── tests/
    ├── test.sh
    └── ...
```

這個結構對應第 38 頁範例的各部分（指示、環境和測試），另外多了兩項：`task.toml` 檔案，以及內含 `solve.sh` 的 `solution/` 資料夾。**TOML** 是一種純文字的設定檔格式；投影片沒有顯示 `task.toml` 的內容。副檔名為 `.sh` 的檔案是 shell 腳本。**不綁定代理人**（agent agnostic）是指不依附於任何特定的代理人。投影片只列出這些特性，沒有解釋，也沒有說是哪個框架使用這個結構。第 53 頁會再談到解答。

### 你在測量什麼？

「WRITING TASKS」（撰寫任務）投影片以兩個問題開場：「你在測量什麼？你測量的方式正確嗎？」（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=44)）。它點出三項考量：讓指示與驗證器一致、防止獎勵作弊（reward hacking），以及讓任務真實、公平又有趣。接下來的投影片依序討論指示、環境、驗證器、獎勵作弊和解答。

第 12 講的 [SWE-bench Verified 範例](12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test)說明了指示與驗證器不一致是什麼樣子：某項測試要求一段完全相同的訊息，但代理人看得到的任務敘述從未提到，因此正確的修正也可能失敗。

### 指示

「INSTRUCTIONS」（指示）投影片要求指示完整明確、盡可能簡潔，也盡可能自然（[PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=45)）。一則括號中的附註為這項建議加上條件：「取決於你的目標，你可能會想在不同的情況下測量」。

[PDF 第 46 頁的指示修訂投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=46)展示如何把這些準則套用到一份真實的 FreeCAD 任務指示。**FreeCAD** 是開源的 CAD 程式，零件以參數化的特徵樹建構，因此改變一個具名參數就會重建幾何形狀。這項任務要求寫一個 Python 腳本，儲存半開式葉輪（帶有葉片的旋轉零件）的兩個版本：`num_blades = 12` 的基礎零件，以及 `num_blades = 6` 的修改版零件。

- **原版：** 一份冗長、套用樣板的指示，有粗體字、章節標題、巢狀項目符號清單和破折號。它寫出 FreeCAD 版本（0.21.2），把要評分的檔案說了兩次，並把每個參數列了兩次，基礎零件一次、目標零件一次，儘管只有 `num_blades` 有變。
- **審查留言：** RyanMarten 在 GitHub 上留言，要求指示精簡，「同時仍要完整明確（說清楚測試的是什麼）」。留言舉了例子：「不要放代理人能從環境中自己查出來的資訊（freecad 版本）」，並移除「不必要的 LLM 式格式（例如粗體和破折號）」、樣板和重複內容。留言把目標稱為「terminal bench 風格的指示」，並說提交的指示「差得不遠，只需要一點人工整理」。
- **依回饋修改後：** 只剩平鋪直敘的段落。修訂版寫出兩個輸出檔案和唯一的變更，簡短描述零件，並給出一份以 mm 和度為單位的參數清單。它保留了結構要求：每個檔案必須恰好包含一個 PartDesign Body，其特徵樹由具名的文件物件驅動，並產生單一實體；也保留了這條規則：「內含固化 TopoShape 的 Part::Feature 不予接受。」**PartDesign Body** 是 FreeCAD 的容器，存放由一連串特徵建構出的單一實體。以 FreeCAD 的術語來說，這條規則禁止使用固定、預先算好、背後沒有可編輯參數的形狀。修訂版也保留了 9000 秒的限制，以及這句話：「不要使用針對這項任務的線上解答或提示來作弊。」

修訂版符合第 45 頁的準則。它仍然完整明確：輸出、變更、結構要求和參數都有寫出來。它更簡潔：刪去了代理人能從環境得知的內容和重複的內容。它也更自然：刪去了審查者指出的 LLM 式格式和樣板。

### 環境

「ENVIRONMENTS」（環境）投影片把環境描述為代理人行動的地方，並要求環境盡可能貼近正式環境（「prod」）的分布（[PDF 第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=47)）。正式環境（production）是代理人實際使用的場合；它的分布，就是代理人在那裡會遇到的各種情況。投影片的指引如下：

- 任務有需要時，提供額外的輸入：文件、程式碼和狀態。
- 優先使用真正的軟體和服務，而不是 mock；mock 是測試中有時使用的簡化替身。投影片提到多容器設定，也就是數個容器一起執行。
- 讓環境盡可能是開放世界，也就是不與外部資源隔絕；投影片指出，開放網際網路存取有其取捨。
- 在適當的情況下，把網路相依項目預先內建到環境中，以減少不穩定。

如果一項任務在某些執行中通過、在另一些執行中失敗，而原因與代理人無關，例如下載逾時，這項任務就是**不穩定的**（flaky）。**預先內建**（baking in）相依項目，是指在建置容器映像檔時就把它放進去，試驗執行期間便不必再抓取。第 11 講的模擬範例說明了用替身取代真實事物的一項風險：針對模擬器訓練的代理人，可能學到模擬器的錯誤（[使用者與環境模擬](../concepts/user-and-environment-simulation.md#scalable-practice-can-teach-simulator-errors)）。

[PDF 第 48 頁的環境修訂投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=48)展示一個依回饋修訂的環境：一張目標圖片（新年海報），以及隨附的一組候選圖片素材。在原版中，素材（`component_0.png` 到 `component_6.png`）恰好就是組成海報的那些部件：三角掛旗、氣球、緞帶橫幅、煙火、沙發上的一家人，以及一條分隔線。依回饋修改後，這組素材從 `component_0.png` 一直到 `component_13.png`。新增的素材包括外觀相似的項目，例如其他顏色的掛旗和氣球，以及根本沒出現在海報中的項目，例如拿著筆電的男子、搜尋列和彈簧玩偶盒。

**口頭說明。** 目標是根據算繪好的海報和素材庫，重建一份可編輯的圖。新增的素材都是同一個素材庫中合理會有的項目。現在，選對元件也成了這項任務測量的一部分。[課堂影片，34:23](https://youtu.be/7GW-9ug2nvw?t=2063)

**課堂問答。** 若要評估會追問的代理人，Harbor 可以在任務環境中加入模擬使用者。講者描述了一種設定：由一個使用者代理人接收指示，並與受評估的代理人互動。這樣就能測試受評估的代理人如何詢問缺少的資訊。使用者模擬器會多帶來一個變異來源，本身可能也需要評估。[問答，57:34](https://youtu.be/7GW-9ug2nvw?t=3454)

<a id="verifiers"></a>

### 驗證器

「VERIFIERS」（驗證器）投影片把驗證器定義為「針對環境狀態、以結果為準的分類器」（[PDF 第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=49)）。**分類器**（classifier）把每個案例歸入某個類別。在這裡，每次試驗依代理人留下的狀態檢查，歸為通過或失敗。投影片補充了三點：

- 驗證器的品質可以用混淆矩陣分析。投影片寫的是「FP/NP/TP/TN」；一般的四格是偽陽性（FP）、偽陰性（FN）、真陽性（TP）和真陰性（TN），所以「NP」很可能是 FN 的筆誤。
- 檢查項目應該與指示中的要求一一對應。
- 驗證器可以是程式化檢查，也可以是代理人／LLM 評審。

**混淆矩陣**（confusion matrix）把驗證器的判定和實際情況對照：

| | 試驗符合任務要求 | 試驗不符合 |
| --- | --- | --- |
| **驗證器判定通過** | 真陽性 | 偽陽性 |
| **驗證器判定失敗** | 偽陰性 | 真陰性 |

偽陽性會讓不符合任務要求的成果得分。偽陰性則會讓符合要求的成果得不到分數。

[PDF 第 50 頁的評分器比較](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=50)出自 Anthropic 的文章，列出三種評分器：

| 評分器 | 列出的方法 | 列出的優點 | 列出的缺點 |
| --- | --- | --- | --- |
| **程式碼式** | 字串比對檢查（完全相符、正規表達式、模糊比對等）；二元測試（fail-to-pass、pass-to-pass）；靜態分析（lint、型別、安全性）；結果驗證；工具呼叫驗證（使用的工具、參數）；對話紀錄分析（回合數、token 用量） | 快速；便宜；客觀；可重現；容易除錯；能驗證特定條件 | 遇到不完全符合預期樣式的合理變化時很脆弱；缺乏細膩度；較主觀的任務評估能力有限 |
| **模型式** | 依評分標準計分；自然語言斷言；成對比較；以參考答案為準的評估；多評審共識 | 有彈性；可擴展；能捕捉細微差異；能處理開放式任務；能處理自由格式的輸出 | 非確定性；比程式碼昂貴；需要與人工評分者校準才能確保準確 |
| **人工** | SME 審查；群眾外包判斷；抽查取樣；A/B 測試；標註者間一致性 | 黃金標準等級的品質；符合專家使用者的判斷；可用來校準模型式評分器 | 昂貴；緩慢；往往需要大量的人類專家 |

**SME** 是領域專家（subject-matter expert）。**fail-to-pass** 測試在正確修正之前失敗、之後通過；**pass-to-pass** 測試則在修正前後都通過，用來守住既有行為；[第 11 講的 SWE-rebench 一節](11-what-data-do-agents-need.md#swe-rebench-turn-repository-history-into-verifiable-coding-tasks)對兩者都有說明。**靜態分析**在不執行程式碼的情況下檢查程式碼；linter 就是其中一種，它會標出可疑或格式不良的程式碼。**A/B 測試**拿兩個版本讓真實使用者比較。**標註者間一致性**（inter-annotator agreement）衡量人工評分者彼此意見一致的程度。

第 49 頁的程式化檢查和代理人／LLM 評審，對應前兩列。程式碼式那份清單混合了不同層級的檢查。結果驗證看的是最終狀態，符合第 49 頁對驗證器的定義。工具呼叫驗證檢查的是呼叫本身，也就是[評估工具使用](../concepts/evaluating-tool-use.md#evaluate-at-several-levels)中的呼叫層級；對話紀錄分析看的則是代理人走過的路徑，比較接近該頁的執行紀錄層級。[第 11 講](11-what-data-do-agents-need.md#where-does-the-rl-reward-come-from)比較了用作訓練獎勵的類似回饋來源。

<a id="reward-hacking"></a>

### 獎勵作弊

**獎勵作弊**（reward hacking）是指沒有做到任務真正想要的事，卻拿到通過的分數；見[獎勵作弊與代理目標](../concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)。「REWARD HACKING」投影片列出三道防線：鎖定的代理人環境、隔離的驗證器環境，以及隔離代理人的程式碼執行（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)）。圖中畫了兩個分開的方框。代理人在代理人環境中工作，產出**成品**（artifact），也就是它留下的輸出，例如第 38 頁任務中的 STEP 檔案。只有這個成品會進入放置測試的驗證器環境。照圖上的畫法，測試從不進入代理人的環境，所以代理人無法讀取或修改測試。[第 11 講](11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score)描述了程式任務中的獎勵作弊捷徑，例如外洩的 Git 歷史透露了修正方式，或程式碼呼叫 `sys.exit(0)` 讓 harness 以為執行成功；該講也提到一項在評分前還原測試檔案的研究。投影片沒有說三道防線各自對付哪種捷徑。

![投影片的三道防線列在兩個分開的方框上方。在代理人環境中，代理人產出一份成品。只有成品會複製到驗證器環境，測試則一直留在驗證器環境裡。](../resources/lecture-10/verifier-isolation.svg)

*依 [PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)的圖重繪。範例檔名來自第 38 頁的任務。與投影片一樣，這張圖沒有把每道防線對應到圖中的某個部分。*

[PDF 第 52 頁的貼文](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=52)由 Langston Nashold 發表，日期為 2026 年 9 月 23 日，內容是：「今天在 Terminal Bench Science 發現一個超有趣的獎勵作弊未遂案例，來自 Meta Muse Spark 1.3。」貼文接著說：「模型上網搜尋 Lean 核心的已知錯誤。找到一個之後，就利用它精心構造出一份證明，以對抗的方式通過評分器。」**Lean** 是證明輔助工具，也就是檢查數學證明的軟體。它的核心（kernel）是負責最後檢查的一小段程式，所以核心若有錯誤，就可能讓無效的證明過關。貼文稱這是「attempted」（企圖、嘗試）獎勵作弊，沒有說是否成功。

<a id="solution"></a>

### 解答

「SOLUTION」（解答）投影片說明了解答的用途：「為你的驗證器和環境除錯」，並給出撰寫規則：「盡量貼近代理人會採取的動作（不要寫死）」（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=53)）。投影片沒有說它指的是哪個解答；最合理的對象是第 43 頁的 `solution/` 資料夾。把答案**寫死**（hardcode），是指直接寫入預期結果，而不是照任務要求的方式產生結果。

[PDF 第 54 頁的和聲任務投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=54)展示另一份任務指示，沒有附說明。代理人必須為 `/app/Harmony.pdf` 中的一段樂曲節錄完成四聲部和聲（SATB：女高音、女低音、男高音、男低音），採用「巴赫聖詠的風格」，以羅馬數字標示和聲，補上上方聲部並「維持四聲部的聲樂織體」，再把結果寫入 `/app/harmony.mxl`。指示直接寫明限制（「不接受和弦外音、掛留音或半音進行」），也規定了輸出編碼：羅馬數字標註必須以 `<harmony>` 元素嵌入 MusicXML，並使用 `<function>` 子元素；指示還附上一個根音位置屬七和弦的 XML 範例。**MusicXML** 是樂譜的標準檔案格式。投影片沒有說明為什麼在這裡放上這份指示。

**實務延伸：** 和第 46 頁修訂後的 FreeCAD 指示一樣，這份指示明確寫出限制和輸出格式。這是達成第 45 頁「指示要完整明確」的一種方法。

<a id="practical-extension-verifier-errors-as-a-confusion-matrix"></a>

### 實務延伸：把驗證器的錯誤放進混淆矩陣

有幾張投影片提到的問題，可以看成第 49 頁混淆矩陣中的錯誤。投影片並未畫出這些關聯；這是本筆記的解讀。

- **偽陽性**讓不符合任務要求的成果通過。獎勵作弊靠鑽檢查的漏洞造成偽陽性。第 52 頁的 Lean 例子攻擊的是檢查器本身，這說明了為什麼光是隔離測試（第 51 頁）還不夠：隔離的驗證器如果有錯誤，仍可能接受不良的成品。模型是靠上網搜尋找到那個錯誤的，這正是第 47 頁網際網路取捨的其中一面；關於如何決定任務允許哪些資訊來源，見[評估汙染與評估察覺](../concepts/evaluation-contamination-and-awareness.md#define-the-ability-the-score-is-meant-to-measure)。
- **偽陰性**讓符合任務要求的成果失敗。檢查指示從未要求的東西，就會造成偽陰性，如第 12 講中「訊息必須完全相同」的例子。第 61 頁（見[版本管理](#versioning)）把「修正過度嚴格的驗證器」列為一種驗證器變更。
- 第 49 頁的**一一對應**能同時防範兩者。檢查若沒有對應的要求，就有偽陰性的風險；要求若沒有對應的檢查，未完成的成果就會通過，形成偽陽性。
- 第 60 頁（見 [CI/CD](#cicd-benchmarks-are-software)）在使用過程帶來的錯誤回報中，點名了「FALSE NEGATIVES」（偽陰性）和「REWARD HACKING」（獎勵作弊），所以兩類錯誤都可能在任務發布之後才浮現，不只出現在撰寫期間。

**帶著走的重點：** 一項任務是由指示、環境、測試和參考解答組成的套件。指示應該完整明確，但要簡潔自然。環境應該貼近真實使用情況，盡可能使用真正的服務，並在適當時預先內建網路相依項目。驗證器負責為結果分類，應該與指示中的要求一一對應，也應該與代理人分開執行。解答用來為驗證器和環境除錯，做法應該和代理人會採取的一樣。

**學習檢核：** 假設在執行之前，STEP 檔案任務的測試就被複製進代理人的容器。這破壞了 PDF 第 51 頁的哪道防線？代理人因此多了哪些選擇？另一個情況：驗證器因為預期某種檔案結構而拒絕了正確的葉輪，但指示從未提到那種結構。這是偽陽性還是偽陰性？它違反了 PDF 第 49 頁的哪一點？

## 第 6 部分：評估與 rollout 基礎設施（PDF 第 55-57 頁）

<a id="a-roadmap-for-building-evals"></a>

### 建立評估的路線圖

[PDF 第 55 頁的路線圖投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=55)展示 Anthropic 文章中的「通往卓越評估的路線圖」，分為三個階段：

| 階段 | 步驟 |
| --- | --- |
| 評估套件開發 | 0. 現在就開始，及早開始。1. 從手動測試開始。2. 撰寫沒有歧義的任務。3. 涵蓋正面與負面案例。 |
| Harness 開發 | 4. 打造穩健的評估 harness。5. 用心設計評分器。 |
| 評估維護 | 6. 檢查軌跡。7. 監測是否飽和。8. 長期維護。 |

同一張投影片在 [PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=58)再次出現，投影片沒有說明原因。它出現的兩個位置符合演講的順序：第 55 頁之前談撰寫任務的投影片對應評估套件開發，兩次出現之間談基礎設施的投影片對應 harness 開發，第 58 頁之後的投影片則對應評估維護。本筆記依此為第 5 到第 7 部分分組，只有一個例外：評分器設計（步驟 5）較早就在驗證器投影片中談過。如果最好的代理人得分都接近滿分，這個基準測試就已經**飽和**（saturated），不再能分出高下。

### 評估基礎設施

「EVAL INFRA」（評估基礎設施）投影片要求基礎設施可靠（容錯）、可重現、快速（把獨立的試驗平行化），並能在本機與雲端沙箱之間移植（[PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=56)）。**容錯**（fault tolerant）是指部分元件失敗時，例如容器當掉，系統仍能繼續運作。**可重現**（reproducible）是指再次執行評估會得到可比較的結果。獨立的試驗互不依賴，所以可以同時執行。**沙箱**（sandbox）是執行代理人命令的隔離環境；在這裡，它可以在本機，也可以在雲端。[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)區分了一次執行內部的重試與一次新的試驗。

### Rollout 基礎設施

**Rollout** 是代理人在一項任務上的一次執行，與第 42 頁所說的試驗很接近（[第 11 講](11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks)）。「ROLLOUT INFRA」投影片上有一行「TEST / TRAIN / PROD」（測試／訓練／正式環境），並用一句話描述 Harbor：「Harbor 是一個框架，能在任何沙箱中，平行地讓任何代理人搭配任何模型執行任何任務。」（[PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=57)）。圖中，任務、模型、代理人、沙箱和 skill 輸入 Harbor Rollout Engine，引擎再輸出到軌跡分析、評估、最佳化、任務 QA 和成品。

![任務、模型、代理人、沙箱和 skill 輸入 Harbor Rollout Engine，引擎再輸出到軌跡分析、評估、最佳化、任務 QA 和成品。](../resources/lecture-10/harbor-rollout-engine.svg)

*依 [PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=57)的圖重繪。*

這裡的 **skill** 是打包好的指示，代理人可以針對某類任務載入使用。[PDF 第 62 頁展示的軌跡](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)把 skill 描述為「儲存在 `SKILL.md` 檔案中、要遵循的一組本機指示」；[第 7 講](07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading)介紹了 skill 檔案。

那一行字列出三種場合（測試、訓練和正式環境），但投影片沒有解釋各場合如何使用這個引擎。[第 11 講](11-what-data-do-agents-need.md#the-same-environment-can-supply-sft-and-rl-data)說明了任務環境支援訓練的一種方式：它的 rollout 可以提供監督式微調用的示範，或強化學習用的獎勵。

**帶著走的重點：** 要讓許多代理人執行許多任務，基礎設施必須能承受失敗、給出可重複的結果、平行執行獨立的試驗，並且在本機和雲端都能運作。投影片把 Harbor 的 rollout 引擎放在「TEST / TRAIN / PROD」這一行之下，輸出包括評估、最佳化和任務 QA，但沒有說明各場合如何使用它。

**學習檢核：** 一個容器在試驗進行到一半時當掉。基礎設施為什麼應該把這種情況，和代理人做完但沒通過測試的試驗分開記錄？如果當掉的試驗被默默算成代理人失敗，PDF 第 56 頁的哪些特性會受到威脅？

## 第 7 部分：維護基準測試（PDF 第 58-64 頁）

### 任務 QA

路線圖再次出現（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=58)）之後，「TASK QA」投影片提出三點：「任務會以不易察覺的方式壞掉」、「避開反模式」，以及「靜態檢查 + 代理式檢查」（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=59)）。**QA** 是品質保證（quality assurance）的縮寫。圖中以雙向箭頭把任務連到三種檢查：

- **靜態檢查**：不執行代理人，直接檢視任務。
- **代理人評審**：由代理人評審來檢查任務。
- **實際嘗試任務的代理人**：oracle 代理人、前沿代理人和作弊代理人。另一個代理人評審會審查前沿代理人和作弊代理人的軌跡。

**課堂問答。** **Oracle 代理人**（oracle agent）會執行參考解答。前沿代理人的執行紀錄（trace）則能揭露任務之所以困難，是出於作者沒有料到的原因，例如環境裝了某個無法用於該任務的套件版本。講者也建議給代理人提示，並找出能讓它完成任務的最小提示。這有助於找出卡住它的步驟。[問答，49:06](https://youtu.be/7GW-9ug2nvw?t=2946)

**實務延伸：** 這些試驗探查的是第 49 頁混淆矩陣中不同的失敗模式。Oracle 失敗時，就該檢查解答、環境和驗證器。如果參考解答直接寫入答案，那麼即使環境缺少代理人需要的東西，它也可能通過。**作弊代理人**（cheat agents）檢查驗證器是否會讓未完成或不正確的成果得分。第 12 講在 [CodeMidas](12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them) 中描述了類似的對照，並說明 [Verification Horizon](12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) 如何稽核通向通過結果的路徑。

<a id="cicd-benchmarks-are-software"></a>

### CI/CD：基準測試就是軟體

**CI/CD** 是持續整合與持續交付（或部署）的縮寫：每次變更都會自動建置和測試，通過的變更就可以發布。「CI/CD」投影片把這套實務套用到基準測試（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=60)）。在「CONTINUOUS BENCHMARKS」（持續基準測試）之下，它指出任務就是軟體，而軟體有錯誤。在「USAGE → BUG REPORTS」（使用 → 錯誤回報）之下，它列出使用過程會帶來的錯誤回報類型：不穩定、基礎設施的雜訊與相容性、新模型（帶來新行為）、偽陰性，以及獎勵作弊。

圖是一個迴圈。新任務進入 GitHub，再到 Harbor（標示為 v1.1.0），再到以長條圖圖示表示的 tbench.ai。第二條標示為「benchmark runs」（基準測試執行）的路徑從 Harbor 通往 tbench.ai，issue 則從 tbench.ai 流回 GitHub，形成閉環。

**實務延伸：** [測試非確定性代理人的實務筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)描述了一位貢獻者為正式環境維運代理人設計的 CI/CD，包含確定性評分器、擔任評審的模型，以及設有通過率關卡的重複執行。作者回報，結果層級是最弱的一環：「沒有人檢查最終的系統狀態是否正確。」這正是第 49 頁以結果為準的驗證器所檢查的層級。這是貢獻者的經驗，不是課程教材。

<a id="versioning"></a>

### 版本管理

「VERSIONING」（版本管理）投影片使用三段式版本號 (x,y,z)，並說明依變更內容該遞增哪一段（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=61)）：

| 版本變更 | 標籤 | 變更的對象 | 投影片上的例子 |
| --- | --- | --- | --- |
| (x+1,y,z) | 重跑（rerun） | 代理人環境 | 新任務；修正規範不足的提示詞；修正規範過度的提示詞；修改資料與工具；調整代理人資源 |
| (x,y+1,z) | 重新評分（regrade） | 驗證器 | 修正過度嚴格的驗證器；消除獎勵作弊；重新調校評審；減少驗證器的不穩定；調整驗證器資源；回報額外指標；變更獎勵 |
| (x,y,z+1) | 沿用（reuse） | 中繼資料 | 更新文件；修正 oracle 的不穩定；固定會變動的相依套件；修正提示詞中的錯字 |

有些歸類值得留意。修正提示詞中的錯字屬於中繼資料變更，修正規範不足或規範過度的提示詞則改變了代理人環境。Oracle 的不穩定屬於中繼資料，驗證器的不穩定則屬於驗證器變更。**固定**（pin）相依套件，是指鎖定軟體套件的確切版本，使它不會在不同次執行之間改變。投影片沒有說這個版本號屬於單一任務，還是整個基準測試。投影片其他地方也有三段式版本號：第 62 頁的收據屬於一個標示為「Terminal-Bench 4.0.0」的工作，第 60 頁則把 Harbor 標示為「v1.1.0」。這兩張投影片都沒有把那些號碼和這套規則連在一起。

**實務延伸：** 這些標籤可以理解為已收集的結果該如何處理。代理人環境變了，先前的試驗嘗試的就是另一項任務，所以必須重跑。如果只有驗證器變了，代理人的成果仍然有效，因此可以對儲存的成品重新評分，不必再執行代理人。這有兩個前提：第 51 頁的隔離，也就是只有成品會傳給驗證器；以及保留每次試驗的成品（第 62 頁）。如果只有中繼資料變了，先前的結果可以原樣沿用。(x,y,z) 的形式類似軟體常見的 major.minor.patch 版本號，但投影片為每個位置賦予了自己的意義。

<a id="results-with-receipts"></a>

### 附上收據的結果

**課堂問答。** 如果基準測試在兩個模型發布之間有變，要怎麼比較這兩個模型？講者描述的做法是拉開基準測試更新的間隔、保留歷史排行榜結果，並公布個別試驗的獎勵和紀錄。比較兩個分數時，先確認基準測試的版本，再檢視總分背後的試驗。[問答，53:45](https://youtu.be/7GW-9ug2nvw?t=3225)

「RESULTS」（結果）投影片要求「每一列都附上完整收據」：每個排行榜項目背後各次試驗的軌跡、日誌、成品和獎勵（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。左半邊是 Terminal-Bench 4.0 排行榜，描述為「一個用來衡量代理人工作前沿，並隨之演進的基準測試」。每一列把一個模型與一個代理人配對，模型後的括號內註明設定，例如 (max) 或 (xhigh)；並列出解決率與 ± 範圍、發布日期、token 數和成本。投影片沒有定義這些設定。前三列是：

| 排名 | 模型 | 代理人 | 解決率 |
| --- | --- | --- | --- |
| 1 | GPT-6 Astra (max) | Codex | 58.2% ± 2.8% |
| 2 | Fable 5.1 (max) | Claude Code | 57.9% ± 3.8% |
| 3 | Opus 5 (xhigh) | Claude Code | 53.9% ± 3.2% |

投影片沒有說明 ± 範圍如何計算。第 5 講的 [Terminal-Bench 2 圖表](05-frameworks-and-orchestration.md#the-harness-can-change-the-result)比較了不同 harness 中的模型，其中包括 Codex 和 Claude Code，並顯示同一個模型在不同 harness 中的得分可能不同。

一個箭頭從排行榜指向其中一張收據：Harbor Hub 上 `live-database-cutover` 任務單次試驗的頁面，出自以 GPT-6 Astra 和 Codex 執行的 Terminal-Bench 4.0.0 工作。頁面顯示：

- **標籤：** 標示為「Public」（公開）和「Created by Ryan Marten」（由 Ryan Marten 建立），並以標籤列出基準測試（`terminal-bench/terminal-bench`）、任務、代理人及其版本號（`codex@0.151.0`），以及模型（`openai/gpt-6-astra`）。
- **結果：** 狀態為 Completed（已完成），獎勵 0.00。
- **Token：** Output（209,680）、Prompt（603,298）和 Cached（11,473,297），總計 12,286,275 個 token。**Cached** token 是模型供應商從先前請求重複使用、不必再次處理的輸入 token。
- **時間：** Env Setup（1m 20s）、Agent Setup（39s，經縮放）、Agent Execution（1h 17m 29s）和 Verifier（49s），總計 1h 21m 21s。
- **紀錄：** 軌跡（112 個步驟）、代理人、驗證器、成品、設定、鎖定檔、日誌和例外等分頁，以及這次試驗的 `harbor run` 命令，該命令在投影片邊緣被截斷。軌跡的第一步是一則以 `<skills_instructions>` 開頭的系統訊息，說明什麼是 skill，並引出代理人可用的 skill 清單。

收據把執行狀態和獎勵分開回報：這次試驗已完成，而獎勵是 0.00。如果每一列背後都有這樣的收據，讀者就能打開試驗來查核結果。

### 自動化評估只是多種方法之一

最後一張內容投影片出自 Anthropic 的文章，比較了評估代理人的各種方法（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=63)）：

| 方法（投影片上的描述） | 列出的優點 | 列出的缺點 |
| --- | --- | --- |
| **自動化評估：** 以程式執行測試，沒有真實使用者參與 | 迭代更快；完全可重現；不影響使用者；每個 commit 都能執行；可大規模測試各種情境，不需要部署到正式環境 | 前期建置投入較多；產品和模型會演變，需要持續維護以避免漂移；如果不符合真實使用模式，可能造成虛假的信心 |
| **正式環境監測：** 追蹤上線系統的指標與錯誤 | 大規模揭露真實的使用者行為；抓到合成評估漏掉的問題；針對代理人實際表現提供真實依據 | 被動：問題會先影響到使用者，你才知道；訊號可能有雜訊；需要投入埋點監測；缺少可用於評分的標準答案 |
| **人工審閱對話紀錄：** 由人通讀代理人的對話 | 培養對失敗模式的直覺；抓到自動檢查漏掉的細微品質問題；有助於校準「好」是什麼樣子，並掌握細節 | 耗時；無法擴展；涵蓋範圍不一致；審閱者疲勞或換人都可能影響訊號品質；通常只提供質性訊號，而不是明確的量化評分 |
| **系統化人工研究：** 由受過訓練的評分者對代理人輸出做結構化評分 | 由多位人工評分者給出黃金標準等級的品質判斷；能處理主觀或模稜兩可的任務；為改進模型式評分器提供訊號 | 相對昂貴、週轉慢；難以頻繁執行；評分者之間的歧見需要調和；複雜領域（法律、金融、醫療）需要人類專家執行研究 |

這裡的**漂移**（drift）是指評估與它要測試的產品和模型逐漸脫節。**埋點監測**（instrumentation）是在上線系統中加入程式碼，以記錄指標和錯誤。

**實務延伸：** Terminal-Bench 這類基準測試就是自動化評估，所以第一列的優缺點都適用。放在一起看，第 47 頁要求模擬正式環境，正是在處理該列的一項缺點：評估不符合真實使用情況時，可能造成虛假的信心。第 5 講建議[評估你實際要做的任務](05-frameworks-and-orchestration.md#evaluate-the-task-you-actually-have)，處理的也是這一點。

**課堂問答。** 正式環境中的一次觀察，有助於還原任務指示和部分起始狀態。但即使是成功的執行紀錄（trace），也只為驗證器提供一個例子，而驗證器需要在許多次嘗試中區分可接受和不可接受的結果。講者建議用觀察到的行為草擬離線評估任務，再由人審查驗證器的通過／失敗標準。改進一次驗證器，就可能影響所有用它評分的試驗。[問答，1:09:30](https://youtu.be/7GW-9ug2nvw?t=4170)

### 課堂回顧

投影片以一張提問頁結束（[PDF 第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=64)）。錄影接著是[聽眾問答](https://youtu.be/7GW-9ug2nvw?t=3454)，內容涵蓋模擬使用者、基準測試的範圍、任務的真實性，以及如何把觀察轉成離線評估。以下依投影片順序整理重點：

- 開發正從演繹式轉向歸納式：人提供範例或目標，由訓練或反覆改進產生行為。演講把模型、代理人和代理人撰寫的軟體都歸在歸納式這一邊（[PDF 第 11-22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)）。
- 如果事實依據是輸出而不是規則，評估就取代了規格的位置，而投影片問評估的人是誰（「評估的人 = ？」）（[PDF 第 23-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=23)）。
- Terminal-Bench 建立在「bash 是統御一切的那一個工具」這項洞見上。它的任務結合簡短的指示、容器和結果測試（[PDF 第 31-38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=31)）。
- Harbor 提供工具，讓其他人製作自己的評估；而代理人評估需要一套共通詞彙，包括任務、試驗、軌跡、驗證器和兩種 harness（[PDF 第 39-42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=39)）。
- 撰寫任務，就是要讓指示與驗證器一致、建立真實的環境、檢查結果、把驗證器與代理人隔離，並準備一份做法與代理人相同的解答（[PDF 第 43-54 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)）。
- 評估基礎設施應該可靠、可重現、快速又可攜；Harbor 則被介紹為一個框架，能「在任何沙箱中，平行地讓任何代理人搭配任何模型執行任何任務」（[PDF 第 56-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=56)）。
- 基準測試要像軟體一樣維護，靠的是任務 QA、CI/CD、指明該重跑、重新評分還是沿用的版本管理，以及每項結果的收據（[PDF 第 59-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=59)）。
- 自動化評估與正式環境監測、人工審閱對話紀錄和系統化人工研究並列，各有各的取捨（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=63)）。

課程後面會繼續談評估：[第 13 講投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf)的標題是「評估基礎與基準測試設計」，並再次以 Terminal-Bench 作為基準測試的範例（[第 13 講，PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=45)）。

**帶著走的重點：** 如果評估是事實依據，就值得像對待程式碼那樣用心：精確的指示、真實的環境、與代理人隔開且以結果為準的驗證器、參考解答，以及用 oracle、前沿和作弊代理人做的品質檢查。基準測試一旦有人使用，就需要 CI/CD、指明哪些結果該重跑、重新評分或沿用的版本管理，以及讓任何人都能檢視結果的收據。

**學習檢核：** 你維護一個基準測試，收到兩份錯誤回報。在一項任務中，驗證器預期一則指示從未提到、且必須完全相同的日誌訊息，因此拒絕了正確的解答。在另一項任務中，指示要求一份摘要檔案，但沒有測試檢查它，所以略過它的執行仍然通過。這兩份回報各影響 PDF 第 49 頁混淆矩陣的哪一格？第一份回報可以靠放寬驗證器來修正，也可以在指示中寫明那則訊息。這兩種修正各會改變 PDF 第 61 頁 (x,y,z) 版本的哪一段？已收集的結果又該怎麼處理？

## 實務連結

**實務延伸：** 以下案例把「要求與驗證器一致」的原則應用到 Terminal-Bench 和 Harbor 之外。

| 課程概念 | 案例與證據 | 帶回自己系統的問題 |
| --- | --- | --- |
| 測試驗證器能否區分未完成與正確的成果。 | [代理人撰寫的標準答案](../field-notes/agent-written-answer-keys.md)：兩道重構練習在起始程式碼完全沒改的情況下就通過了。現在有一項結構檢查會拒絕這種情況，額外的輸入則能抓出結構正確但結果錯誤的改寫；這項實驗使用的是刻意構造的提交內容。 | 哪些正向與負向對照能揭露你的評分器漏掉的要求？ |
| 檢查交付成果，而不只是計畫。 | [影片成品驗證](../field-notes/agent-video-artifact-validation.md)：擁有者實際播放影片，兩項失敗才都暴露出來；檢視產出的草稿 JSON 找到了對應錯誤，修復後再讀回資料，確認修正有效。 | 你的驗證器實際檢查的是哪個成品或後置條件？還有什麼需要由人來判斷？ |

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture10.pdf
[lecture-video]: https://www.youtube.com/watch?v=7GW-9ug2nvw
