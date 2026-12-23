# 代理人記憶的類型與表示方式

**課程來源：** [第 7 講：代理人記憶的類型](../lectures/07-agent-memory-architectures.md#part-2-types-of-agent-memory-pdf-pages-14-22) | [PDF 第 14-29 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=14)

## 核心問題

我們說代理人「記得」時，它保留的是哪一種資訊？這些資訊又如何送達模型？

<a id="separate-role-representation-and-access"></a>

## 區分角色、表示方式與存取途徑

課堂用 CoALA 區分四種記憶角色（[PDF 第 16-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=16)）：

| 角色 | 回答的問題 | 典型內容 |
| --- | --- | --- |
| **工作記憶（working）** | 現在做這個決策時，有什麼可用？ | 目前的上下文：目標、訊息、觀察與檢索到的材料 |
| **情節記憶（episodic）** | 發生過什麼？ | 對話紀錄與動作軌跡 |
| **語意記憶（semantic）** | 知道什麼？ | 事實、偏好與一般知識 |
| **程序性記憶（procedural）** | 任務如何執行？ | 指示、規則與技能 |

檢索到的對話仍是情節資訊，同時也成為工作記憶的一部分。對一段文字來說，這些角色不必是互斥的標籤。

[PDF 第 21 頁對參數與上下文的區分](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=21)問的是另一個問題。**參數記憶（parametric memory）** 透過訓練編碼在模型權重中；**上下文記憶（context memory）** 則由目前輸入提供。檢索事實或技能，會改變模型能使用的內容，但不會更新權重。投影片把回想對話視為上下文記憶，而不是模型權重中可搜尋的日誌。

儲存方式是另一種選擇：檔案、資料庫紀錄與圖形關係，都可以表示不同的記憶類型（[PDF 第 24-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=24)）。語意記憶不一定要用向量搜尋，程序性記憶也不一定要用特定檔案格式。為什麼光是保留資訊，下一次呼叫仍不一定看得到，請見[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

[第 1 講的記憶一節](../lectures/01-introduction-to-agentic-systems.md#agent-memory)介紹了上述四種角色中的三種（情節、語意與程序性），並在「受人類長期記憶系統啟發」的架構中，只依內容為記憶分類（[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=46)）。例子來自兩個系統。在情節與語意記憶方面，generative agents 依時間遠近、重要性與相關性，檢索帶有時間戳記的事件，並從觀察中寫下反思；在程序性記憶方面，Voyager 則維護一個程式碼技能庫（[PDF 第 47-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=47)）。

## 目前團隊狀態與回憶過往經驗

[第 8 講的協調基礎設施](../lectures/08-multi-agent-systems.md#part-4-coordination-infrastructure-and-patterns)加入了多代理人的觀點（[PDF 第 54-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=54)）。任務帳本記錄目前計畫、指派、阻礙與進度；共用經驗記憶則回想先前有用的工作。它們可以使用相似的儲存方式，但回答的是不同問題。

G-Memory 說明了彼此連結的表示方式：互動圖儲存代理人互動，查詢圖為相關任務建立索引，洞察圖則保留可以推廣的經驗。這是一種架構的組織方式，不是另外的通用記憶類型。檢索到的情節或經驗，只有在系統提供給相關代理人時，才能用於決策。

**實務延伸：** 「B 現在負責這項任務」不該當成「所有未來任務如何運作」的長期經驗。請把目前歸屬與可重複使用的經驗分開，並依各自用途更新。請見[共用狀態與任務歸屬](shared-state-and-task-ownership.md)。

## 實務延伸：為一項偏好分類

一段關於偏好走道座位的已儲存對話，是情節歷史。從中擷取的個人檔案條目，是語意資訊。預訂座位的指示，則是程序性內容。只要放進下一個提示詞，其中任何一種都會成為工作記憶可用的內容。這是用來說明類別的例子，不是另一個課程例子。

## 與實務的連結

[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md#reading-this-against-lecture-7)描述的設計，為程序（工作流程與 skill 檔）與知識（精簡後的經驗）各自提供儲存區，但進度，也就是「未完成工作的狀態」，卻沒有。結果，每個進行中的專案都保留了交接檔案，記錄狀態、進行中的工作、下一步，以及等待作者處理的項目。作者因此提議，為每個專案建立有固定 schema 的進度儲存區。這會讓進度有自己的儲存區，與精簡後的經驗分開，就像本頁把任務帳本與共用經驗記憶分開一樣。

這是貢獻者使用單一系統的經驗，不是課程例子。

## 檢查你的理解

如果一項偏好從 Markdown 檔移到資料庫，它的記憶類型改變了嗎？如果把它檢索到提示詞中，模型的權重改變了嗎？
