# 共用狀態與任務歸屬

**課程來源：** [第 8 講：協調基礎設施](../lectures/08-multi-agent-systems.md#part-4-coordination-infrastructure-and-patterns)與[工程群集](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm) | [PDF 第 52-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=52)與[第 87-89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)

## 核心問題

代理人如何知道目前的計畫、每項任務由誰負責，以及哪些先前的經驗有用？

<a id="give-different-records-different-jobs"></a>

## 讓不同的紀錄負責不同的工作

| 紀錄 | 主要問題 | 典型內容 |
| --- | --- | --- |
| **對話紀錄或執行紀錄（trace）** | 發生了什麼事？ | 訊息、工具呼叫和觀察。 |
| **任務帳本（task ledger）** | 目前的工作狀態是什麼？ | 目標、事實、計畫、負責人、相依關係、阻礙和進度。 |
| **任務認領（task claim）** | 目前由誰承接這項工作？ | 在工作者之間同步、看得見的歸屬紀錄。 |
| **共用經驗記憶** | 先前的工作能教這個團隊什麼？ | 檢索到的情節、任務關係和歸納出的教訓。 |

有了帳本，工作者就不必從整份對話紀錄重建目前的計畫。在 Magentic-One 中，任務帳本記錄事實、猜測和計畫；另一份進度帳本則檢查是否完成、是否陷入迴圈、進展如何，以及下一個發言者是誰（[PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)）。

G-Memory 處理的是跨經驗的回想：洞見圖保留抽象概念，查詢圖為相關任務建立索引，互動圖則保留代理人之間的互動（[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=58)）。目前的任務指派與先前任務的教訓可以存放在同一處，但用途不同。請見[代理人記憶的類型與表示方式](agent-memory-types-and-representations.md)。

<a id="ownership-needs-a-lifecycle"></a>

## 歸屬需要生命週期

編譯器案例研究示範了如何認領工作、在本機實作、透過 Git 整合，再釋出認領。之後的工作階段會讀取進度檔案（[PDF 第 87-88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)）。認領傳達的是歸屬；它不能證明承諾的變更已經實作或驗證。

**實務延伸：** 有用的任務紀錄會明確寫出負責人、相依關係、預期結果和驗收證據。過時的認領可能擋住工作，兩個工作者也可能依照不同版本的計畫行動。請決定更新如何讓大家看到、互相競爭的認領如何處理，以及遭放棄的工作如何重新指派。這些是設計問題；寫一個 Markdown 檔案，並不會自動提供這些保證。

角色分工指派任務，資源分工設定修改邊界，協商則修訂約定。[工作區隔離與整合](workspace-isolation-and-integration.md)為獨立編輯提供了互補的機制。兩者都不能取代對承諾是否履行的檢查；請見[多代理人協調失敗](multi-agent-coordination-failures.md)。

## 檢查你的理解

對話紀錄說某項任務原本由 A 負責，但目前的帳本把它指派給 B。分派工作時應該依據哪份紀錄？把 B 的任務標為完成之前，還需要什麼證據？
