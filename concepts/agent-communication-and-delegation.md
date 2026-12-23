# 代理人溝通與委派

**課程來源：** [第 8 講：溝通](../lectures/08-multi-agent-systems.md#part-3-communication-pdf-pages-30-49) | [PDF 第 30-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=30)

## 核心問題

代理人交換資訊時，由誰接收？互動的責任是否也隨之轉移？

<a id="separate-the-interaction-from-its-transport"></a>

## 把互動與傳輸方式分開

課堂區分了幾種機制：

| 機制 | 改變了什麼？ | 要檢視的邊界 |
| --- | --- | --- |
| **對話** | 代理人交換訊息並互相回應。 | 有誰參與、各自看到哪些歷史，以及對話何時停止。 |
| **代理人作為工具（agent as tool）** | 呼叫者向專門代理人要求工作，並收到結果。 | 呼叫者仍負責繼續整體互動。 |
| **交接（handoff）** | 互動的控制權轉移給另一個代理人。 | 由哪個代理人處理下一次回應，以及轉移時附帶哪些上下文。 |
| **共用留言板** | 代理人發布資訊，讓其他代理人發現或使用。 | 誰可以讀取或寫入，以及相關訊息如何送達每個代理人。 |
| **A2A** | 以協定支援與遠端代理人之間的探索與交換。 | 能力、訊息、任務進度與結果產物。 |

A2A 本身並不決定遠端代理人是作為工具，還是接手互動。協定的選擇與委派政策是兩回事。課堂把 A2A 放在代理人之間，把 MCP 放在代理人與工具之間（[PDF 第 45-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=45)）；後者請見[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)。

<a id="communication-does-not-settle-ownership-or-authority"></a>

## 溝通不能決定歸屬或權限

訊息可以回報進度，卻不指派責任；任務狀態更新也不同於交付成果。同樣地，收到另一個代理人的指示，並不能證明它有權改變目標或授權動作。課堂的共用留言板事件說明，共用服務可能成為預定互動設計之外的溝通管道（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)）。

**實務延伸：** 如果客服代理人請日誌專門代理人提供報告，再自己回覆使用者，這就是「代理人作為工具」的互動。如果專門代理人接手對話，並向使用者追問，這就是交接。無論哪種情況，都要明確決定它會收到哪些證據與歷史，而不要假設所有上下文都是共用的。

[多代理人編排](multi-agent-orchestration.md)說明由誰組織團隊；[共用狀態與任務歸屬](shared-state-and-task-ownership.md)則說明如何追蹤互相依賴的工作。

## 檢查你的理解

遠端的專門代理人回傳一份 A2A 產物，由呼叫者撰寫最終回應。對話的歸屬是否一定已經轉移？什麼資訊能確認發生了交接？
