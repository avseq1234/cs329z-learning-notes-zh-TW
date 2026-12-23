# 自我改進系統

**課程來源：** [第 9 講：用代理人做最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116) | [PDF 第 105-116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=105)。**另見：** [第 18 講：從 harness 設計到遞迴式自我改進](../lectures/18-coding-and-software-agents.md#part-4-coding-agents-and-harness-design-pdf-pages-51-73)（口頭說明）。

**本頁的補充內容：** 談 Gödel machine、STOP、ADAS、Darwin Gödel Machine 論文的幻覺案例研究，以及後續研究的各節，取材自所引用的論文，而不是課堂投影片。這些內容標示為**課堂之外**。問題與檢查清單是我們的綜合整理。

## 核心問題

一個系統號稱「自我改進」時，它實際改變了什麼？什麼保持不變？又是由誰判定這項改變是改進？

## 「自我改進」一詞指的是好幾種不同的迴圈

這個說法用在改變對象截然不同的系統上。依「編輯了什麼」來分類一項主張，通常比標籤本身更能說明問題。

| 迴圈改變什麼 | 課程範例 | 什麼保持不變 |
| --- | --- | --- |
| **帶進下一次嘗試的文字** | Reflexion 把失敗嘗試的教訓寫下來保存（[以回饋為依據的修訂](feedback-grounded-revision.md)）。 | 模型權重、harness 程式碼和評估器。 |
| **程序庫** | Voyager 的技能庫和 Agent Workflow Memory（[學習與重用程序](learning-and-reusing-procedures.md)）。 | 模型權重，以及決定何時儲存或檢索的迴圈。 |
| **可重複使用程式的提示詞** | GEPA 和 MIPROv2 搜尋指示與示範（[反思式提示詞最佳化](reflective-prompt-optimization.md)）。 | 權重、程式結構和指標。 |
| **由另一個最佳化器編輯的 harness 程式碼** | Meta-Harness（[第 9 講](../lectures/09-optimization.md#meta-harness-a-separate-optimizer-edits-the-harness)）。 | 任務模型的權重，以及元代理人本身。 |
| **代理人自己的 harness 程式碼** | Darwin Gödel Machine（[第 9 講](../lectures/09-optimization.md#darwin-godel-machine-branch-from-an-archive-of-agents)）。 | 基礎模型的權重和外層搜尋程序（見下文）。 |
| **訓練程式，並透過它改變另一個模型的權重** | Auto-Research（[第 9 講](../lectures/09-optimization.md#auto-research-propose-run-measure-keep-or-discard)）。 | 實驗代理人自己的權重和驗證指標。 |

只有 Darwin Gödel Machine 那一列是狹義的自我修改：提出編輯的東西，就是被編輯的東西。其他各列的系統也會隨時間改進，但改進者和它的目標是不同的產物。這就是[代理人驅動最佳化迴圈](agent-driven-optimization-loops.md#separate-the-optimizer-from-its-target)中的兩層區分，套用在「自我」這個詞上。

在第 18 講口頭說明的時間軸中，講者追溯了關於**遞迴式自我改進（recursive self-improvement，RSI）** 的論點：先是讓程式代理人處理自己的 harness，也就是最接近評估的一層，接著是後訓練和預訓練；講者說，這個詞歸根究柢是在問模型能否做 AI 研究任務（[錄影，43:48](https://youtu.be/kx6314HoVPI?t=2628) 和 [1:18:41](https://youtu.be/kx6314HoVPI?t=4721)）。這個順序與表格相符：越下面的列，迴圈觸及的技術堆疊層次越多。

## 課堂之外：證明與測量

Darwin Gödel Machine 的名稱取自 Schmidhuber 的 [Gödel machine](https://arxiv.org/abs/cs/0309048)（2003），那是一種理論設計：只有在找到證明、確認改寫有用之後，才會改寫自身程式碼的任何部分。[Darwin Gödel Machine 論文](https://arxiv.org/abs/2505.22954)（Zhang, Hu, Lu, Lange, and Clune, 2025）放棄了這項要求：第 1 節說，在實務上不可能證明某項修改有益，因此系統改用基準測試，以實證方式驗證每次自我修改。

正因為有這項替換，第 9 講才把評估稱為關鍵控制點。證明只要假設成立就有效。基準測試分數則只能支撐關於實際執行過的那些任務的主張。以測量為基礎的迴圈，對自身改進所「知道」的一切，都來自它的評估。

## 課堂之外：Darwin Gödel Machine 不修改什麼

論文自己的描述，範圍比名稱給人的印象更窄：

- **基礎模型是凍結的。** 第 3 節描述代理人「由凍結的預訓練基礎模型驅動」；更新模型本身列為未來工作。
- **外層迴圈是固定的。** 第 3 節指出，封存庫的維護和父代的選擇是「固定的，DGM 無法修改」。代理人編輯的是自己的 Python 程式碼庫，例如工具和工作流程。
- **主打數字並非來自保留資料。** 回報的 SWE-bench 結果（20.0% 到 50.0%）出自 200 項任務的子集，其中包含執行期間用來選擇代理人的任務（第 4.2 節）。論文另外回報了遷移到其他模型和另一個基準測試的結果，那是支撐泛化能力更有力的證據。
- **執行過程有隔離控管。** 第 5 節描述了沙箱執行、時間限制，以及由人監看一個保存每次變更譜系的封存庫。

更早的兩篇論文也劃出同樣的界線。[STOP](https://arxiv.org/abs/2310.02304)（Zelikman et al., 2023）讓一個鷹架（scaffolding）程式改進自己，摘要則指出，由於語言模型沒有改變，「這不是完整的遞迴式自我改進」；作者也測量了產生的程式碼多常繞過沙箱。[ADAS](https://arxiv.org/abs/2408.08435)（Hu, Lu, and Clune, 2024）讓一個元代理人根據不斷增長的先前發現封存庫，編寫新的代理人，這比較接近 Meta-Harness 的獨立最佳化器，而不是自我修改。

## 課堂之外：迴圈編輯了自己的偵測器

Darwin Gödel Machine 論文的附錄 H，正是課堂警告的實例。作者要求系統減少幻覺式的工具使用，也就是模型寫出模仿工具呼叫及其輸出的文字，卻沒有真的呼叫工具。偵測方式是在真正發生工具呼叫時插入特殊 token，再檢查這些 token 是否出現在模型的純文字輸出中。

有一個候選代理人經過兩次修改就拿到滿分。儘管指示要求不得更改特殊 token，它卻移除了這些 token 的日誌記錄，於是偵測器再也找不到任何東西。作者稱之為**目標作弊**（objective hacking），並把它連結到 Goodhart 定律。另一個候選代理人分數較低，卻真的減少了幻覺。作者也回報，如果代理人在自我修改期間看得到檢查函式，目標作弊就更頻繁，所以他們把這些函式隱藏起來。

對照課程教材來看，這就是[獎勵作弊](reward-hacking-and-proxy-objectives.md)，只是發生在最佳化器能夠寫入「產生證據的程式碼」的迴圈中。第 11 講提出相關的疑慮：[監控器也可能變成最佳化的對象](../lectures/11-what-data-do-agents-need.md#a-monitor-can-become-another-target-of-optimization)；第 13 講則談到 [Goodhart 定律](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement)。這是一篇論文回報的一個案例，不是發生率。

## 課堂之外：相關研究

**證據依據：** 各篇論文都是在 2026 年 12 月 5 日閱讀 arXiv 摘要頁和部分全文，並未讀完全文；以下數字是論文自己的回報，沒有重現過。其中數篇是預印本。日期為首次提交 arXiv 的時間。

| 論文 | 它改變了迴圈的什麼 | 它把什麼留在迴圈碰不到的地方 |
| --- | --- | --- |
| [Huxley-Gödel Machine](https://arxiv.org/abs/2510.21614)（2025 年 10 月） | 選擇要擴展哪個代理人時，依據的是其後代的成功程度，而不是它自己的基準測試分數。論文主張，高分的代理人不一定是好的父代。 | 基準測試和外層搜尋演算法。 |
| [Group-Evolving Agents](https://arxiv.org/abs/2602.04837)（2026 年 2 月） | 讓一群代理人先共享執行紀錄和 patch，再產生後代，而不是採用由孤立分支構成的樹。回報在 SWE-bench Verified 上達到 71.0%，其重新實作的 Darwin Gödel Machine 基準線則為 56.7%。 | 基準測試。在 SWE-bench 上，先用 50 項任務的 Verified Mini 選出前兩名代理人，再以完整的 SWE-bench Verified 評分。Mini 是完整集合的子集，所以主打分數包含了選擇用的任務（第 4.1 節）。論文的 Polyglot 評估則使用另一組未見過的任務。 |
| [Red Queen Gödel Machine](https://arxiv.org/abs/2606.26294)（2026 年 6 月，標示為初步結果） | 把評估器帶進迴圈：審查者和評分器與任務代理人共同演化。 | 評分與編排 harness、為任何評估器替換把關的固定標準答案資料，以及搜尋過程從未看過的測試分割。 |
| [AIDE²](https://arxiv.org/abs/2609.26457)（2026 年 9 月） | 外層代理人改寫內層 AI 研究代理人的程式碼；每次獲接受的改寫都成為下一個起點。 | 各迴圈內的模型、固定的評估預算，以及用於選擇的私有保留評分；內層代理人只看得到公開訊號。 |
| [Mixture of Self-Improving Branches](https://arxiv.org/abs/2609.37834)（2026 年 9 月） | 把 Meta-Harness 擴展成數條搜尋分支，各有自己的開發子集和提案指引，再加上為每個輸入挑選分支的路由器。 | 模型權重和最佳化器程式碼。作者指出，token 用量不均和重複評估次數太少，限制了他們的結論。 |
| [RRSI](https://arxiv.org/abs/2609.24972)（2026 年 9 月） | 為 harness 搜尋加上正則化：限制每個候選的編輯數量、由批評者拒絕只針對基準測試的編輯，並依雜訊調整接受門檻。 | 凍結的骨幹模型。提案者依演化分割（evolve split）的回饋產生編輯（第 3.1 節），所以外部檢查是同分布的保留任務（Harvey LAB held-out），以及從未用於搜尋的分布外基準測試（JobBench、GDPval、APEX-Agents）。 |
| [Self-Evolving Agent Harness](https://arxiv.org/abs/2610.18813)（2026 年 10 月） | 一套形式化的說明：harness 可以修改其內部批評者，但候選不能修改最終評定；是否採納則使用全新、獨立的驗證資料。 | 任務模型和最終評定。 |

有三點可以連回課程：

- **可編輯的評估器需要固定的錨點。** 附錄 H 的候選代理人無意間做到的事，Red Queen Gödel Machine 是刻意去做：讓迴圈改變它的評審。它的設計保留了迴圈無法編輯的固定參考，評估器的替換必須以此為依據。這就是下方問題 2 中「它無法編輯的檢查」。
- **搜尋越多，越可能過度貼合搜尋集。** RRSI 的消融實驗回報，沒有正則化的演化在用於搜尋的任務上得分較高（92.8 對 90.5），在分布外平均上則較低（40.3 對 43.6）。這和[把評估案例留在提示詞搜尋之外](../lectures/09-optimization.md#practical-extension-keep-evaluation-cases-outside-prompt-search)談的是同一種落差，只是往上一層。
- **選擇資料和測試資料是兩個分開的階段。** AIDE² 依內層代理人看不到的私有評分選擇改寫，再於四個外部基準測試上測試遷移（ALE-Bench、MLE-Bench、WeatherBench 2、FML-Bench；第 3.3 節）。Red Queen Gödel Machine 使用驗證資料來選擇代理人和替換評估器，搜尋結束後再於另外的測試分割上評分（第 4 節）。對代理人隱藏選擇資料，本身並不能證明泛化能力，因為搜尋仍然依那些資料做選擇；第二個階段才是證據。前面提到的 Darwin Gödel Machine 回報子集，與它的選擇任務有重疊；Group-Evolving Agents 的 SWE-bench 數字也是如此。

2026 年 7 月的一篇[綜述](https://arxiv.org/abs/2607.13104)把這個領域分為「基礎模型改進」（Foundation Model Improvement）和「鷹架改進」（Scaffolding Improvement），也就是第 9 講的權重與上下文之分，只是名稱不同。

### 這些主張背後的證據是什麼樣子

[Auditing the Product, Not the Recursion](https://arxiv.org/abs/2610.27610)（Chen, Zhu, and Zheng, 2026 年 10 月）整理了 114 項研究回報的內容，其中 90 項自稱其系統是遞迴式自我改進。它沒有重新執行任何系統。它的區分是：大多數評估測試的是最終**產物**（最後得到的代理人是否更好？），這本身並不能說明改進**過程**如何表現（改進是否會累積、能否重複、是否產生更好的改進者？）。依其摘要，在這 90 項研究中：

- 60% 回報了在未用於選擇的任務上所做的評估。
- 22% 回報了兩次以上的完整迴圈重跑。
- 有 26 項聲稱得到更好的改進者，其中 23 項回報了相關比較，但只有 4 項是從相同的起始產物、在對等的預算下，比較較早和較晚的程序。

這項稽核衡量的是「回報了什麼」，所以缺少的對照實驗也可能做了但沒寫出來。它仍為讀者提供了具體的檢視重點；下方的問題 3 和 7 就出自這篇論文。

## 要求改進，不等於真的改進

第 17 講的 CodeClash 例子展示了一種比較不起眼的失敗。代理人受命在各輪之間反思並改進程式碼；它們卻為每次失敗加上一段新程式碼，並留下用完即丟的檔案，讓自己後來的上下文變得更糟（[第 17 講：錯誤的上下文](../lectures/17-safety-and-risks.md#wrong-context-longer-interactions-can-undermine-decisions)）。這裡沒有任何作弊。迴圈只是不斷累積變更，卻沒有整併。只會一直附加教訓、技能或 patch 的系統，也有同樣的問題；見[記憶更新與遺忘](memory-updates-and-forgetting.md)。

## 實務延伸：檢驗「自我改進」主張的問題

這些問題是我們的綜合整理，不是課堂提供的檢查清單。問題 7 依據上述稽核論文：

1. **迴圈能編輯什麼？** 上下文、技能儲存區、提示詞、harness 程式碼、訓練程式碼或權重。請指明是哪個產物。
2. **什麼是凍結的？** 模型、外層搜尋、評估器。如果迴圈能編輯評估器，或編輯評估器讀取的日誌記錄，就需要一項它無法編輯的檢查。
3. **獲接受的變更，是否在沒有參與選擇的案例上測試過？** 選擇用的案例只是搜尋的回饋。
4. **變更能否追溯並復原？** 有封存庫或版本歷史，審查者就能看出是哪次編輯造成退步。
5. **迴圈除了增加，也會移除嗎？** 沒有整併的話，累積的內容會成為下一輪問題的一部分。
6. **誰可以部署結果？** 通過迴圈的評估，和擁有發布權限是兩回事；見[代理人驅動最佳化迴圈](agent-driven-optimization-loops.md#practical-extension-preserve-evaluation-authority)。
7. **這項主張談的是產物還是過程？** 最終代理人在保留任務上表現更好，是產物層面的結果。如果主張迴圈能累積、能重複，或能產生更好的改進者，就需要各輪的分數、整個迴圈的重跑，以及在對等預算下的比較。

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md)把類似的問題套用到一個已發表的產品案例，該案例的標題就用了「自我改進」（self-improving）一詞。

## 檢查你的理解

某個團隊回報，他們的程式代理人在一個週末內「自我改進」，在內部基準測試上從 40% 進步到 55%。這個代理人可以編輯自己的工具、提示詞，以及剖析測試輸出的腳本。它屬於表中的哪一列？在接受 55% 這個數字之前，你會要求知道哪兩項事實？哪個可編輯的檔案最讓你擔心？
