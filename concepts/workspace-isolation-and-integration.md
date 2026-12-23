# 工作區隔離與整合

**課程來源：** [第 8 講：worktree 隔離](../lectures/08-multi-agent-systems.md#worktree-isolation-separate-editing-then-integrate)、[CooperBench](../lectures/08-multi-agent-systems.md#cooperbench-individual-success-does-not-establish-team-success)和[工程 swarm](../lectures/08-multi-agent-systems.md#separate-workspaces-shared-integration-point) | [PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)、[第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=74)和[第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)

## 核心問題

如果代理人各自編輯專案的不同副本，我們避免了哪些衝突？還剩下什麼？

<a id="separate-editing-from-integration"></a>

## 把編輯和整合分開

第 8 講提議用各自的簽出目錄和分支，減少代理人工作時的干擾，之後再合併、解決衝突，並測試合併後的結果。課堂的編譯器案例研究使用容器中各自獨立的本地 clone；隔離的原則相同，但不需要 `git worktree` 命令。

| 邊界 | 有什麼幫助 | 還剩下什麼 |
| --- | --- | --- |
| **各自的工作檔案** | 一個工作者的本地編輯，不會立刻覆寫另一個工作者的檔案。 | 變更可能逐漸分歧，或做出互不相容的假設。 |
| **透過 Git 整合** | 合併貢獻，並揭露文字衝突。 | 乾淨的合併仍可能引入行為衝突。 |
| **測試合併後的程式碼** | 檢查各項功能在受測條件下能否一起運作。 | 涵蓋範圍和驗證器品質會限制證據的效力。 |

CooperBench 具體說明了這項區分：代理人各自處理可以相容的功能需求，之後再合併修補，對合併後的程式碼執行兩個功能的測試。只在本地完成，不足以證明團隊成功。

## 歸屬仍然重要

角色分工指派任務，資源分工劃分可以編輯的區域，協商則解決互相競爭的計畫（[PDF 第 65-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)）。這些模式和隔離的工作區互補。兩個代理人可以編輯不同檔案，卻對連接兩者的 API 有不同認定。

**實務延伸：** 假設 A 更改了某個函式的回傳型別，B 在另一個分支更新呼叫端。即使 B 使用舊型別，Git 仍可能順利合併兩個檔案。請先定義介面約定，再測試合併後的行為。如何讓約定清楚可見，請見[共用狀態與任務歸屬](shared-state-and-task-ownership.md)。

<a id="workspace-separation-is-not-complete-security-isolation"></a>

## 分開工作區，不等於完整的安全隔離

**實務延伸：** 只有各自的目錄或簽出，無法隔離憑證、資料庫、部署目標或網路服務。容器會增加其他邊界，但實際設定才是關鍵。請明確找出共享資源和存取控制，不要只憑「工作區」這個詞推斷有安全保證。這和[代理人 harness 設計](agent-harness-design.md)有關。

## 與實務的連結

[植入缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#problems-found-while-running-the-test)描述了一次在小型 Python 儲存庫上測試程式碼審查規則的過程，以審查和修正的輪次進行：審查代理人檢查變更，修正變更，再於第 2 輪審查修正。測試期間，某位審查者的工作副本「差點在它眼前改變」：作者「差點在第 1 輪審查者仍在讀取的目錄中，提交第 2 輪的修正」。審查者引用的程式碼和測試輸出顯示，它在提交之前就已讀過檔案，所以結果得以保留。之後的第 2 輪測試改為使用另一份儲存庫副本。作者把這次差點出錯，連結到本頁所說的編輯和整合分離，稱它是「同樣的問題，只是發生在共用一個目錄的審查者和作者之間：審查者的證據，依賴檔案在它讀取期間不改變」。這是貢獻者的系統，不是課程例子。

[測試資料庫隔離實務筆記](../field-notes/worktree-test-database-isolation.md)描述了另一種邊界：代理人已經有各自的 worktree，但複製的環境檔讓它們指向相同的本地資料庫。一個 session 重建資料庫，就讓另一項任務的測試基準線失效。貢獻者為每項任務分配一組資料庫，由該任務各儲存庫的 worktree 共用，並讓清理依照 manifest 進行。記錄下來的建置和測試執行，能證明的範圍比受控的並行隔離實驗更窄。這是第一手經驗，和課程的主張分開。

## 檢查你的理解

兩個代理人在各自的 clone 中修改不同檔案。合併成功，但整合測試失敗，因為它們假設的 API 行為不同。哪一道邊界發揮了作用？缺少的是哪一項約定？
