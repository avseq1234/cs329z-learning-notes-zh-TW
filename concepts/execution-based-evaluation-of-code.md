# 以執行為基礎的程式碼評估

**課程來源：** [第 18 講：評估 I](../lectures/18-coding-and-software-agents.md#part-3-evaluation-i---from-code-similarity-to-real-software-tasks-pdf-pages-26-50) | [PDF 第 28-33 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=28)、[第 46-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46)和[第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=80)

## 核心問題

測試通過，能確立關於產生的程式碼的什麼？又可能留下什麼未知？

## 在重要的地方檢查行為

以執行為基礎的評估會執行提交的程式碼，並把觀察到的行為與標準比對。在課堂的階乘例子中，遞迴實作對輸入 5 回傳 120。另一份看起來更像參考答案的候選程式碼則回傳 24，因為它漏乘了最後一個因數。測試直接檢查要求的結果。[PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=29)

| 基準測試 | 執行什麼 | 通過能確立什麼 |
| --- | --- | --- |
| **HumanEval** | 補完的 Python 函式。 | 函式在受測案例上產生預期的結果。[論文](https://arxiv.org/abs/2107.03374) |
| **SWE-bench** | 套用候選 patch 之後的 repo。 | Patch 處理了受測的 issue 行為，並保留了測試套件所檢查的既有行為。[論文](https://arxiv.org/abs/2310.06770) |
| **ProgramBench** | 針對參考執行檔重新實作並建置出的程式。 | 新程式在基準測試觸及的行為上與參考程式相符。[論文](https://arxiv.org/abs/2605.03546) |

## 區分「套用 patch」和「解決任務」

能套用的 patch，是指可以安裝到指定的 repo 快照上。**Fail-to-pass 測試**應該在修復前失敗、修復後通過，顯示 patch 改變了目標行為。**Pass-to-pass 測試**應該在修復前後都通過，提供在那些案例上沒有退步的證據。Patch 可能順利套用，卻仍在其中任一組失敗。[PDF 第 46-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46)

行為測試允許與歷史修正不同的實作，只要滿足受測的要求即可。涵蓋範圍和公平性仍然重要。測試套件可能漏掉某項退步，也可能因為要求任務從未指明的東西，而拒絕有效的解法。見[評分器設計與證據](grader-design-and-evidence.md)和[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

## 區分「評分」和「嘗試過程中的回饋」

以執行為基礎的評分器，可以在單次提交之後才執行。在 InterCode 這類互動式協定中，模型工作時也看得到執行結果，並能修改下一個動作。兩項評估可以使用相同的最終檢查，卻給系統不同的調查和復原機會。比較它們的結果時，請回報工具和回合預算。[PDF 第 34-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=34)

## 檢查你的理解

某個 patch 可以套用，也通過了針對所回報錯誤的測試，但有一項既有行為沒有通過回歸測試。每項檢查各確立了什麼？如果兩份實作都通過完整的測試套件，接下來你會測試什麼來比較它們的效能？
