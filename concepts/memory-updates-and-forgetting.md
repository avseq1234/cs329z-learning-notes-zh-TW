# 記憶更新與遺忘

**課程來源：** [第 7 講：記憶維護](../lectures/07-agent-memory-architectures.md#pattern-4-memory-maintenance-pdf-pages-57-66)與[保留的挑戰](../lectures/07-agent-memory-architectures.md#choosing-what-to-remember-and-what-to-forget) | [PDF 第 57-66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=57)、[第 97 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=97)

## 核心問題

新資訊何時該加入記憶、修訂記憶、移除記憶，或讓記憶維持不變？又該留下哪些歷史？

## 維護不只是附加

課堂的 Mem0 例子，把「萃取候選記憶」與「決定它們如何影響既有記憶」分開（[PDF 第 63-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=63)）：

| 操作 | 效果 |
| --- | --- |
| **ADD** | 儲存新內容 |
| **UPDATE** | 修訂既有記憶 |
| **DELETE** | 移除受管理的記憶 |
| **NOOP** | 讓儲存區維持不變 |

A-Mem 增加了另一個面向：新筆記可以建立連結，並促使相關筆記修訂，從而改變先前資訊的組織方式（[PDF 第 61-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=61)）。維護不只會影響事實文字，也可能影響關係與檢索表示。

更新一項現況事實，與保留它的歷史，是不同的操作。MemGPT 把可編輯的工作上下文，與佇列管理器寫入的回溯儲存分開（[PDF 第 43-46 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=43)）。現況事實改變時，這個架構並不要求改寫先前的對話。

<a id="retention-is-a-tradeoff"></a>

## 保留是一種取捨

建立記憶時，並不知道它未來是否相關。全部保留會增加檢索、上下文與維護成本；遺忘則可能移除證據或未完成的承諾（[PDF 第 97 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=97)）。儲存區較小不會自動比較好，保留更多文字也不保證能[有用地回憶](retrieval-evaluation-and-grounding.md#memory-adds-retention-and-downstream-action)。

**實務延伸：** 如果使用者明確把偏好從靠窗改為走道座位，應更新目前的個人檔案，而不是保留兩項地位相同、彼此衝突的事實。如果檔案已經寫著走道，NOOP 可以避免重複。帶有日期的對話可以保留先前說過的話。新的陳述不一定是全面取代：「過夜航班要走道座位」可能是為較廣的偏好加上條件，而不是抹去它。

刪除個人檔案中的項目，不代表已從日誌或備份中刪除。保留政策需要指明涵蓋哪些儲存區。這些是實作上的考量，不是操作名稱所提供的保證。為什麼保留與允許揭露是不同的決策，請見[個人記憶的適當使用](appropriate-use-of-personal-memory.md)。

## 與實務的連結

[個人代理人作業系統的實務筆記](../field-notes/personal-agent-os-memory.md)採用 ADD、UPDATE、DELETE 與 NOOP 的方式，是要求一次模型呼叫在嚴格的行數上限下改寫整個記憶檔。它在重複項目上正確地做出 NOOP，但它的遺忘依據是數量，而不是相關性，也沒有逐項歷史。這是一位貢獻者的實作，不是課堂的模式。

[從觀察到規則的實務筆記](../field-notes/observation-to-rule-promotion.md)為每個目的地使用不同的操作，沒有行數上限，也從未淘汰過任何規則：它會計算哪些規則沒有被讀取，卻沒有依據該計數採取行動的步驟。這同樣是貢獻者使用某一個系統的經驗。

在[較近儲存區的實務筆記](../field-notes/nearer-store-wins.md#lessons-and-trade-offs)中，某項事實的舊版本留在一則記憶筆記與較早的 wiki 頁面裡，旁邊則是較新、經過查證的 wiki 頁面，沒有任何標記指出哪個較新；許多次執行讀了舊版本，卻沒有讀到最新的。作者把這個案例與「在同一個儲存區內偵測衝突並更新」的 Mem0 對照：這裡的衝突橫跨兩個儲存區，以及同一儲存區內的兩個頁面。作者表示，自己的工具兩種情況都處理不了。這同樣是一位貢獻者針對一個問題所做的實驗。

[推論歸屬的實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#case-and-context)描述了一批由代理人提出、作者先核准、後來又部分推翻的更正：其中一項更正改變了會議中的「我們」指的是哪個組織，但作者知道講者指的是聯合團隊。作者的結論是，紀錄必須區分授權修訂的人與查證內容的人，因為「我允許套用這批更正，並沒有為那句話提供任何額外證據」。這同樣是貢獻者使用某一個系統的經驗。

## 檢查你的理解

一項新陳述似乎與已儲存的偏好衝突。在取代它之前，你會檢查什麼？要證明刪除請求已經完成，你會檢視哪些紀錄？
