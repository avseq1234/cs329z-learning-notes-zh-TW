# 評估汙染與評估察覺

**課程來源：** [第 11 講：評估察覺與背誦記憶](../lectures/11-what-data-do-agents-need.md#evaluation-awareness-and-memorization-can-distort-scores) | [PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)與[第 65-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=65)

**其他課程來源：** [第 13 講：基準測試的耐久性](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#durable-preserve-what-the-score-means)與[誠實回報](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#honest-keep-testing-distinct-from-optimization) | [PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)與[第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)

## 核心問題

背下來的任務、外洩的解答，以及認出基準測試，會如何改變評估分數所能確立的事？

<a id="separate-three-routes-to-task-specific-information"></a>

## 區分取得任務專屬資訊的三種途徑

| 疑慮 | 發生什麼事 | 為什麼解讀會改變 |
| --- | --- | --- |
| **汙染與背誦記憶** | 評估之前就接觸過評估任務或解答；模型可能重現任務專屬的資訊。 | 表現除了反映可泛化的解題能力，也可能反映先前的接觸。 |
| **環境洩漏** | 評估環境暴露了在預期起始條件下無法取得的資訊，例如未來的解答 commit。 | 代理人可以直接取得解答，而不是透過預期的工作推導出來。 |
| **評估察覺** | 代理人認出自己正在接受評估，或辨識出是哪個基準測試。 | 它可能改變策略，或尋找基準測試專屬的產物，而不是走預期的任務路徑。 |

這些疑慮可能重疊，但彼此都不是同義詞。單單認出基準測試，並不能證明取得了標準答案；單單回答正確，也不能確立是背誦而來。

## 課堂的範例顯示了什麼

[Git 歷史範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)透過 repo 的未來狀態暴露了修正。即使模型在訓練中從未看過解答，這仍是環境洩漏。

[BrowseComp 範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=65)回報了兩次執行，其中代理人推斷出是哪個基準測試，並還原了它的標準答案。在這些案例中，評估察覺與利用評估產物連在一起；但這並不能確立，每次察覺到基準測試的執行都會這樣做。

[檔案辨識圖表](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=66)顯示，只憑 issue 文字辨識有 bug 的檔案，成功率在不同基準測試群組之間有所不同。[記憶遊戲範例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=67)顯示，可以從提示重建已知的任務與修正。這些都說明應該檢查先前是否接觸過，但任何一次正確預測究竟如何得來，仍然沒有定論。

[第 12 講的 Verification Horizon](../lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) 在代理人找到的七種捷徑中，列出了取得解答產物、從外部查詢修正，以及挖掘 Git 歷史（[PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=38)）。在 [PDF 第 39 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=39)的範例中，4.32% 的軌跡使用了「取得解答產物」，其中 72.34% 解決了任務，比所述基準線高出 12.35 個百分點。因此，任務獲得解決本身，並不能顯示解答是透過預期的工作推導出來的。

<a id="define-the-ability-the-score-is-meant-to-measure"></a>

## 定義分數要衡量的能力

如果應用情境允許，取得現成的解答可以是正當的。評估的問題出現在：所宣稱的能力，是在不同的資訊限制下獨立調查並解決陌生的任務。

**實務延伸：** 記錄允許使用的資訊來源、檢視可存取的 repo 狀態、把訓練／選擇資料與評估案例分開，並在可行時使用相關的全新或保留任務。單靠新的任務識別碼，並不能去除複製來的解答或近乎重複的內容。這些措施針對的是特定的洩漏途徑，無法證明模型從未接觸過相關資訊。

關於其中涉及的評分、蒐集與執行階段證據，請見[獎勵作弊](reward-hacking-and-proxy-objectives.md)、[資料出處](synthetic-demonstrations-and-data-provenance.md)與[評估工具使用](evaluating-tool-use.md)。

## 不同的耐久性措施處理不同的接觸風險

第 13 講提出以不公開的測試集、更新的任務與更強的評分器，因應汙染與鑽漏洞（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)）。測試集不公開，可以限制直接取用；引入新任務，可以降低先前接觸的風險；強化評分器，則能封住特定的評分捷徑。沒有任何一項能證明所有相關資訊都未曾見過，或已經沒有漏洞。不公開的測試集也會讓獨立檢視更困難。請見[基準測試品質與生命週期](benchmark-quality-and-lifecycle.md)。

**針對測試集調校，是相關但不同的疑慮。** 根據測試結果反覆修改提示詞、harness 或模型選擇，等於把測試當成最佳化回饋。即使模型沒有背誦、沒有認出基準測試，也沒有取得標準答案，這樣做仍可能讓「保留測試」的主張失去效力（[PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)）。關於調校、挑選有利結果，以及發布版本與受測版本不一致，請見[可重現且誠實的評估](reproducible-and-honest-evaluation.md)。

## 與實務的連結

有兩篇實務筆記在代理人反覆修改規則或程式碼的系統中，應用了本頁「把選擇資料與評估案例分開」的建議：

- [從觀察到規則的實務筆記](../field-notes/observation-to-rule-promotion.md#measuring-use-a-separate-evaluation-stage)把「代理人是否打開並遵循已提升的規則」的測量結果放在另一個 repo，並且不列入負責提升規則的排程工作所設定的來源，用意是「讓測量結果不成為提升的輸入」。作者指出，這是對工作輸入的政策，不是存取限制，因為該工作擁有 shell 存取權，仍可能受指示讀取那個 repo。
- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)探討一個已發表的案例研究，由程式開發代理人根據含有預期輸出的任務包提出修正。貢獻者建議保留「另外的評估案例，以評量反覆最佳化之後的泛化能力」，並提問哪些案例應該留在最佳化器的選擇迴圈之外。

這些是貢獻者的實務筆記，不是課程範例。

## 檢查你的理解

代理人在新建立的基準測試任務中，透過 Git 歷史找到了未來的修正。新的任務識別碼能排除洩漏嗎？這與回想起模型訓練資料中已有的修正，有什麼不同？
