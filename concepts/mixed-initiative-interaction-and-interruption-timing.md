# 混合主導互動與打斷時機

**課程來源：** [第 19 講：混合主導系統](../lectures/19-proactive-agents.md#when-is-the-evidence-strong-enough-to-help) | [PDF 第 12–13 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=12)與[第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=27)

## 核心問題

代理人什麼時候應該保持安靜、提出問題、主動提供協助，或直接行動？

## 權衡幫助的好處與弄錯的代價

在**混合主導（mixed-initiative）** 系統中，使用者或系統都可以發起互動。Horvitz 的例子比較了，隨著系統越來越確信使用者有某個目標，行動與等待各自的期望值。GUMBO 把類似的概念用在建議上：先估計建議有多大機會帶來幫助，再權衡有用協助的好處、不受歡迎的打斷所造成的代價，以及錯過協助機會的代價。[Horvitz 的論文](https://www.microsoft.com/en-us/research/publication/principles-mixed-initiative-user-interfaces/) · [第 19 講：GUMBO 的決策規則](../lectures/19-proactive-agents.md#gumbo-decides-whether-a-suggestion-is-worth-an-interruption)

信心程度相同，也可能支持不同的選擇。會議開始前幾分鐘的提醒，可能值得立即顯示；沒有期限又不確定的提醒，或許更適合等使用者有空再說。對使用者目標的信心、建議在當下的價值，以及執行動作的權限，是三種分開的判斷。

## 實務延伸

行事曆助理看到時間衝突。如果衝突可能自行解決，它可以保持安靜；也可以詢問哪場會議優先，或主動提議草擬改期訊息。送出訊息則需要另外檢查授權。[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md) · [評估主動協助](evaluating-proactive-assistance.md)

## 檢查你的理解

如果兩場會議都在五分鐘後開始，你的決定會如何改變？送出訊息之前，你還會檢查什麼？
