# 下一步動作預測

**課程來源：** [第 19 講：預測下一步動作](../lectures/19-proactive-agents.md#part-4-predict---the-next-action-pdf-pages-31-38) | [PDF 第 31–38 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=31)

## 核心問題

代理人如何利用近期和過去的互動，預測使用者接下來會做什麼？

## 把預測看成一連串使用者事件

模型接收一個視窗的近期事件，並預測一個視窗的未來事件。一個事件可以由動作標籤搭配螢幕截圖組成。按了三次鬧鐘貪睡之後，一種可能的預測是再按一次貪睡，接著關掉鬧鐘，再打開手機。視窗大小決定模型能看到多少近期上下文，以及要預測多少個事件。[第 19 講：NAP 記法](../lectures/19-proactive-agents.md#what-is-the-model-trying-to-predict)

**NAPsack** 負責提供範例：它收集螢幕截圖和輸入事件、加以壓縮，再用視覺語言模型標注動作。好幾次點擊和滑鼠移動，可以變成一個標注為拖曳的動作。**LongNAP** 則加入檢索。它先解讀近期事件，檢索相關的過去觀察和推理，再利用兩者預測接下來的步驟。[LongNAP 論文](https://arxiv.org/html/2603.05923)

## 對照預測目標來解讀分數

LongNAP 評估預測的方式，是把它與使用者後來實際做的事相比較，並用 LLM 評審（LLM-as-a-judge）為語意相似度評分。動作標籤和評審都會影響分數的意義。即使預測準確，仍不知道使用者是否想要協助、哪種幫助有用，以及代理人是否可以執行該動作。[第 19 講：預測結果](../lectures/19-proactive-agents.md#read-the-result-as-a-prediction-score) · [混合主導互動與打斷時機](mixed-initiative-interaction-and-interruption-timing.md)

## 檢查你的理解

助理預期使用者打開審查之後，會傳訊息給協作者。哪些過去的行為可以支持這項預測？還需要什麼證據，才有理由主動提議草擬訊息？
