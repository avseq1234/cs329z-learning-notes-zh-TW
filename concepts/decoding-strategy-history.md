# 解碼策略史：從束搜尋到核取樣

**課程來源：** [第 2 講：解碼是一項設計選擇](../lectures/02-llms-for-builders.md#decoding-is-a-design-choice)

貪婪解碼和束搜尋（beam search）比神經語言模型早得多，但以下要談的問題，也就是束搜尋會產生重複、籠統的文字，直到 **2016** 年才開始受到持續的研究關注，當時開放式生成（寫故事、對話）已成為常見應用。對於翻譯這類有明確方向的生成任務，輸出受到輸入嚴格限制，這個問題就沒那麼明顯；這可能就是它這麼久才浮現的原因。以下內容大多來自外部研究，不是課程教材；全文都附有引用。

## 2016：Vijayakumar et al., *Diverse Beam Search* [1]
1. **先前做法：** 束搜尋，貪婪地保留機率最高的前 B 個候選序列。
2. **問題：** 保留下來的候選幾乎彼此相同，既浪費計算，也無法呈現任務固有的多樣性。
3. **提出的解法：** 在目標函數中加入促進多樣性的項，迫使候選彼此不同。
4. **為什麼有效：** 明確獎勵與其他候選的差異，迫使搜尋探索不同的可能，而不是聚集在一個局部最佳解附近。
5. **仍有的限制：** 仍是束搜尋框架內的修補，並不是不同的 token 選擇邏輯。

## 2017：Shao et al., *Generating High-Quality and Informative Conversation Responses with Sequence-to-Sequence Models* [2]
1. **先前做法：** 採用 MAP 解碼的束搜尋。
2. **問題：** 用在對話生成時，會產生簡短、籠統的回應：語意不通（「太陽在太陽的中心」）、重複（「我喜歡蛋糕和蛋糕」），或自相矛盾（「我沒有槍，但我確實有一把槍」）；即使使用很多束，束搜尋產生的各束仍缺乏多樣性。
3. **提出的解法：** (1) 逐段重新排序，更早引入多樣性；(2) 以**取樣**取代確定性的 MAP 解碼。
4. **為什麼有效：** 如果模型真的學到了回應的分布，那麼取樣會比永遠選擇機率最高的單一選項，產生更多樣的回應。
5. **仍有的限制：** 取樣方案仍搭配複雜的逐段重新排序流程，不是簡單的規則。

## 2018：Fan, Lewis & Dauphin, *Hierarchical Neural Story Generation*（top-k）[3]
1. **先前做法：** 束搜尋（即使加上多樣性懲罰，仍是「保留最佳候選」的邏輯）。
2. **問題：** 容易產生常見片語，以及訓練集中的重複文字。
3. **提出的解法：** **top-k 取樣**，只從機率最高的 k 個候選中隨機取樣。
4. **為什麼有效：** 取樣引入隨機性，打破永遠選擇「最安全」選項所造成的重複循環。
5. **仍有的限制：** k 是固定的，不會隨機率分布的形狀調整。

## 2019：Holtzman et al., *The Curious Case of Neural Text Degeneration*（top-p）[4]
1. **先前做法：** top-k 取樣，永遠從固定大小的候選集合中抽取。
2. **問題：** 分布平坦時，較小的 k 會捨棄合理的選項；分布集中時，較大的 k 又會納入不合理的選項。
3. **提出的解法：** **核取樣（nucleus sampling，top-p）**，用累積機率門檻 p 動態決定候選集合的大小。
4. **為什麼有效：** 候選集合的大小會自動隨分布形狀調整。
5. **仍有的限制：** 這純粹是推論時的修正，沒有處理模型一開始為什麼偏向重複文字；作者指出，未來的研究應結合訓練時與推論時的解法，並以 Welleck et al. (2020) 作為早期例子。

## 尚未涵蓋（已知存在，但未在本頁查證）

- Welleck et al. 2020：訓練時的修正（unlikelihood loss），由 Holtzman et al. 2019 直接點名
- 對比搜尋（contrastive search，約 2022 年）、典型取樣（typical sampling，約 2022 年）
- 正式環境常用的實務技巧（重複／頻率懲罰、較新的 min-p 取樣等）

## 檢查你的理解

一個代理人產生簡短的事實答案，另一種情況則是產生開放式故事。你認為 top-p 取樣對兩者同樣重要嗎？為什麼？

## 參考資料

1. Vijayakumar, A. K., et al. (2016). Diverse Beam Search: Decoding Diverse Solutions from Neural Sequence Models. arXiv:1610.02424.
2. Shao, L., et al. (2017). Generating High-Quality and Informative Conversation Responses with Sequence-to-Sequence Models. EMNLP 2017. arXiv:1701.03185.
3. Fan, A., Lewis, M., & Dauphin, Y. (2018). Hierarchical Neural Story Generation. arXiv:1805.04833.
4. Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). The Curious Case of Neural Text Degeneration. ICLR 2020. arXiv:1904.09751.
