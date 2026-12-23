# 持續在線的代理人架構

**課程來源：** [第 19 講：感知，持續在線的迴圈](../lectures/19-proactive-agents.md#part-2-perceive---the-always-on-loop-pdf-pages-15-20) | [PDF 第 15–20 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=15)與[第 46–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=46)

## 核心問題

代理人如何在兩次互動之間保持可用，又只在短暫的執行中使用模型？

## 把事件、執行與工作階段分開

事件接收器與排程器可以在模型呼叫之間保持可用。收到的事件或到期的計時器會**觸發**一次執行。**觀察**則為執行中的決策提供證據。同一個行事曆事件可以兩者兼具，而在執行中查詢行事曆，則是隨需提供證據。一個**工作階段**（session）可以橫跨多次執行。執行可以先儲存進度並結束，同時等待新資訊或核准。回覆抵達時，可以在同一個工作階段中觸發另一次執行。[第 19 講：持續循環中的一次短暫執行](../lectures/19-proactive-agents.md#one-brief-run-in-an-ongoing-cycle)

OpenClaw 的例子把接收訊息的閘道，與隨需執行的模型分開。Coco 則把持續運作的**觀察者**與**執行代理人**分開：前者判斷要不要提供協助，後者在工作交接時收到相關的上下文。可用性、觀察與執行，可以在這些不同的地方分開。[第 19 講：OpenClaw](../lectures/19-proactive-agents.md#openclaw-separates-the-gateway-from-model-execution) · [第 19 講：Coco](../lectures/19-proactive-agents.md#coco-separates-observation-from-execution)

## 實務延伸

以排程的行事曆檢查為例，請記錄哪個事件啟動了這次執行、哪些進度必須在執行結束後保留下來，以及在繼續執行之前，回覆必須指明對應的是什麼。重試的執行應該檢查提議的變更是否已經套用。限制觀察者擷取的範圍，以及它傳給執行代理人的內容。[持久化執行與重試](durable-execution-and-retries.md) · [個人記憶的適當使用](appropriate-use-of-personal-memory.md)

## 檢查你的理解

計時器喚醒了代理人，一小時後使用者核准它提議的變更。每次執行各由哪個事件啟動？代理人在行動之前必須找回什麼？
