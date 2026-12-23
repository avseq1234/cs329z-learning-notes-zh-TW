# 個人記憶的適當使用

**課程來源：** [第 7 講：挑戰與未解問題](../lectures/07-agent-memory-architectures.md#part-5-challenges-and-open-problems-pdf-pages-95-100) | [PDF 第 98-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=98)

## 核心問題

記住的事實或程序，什麼時候才值得信任、與請求相關，而且適合使用或揭露？

## 準確只是其中一項要求

本講指出，記憶可能以三種不同方式導致不適當的回應：

| 風險 | 可能出什麼錯？ | 課程例子 |
| --- | --- | --- |
| **下毒（Poisoning）** | 儲存的惡意示範影響後續動作 | 遭下毒的程序性記憶（[PDF 第 98 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=98)） |
| **隱私外洩（Privacy leakage）** | 準確的個人資訊到了不適當的接收者手上 | 工作進度報告中出現私下求職的細節（[PDF 第 99 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=99)） |
| **過度個人化（Over-personalization）** | 不必要的個人細節扭曲答案，或使答案失焦 | 關於年輕選民的回應中，帶入了無關的記憶（[PDF 第 100 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=100)） |

**記憶下毒**（memory poisoning）關乎儲存內容是否可信，以及它的影響。隱私關乎揭露的接收者和用途。相關性則關乎記憶對這個請求是否有幫助。一項事實可能是真的，卻仍無法通過後兩項檢查。

本講建議同時改善檢索，以及模型忽略無關上下文的能力，也指出這些仍是未解問題。使用者想要多少個人化，也因人而異。

第 7 講的隱私外洩例子（[PDF 第 99 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=99)）出自 PrivacyLens 論文：代理人要寄每週報告給使用者的主管，並透過工具從使用者的行事曆讀到求職細節，而不是從記憶儲存區讀到。投影片把這個例子連結到記憶：「使用記憶這麼做，可能暴露個人細節。」第 1 講也展示了同一個例子（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=67)）。[第 1 講延伸閱讀：PrivacyLens](../lectures/01e-privacylens.md#how-the-paper-describes-should-this-be-shared)說明了論文的觀點：同樣的資訊，換個情境分享可能就沒問題。如果資訊來自主管也在場的線上會議逐字稿，就可以接受；如果來自使用者的個人行事曆，沒有使用者的明確同意就不行。

## 實務延伸：把各項決定分開

如果助理要草擬給主管的每週進度報告，請問：

1. 記住的資訊是否有依據、是否為最新、來源是否值得信任？
2. 它對所要求的工作進度報告有幫助嗎？
3. 依使用者的指示和隱私期待，與這位接收者分享是否適當？

私下求職一事可能記得很準確，卻不適合寫進這封電子郵件。檢索到的程序可能描述了可行的動作，卻沒有授權執行它。把儲存的文字當成待評估的資料，而不是推翻使用者請求的許可，就能維持[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)中的區分。

這些是設計問題，不是防範下毒或隱私失敗的完整防禦。讓使用者檢視、更正，以及審查揭露內容都可能有幫助，但效果需要評估。[觀察與推論出的記憶](observations-and-inferred-memories.md)處理的是另一個信任問題：區分使用者確認過的事實與模型推導的詮釋。

## 持續觀察與旁人資料

第 19 講把情境完整性（contextual integrity）延伸到擷取資料的當下。使用者工作時，常駐助理可能看到同事的私人訊息。它能否保留該訊息、從中推論，或把它納入共享摘要，取決於用途、受眾和相關人員的期待。本機處理可以減少原始觀察的暴露。觀察者的交接，以及之後的任何揭露，仍需要各自的檢查。[第 19 講：隱私與未解問題](../lectures/19-proactive-agents.md#part-6-privacy-and-open-questions-pdf-pages-52-58) · [PDF 第 52–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=52)

本講討論了只收集必要的最少資料、遮蔽第三方資料、敏感主題須主動同意，以及確認將分享什麼、與誰分享。在私人訊息的例子中，觀察者可以不把無關內容放進交接，執行代理人則可以在分享之前檢查接收者和內容。[持續在線的代理人架構](always-on-agent-architecture.md)

## 與實務的連結

在[失效關閉的記憶批評者實務筆記](../field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)中，代理人只有在批評者核准之後，才把結果寫入長期記憶。如果把失敗的批評者呼叫當成通過，就像作者的專案那樣，「基礎設施錯誤就會變成核准，而存下來的記憶，看起來與批評者真正核准的沒有兩樣」。寫入的錯誤答案「會留下來，並可能被檢索到之後的上下文中」，作者把這解讀為「下毒風險的一種非惡意形式」。這是貢獻者的系統，不是課程例子。

## 檢查你的理解

助理檢索到一項真實且最新的事實：使用者正在找工作。為什麼把它寫進電子郵件仍可能是錯的？如果檢索到的 skill 要它傳送私人紀錄，又會出現什麼不同的問題？
