# 多代理人編排

**課程來源：** [第 8 講：單一代理人與多代理人系統](../lectures/08-multi-agent-systems.md#part-1-single-vs-multi-agent-systems-pdf-pages-7-15)與[編排模式](../lectures/08-multi-agent-systems.md#part-2-multi-agent-orchestration-patterns-pdf-pages-16-29) | [PDF 第 7-29 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=7)

## 核心問題

任務在什麼情況下能從多個代理人獲益？又由誰決定如何分配工作？

## 先看工作，再選擇安排方式

多代理人系統（multi-agent system）會把責任分配給多個代理人。單一代理人迴圈內重複呼叫模型，或並行呼叫工具，本身都不足以構成多代理人系統。代理人可以共用底層模型；重要的區別在於工作與決策如何分配。

第 8 講提出四種安排（[PDF 第 18-21 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)）：

| 安排 | 如何組織工作 | 要檢視的取捨 |
| --- | --- | --- |
| **獨立** | 代理人各自工作，再彙總輸出。 | 互動較少，但可能留下未解決的相依關係與重複工作。 |
| **集中式** | 編排者委派工作並整合結果。 | 委派明確，但編排者要承擔額外的上下文與決策成本。 |
| **分散式** | 代理人以對等身分協調。 | 互動較靈活，但多了歸屬與達成一致的問題。 |
| **混合式** | 集中監督與部分對等互動並存。 | 有更多溝通選擇，也有更多邊界要管理。 |

這些描述的是團隊組織。[工作流程與代理人](workflows-vs-agents.md)問的是另一個問題：由程式碼還是模型選擇下一步。以程式實作的 harness 可以維持執行，同時讓代理人自行選擇任務，如課堂的[工程代理人群案例研究](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm)所示。

## 與單一代理人基準線比較

先檢查任務是否有可以拆分的工作、互補的專業，或[有用的不同嘗試](inference-time-scaling.md#more-agents-and-correlated-answers)。然後衡量整個系統的品質、成本與延遲。代理人越多，可能會增加模型呼叫、溝通、重複上下文與整合工作。課堂的任務比較顯示，表現取決於工作內容與安排方式，不只是代理人數量（[PDF 第 22-23 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=22)）。

**實務延伸：** 搜尋三個獨立的文件集合，可能適合平行處理。改變一個 API 與所有呼叫端，則會產生需要明確歸屬與整合的相依關係。兩種任務都可以使用多個代理人，但第二種不只是同時派出工作者而已。

互動邊界請見[代理人溝通與委派](agent-communication-and-delegation.md)。如何維護相依關係與歸屬，請見[共用狀態與任務歸屬](shared-state-and-task-ownership.md)。

## 檢查你的理解

主導代理人委派兩項獨立搜尋，再根據回報撰寫答案。這是哪一種編排方式？在斷定它比單一代理人更好之前，還要衡量哪些額外成本？
