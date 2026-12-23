# Tax AI：把從業人員的更正變成經過評估的產品變更

**貢獻者：** [@bohr109](https://github.com/bohr109)

**來源類型：** 以一篇工程文章為基礎的公開案例研究；不是第一手部署經驗，也不是程式碼稽核。

**證據依據：** 來源文章中的工作流程與說明範例。這裡沒有獨立驗證其回報的成果；與 Meta-Harness 的比較以及提議的檢查，都是我們的解讀。

**主要來源：** OpenAI 與 Thrive Holdings，[Building self-improving tax agents with Codex][tax-ai]，2026 年 5 月 27 日發表；閱讀日期為 2026 年 10 月 21 日。

**課程連結：** [第 9 講：Meta-Harness](../lectures/09-optimization.md#meta-harness-a-separate-optimizer-edits-the-harness)；[代理人驅動的最佳化迴圈](../concepts/agent-driven-optimization-loops.md)；[LM 程式與指標導向的最佳化](../concepts/lm-programs-and-optimization.md)；[以回饋為依據的修訂](../concepts/feedback-grounded-revision.md)。

## 案例與背景

### 核心問題

專家更正代理人的輸出之後，這項更正如何變成有用的工程任務，而不只是「把代理人變得更好」這種模糊的指示？

### 已發表的案例

Tax AI 根據文件準備要提交給稅務引擎的內容，供從業人員審查。文章描述了一個迴圈：從專家更正與正式環境的執行紀錄，到經過審查的發現、有針對性的評估、Codex 的修改、回歸檢查與候選 PR。工程師保有對架構與發布的責任。模糊的案例會回到產品團隊。[來源][tax-ai]

## 做法與證據

單看一項更正，它反映的可能是擷取、對應、未支援的行為、稅務判斷或工作流程雜訊。系統會先把反覆出現的差異分組並審查，再把它們變成範圍明確的工程任務。執行紀錄保存了從來源文件，經過擷取欄位與出處，到提交與更正的完整路徑。[來源][tax-ai]

<a id="example-a-missing-rental-property-field"></a>

### 範例：缺漏的出租房產欄位

文章的簡化範例談的是遺漏「公平租金出租天數」（fair rental days）的數值。任務包含有代表性的輸入、預期輸出、執行紀錄、程式碼與驗證命令。Codex 可以調查 schema、來源選擇、擷取、對應或評分，提出修正，執行有針對性的評估與回歸評估，再提交 PR。唯讀的正式環境證據與可寫入的任務 worktree 是分開的。[來源][tax-ai]

這是來源文章用來說明的工作流程，不是我們重現過的事件。我們沒有檢視不公開的實作，也沒有獨立驗證文章對成果的主張。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://images.ctfassets.net/kftzwdyauwt9/66IxJ8X23KIvkR3QCtzhvc/8238219b7eaf3617e613db1afc06588d/Diagram1-desktop-dark.svg?w=3840&amp;q=90">
  <img src="https://images.ctfassets.net/kftzwdyauwt9/14ohYkXRcxCQKGyNLJJJtz/049cb1f27efc305c10b22c4e76bab0a1/Diagram1-desktop-light.svg?w=3840&amp;q=90" alt="原始圖表：把欄位層級的更正歸納成失敗模式，並挑選可處理的模式，作為範圍明確的評估任務">
</picture>

*原始圖表由 OpenAI 與 Thrive Holdings 製作，嵌入自 [Building self-improving tax agents with Codex][tax-ai] 的「Product traces turn corrections into evals.」一節。它說明如何把更正歸納成評估目標；圖中的數值與計數出自來源，不是我們的測量結果。如果外部圖片無法載入，請循文章連結前往該節。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://images.ctfassets.net/kftzwdyauwt9/2fjATVahNRDl7IasIMcG9H/b08693672021afc76cadb6f52460d483/Diagram3-desktop-dark.svg?w=3840&amp;q=90">
  <img src="https://images.ctfassets.net/kftzwdyauwt9/6on5WyXaXPhYX9JsuTgatH/9123a4810d89e65b975c293cf141dab8/Diagram3-desktop-light.svg?w=3840&amp;q=90" alt="原始的 Tax AI 迴圈：串連正式環境執行紀錄、失敗訊號、評估與產品變更，並由 Codex 使用執行紀錄、評估、repo 程式碼與 skill">
</picture>

*原始圖表由 OpenAI 與 Thrive Holdings 製作，嵌入自[來源文章][tax-ai]的「The finding becomes a hill to climb for Codex.」一節。圖片未經修改。它描繪的是產品的改進迴圈，不是 Meta-Harness 的架構。如果外部圖片無法載入，請循文章連結前往該節。*

## 經驗與取捨

<a id="practical-extension-what-would-make-this-loop-trustworthy"></a>

### 實務延伸：怎樣才能讓這個迴圈值得信賴？

以下是我們提出的工程問題，並不是在實作中驗證過的額外控制措施：

- **先裁決回饋，再針對它最佳化。** 人的編輯指出了差異；要判定原本的輸出是錯的，則需要背景資訊與合適的審查者。否則，回饋資料集可能把真正的錯誤與需求變更混在一起。
- **把證據與評估的角色分開。** 不可變更的執行紀錄有助於診斷，但不會讓評分器變正確。預期輸出與評分規則仍需要驗證。
- **另外審查評分器的改動。** 修正無效的評分器可能是正當的。但如果沒有審查評估的改動並以一致的方式重新比較，改動評分器而得到的較高分數，就不能證明任務行為變好。
- **測試觸發案例以外的情況。** 針對某個缺漏欄位的修正，也應該在其他支援的案例上檢查是否造成回歸。請保留另外的評估案例，以評量反覆最佳化之後的泛化能力。
- **把提議與發布分開。** 通過檢查的候選變更，仍需要部署所要求的權限與審查。

這些問題把案例與[以指標驅動的最佳化](../concepts/lm-programs-and-optimization.md#optimize-what-the-metric-measures)和[評估權限](../concepts/agent-driven-optimization-loops.md#practical-extension-preserve-evaluation-authority)連結起來。它們避免把所有的人為更正自動當成訓練標籤，也避免把所有的分數上升當成產品改進。

## 課程連結

### 與 Meta-Harness 的連結

以下比較是我們對這個案例與課堂內容的解讀，並不是主張 Tax AI 實作了 Meta-Harness 論文。

| 設計問題 | 課堂的 Meta-Harness 範例 | 如何解讀 Tax AI 案例 |
| --- | --- | --- |
| **改進的是什麼？** | 圍繞在解題 LLM 外的 harness。 | 範圍明確的產品管線；可以修改的地方不只 harness 程式碼。 |
| **什麼引導最佳化器？** | 儲存的程式碼、執行紀錄與評估分數（[PDF 第 110 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=110)）。 | 圍繞經審查的失敗模式所整理的證據。 |
| **有用的類比是什麼？** | 代理人提出一種實作，並評估其任務表現。 | 由程式開發代理人處理執行業務任務的系統。業務任務代理人與改進流程是不同的角色。 |

共通的模式是**證據 -> 候選變更 -> 經評估的結果**。這讓本案例成為與第 9 講第 4 部分的具體連結。稱它為自我改進，本身並不表示用了某種訓練權重的演算法：改進產品程式碼與訓練模型權重是不同的機制。

## 限制與未解問題

### 未解問題

你會如何判斷哪些專家編輯代表真正的失敗？如果某項改進同時改變了產品與它的評分器，什麼樣的獨立證據能讓人有理由接受？哪些案例應該留在最佳化器的選擇迴圈之外？

[tax-ai]: https://openai.com/index/building-self-improving-tax-agents-with-codex/
