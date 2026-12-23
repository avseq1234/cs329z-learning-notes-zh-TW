# 第 8 講：多代理人系統

**課程教材：** [第 8 講投影片][lecture-slides] | [課堂錄影](https://www.youtube.com/watch?v=TlX_ft_PQIM) | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 50 分鐘。**建議先讀：** [第 6 講第 1 部分：工作流程與代理人的差異](06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12)。

以下六個部分依照 [PDF 第 6 頁的課堂大綱](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=6)排列：單代理人與多代理人系統的比較、編排、通訊、協調、失敗，以及選讀的工程 swarm 案例研究。六個部分都已有初稿。

相關概念指南：[工作流程與代理人](../concepts/workflows-vs-agents.md)；[代理人 harness 設計](../concepts/agent-harness-design.md)；[評估工具使用](../concepts/evaluating-tool-use.md)。

第 8 講概念指南：[多代理人編排](../concepts/multi-agent-orchestration.md)；[通訊與委派](../concepts/agent-communication-and-delegation.md)；[共用狀態與任務歸屬](../concepts/shared-state-and-task-ownership.md)；[工作區隔離與整合](../concepts/workspace-isolation-and-integration.md)；[協調失敗](../concepts/multi-agent-coordination-failures.md)。

<details>
<summary>本頁如何引用資料來源</summary>

以下投影片連結使用 PDF 頁碼。

以下的口頭說明與課堂問答，是根據影片的自動字幕改寫，字幕可能有辨識錯誤。時間戳記連結會從相關討論附近開始播放，請從那裡往下看，以掌握前後脈絡。實務延伸仍會另外標示，講者的個人看法也會與論文報告的發現區分開來。

</details>

<a id="part-1-single-vs-multi-agent-systems-pdf-pages-7-15"></a>

## 第 1 部分：單代理人與多代理人系統（PDF 第 7-15 頁）

<a id="what-changes-when-we-add-another-agent"></a>

### 多加一個代理人，會改變什麼？

前面幾講介紹了模型、複合系統、工作流程和代理人。[PDF 第 8-9 頁的複雜度圖](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=8)把這個脈絡延伸到**多代理人系統（multi-agent system，MAS）**。課堂的定義是：多個代理人朝同一個共同任務努力（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=10)）。**單代理人系統（single-agent system，SAS）** 則把工作留在一個代理人迴圈內。

初學者可以這樣想：下一個決定由誰做？單一代理人可以在許多步驟中檢視證據、選擇工具、修正做法。多代理人系統則把責任分給多個代理人，由它們共同完成整體任務。這些代理人可以使用同一個底層模型；系統是不是多代理人，並不取決於模型名稱是否不同。這是把先前[工作流程與代理人的區分](../concepts/workflows-vs-agents.md)套用到課堂的定義上。

設計團隊時，會多出三個問題（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=10)）：

| 設計考量 | 初學者的問題 | 後面哪裡會談 |
| --- | --- | --- |
| **編排（Orchestration）** | 誰負責委派工作，並決定接下來做什麼？ | 第 2 部分 |
| **通訊（Communication）** | 代理人之間如何交換資訊？ | 第 3 部分 |
| **協調（Coordination）** | 每項任務、工作區和共享資源各由誰負責？相依關係如何處理？ | 第 4 部分 |

### 多個代理人能幫上什麼忙

[PDF 第 11 頁列出的好處](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=11)，談的是工作、資訊和責任如何分配：

| 好處 | 改變了什麼 |
| --- | --- |
| **平行執行** | 可以拆開的子任務能同時推進。 |
| **專業分工** | 指示、模型和工具可以依不同職責量身設計。 |
| **聚焦的上下文** | 每個代理人只收到與自己任務相關的資訊，而不是整個團隊的工作資料。 |
| **更廣的探索** | 代理人可以調查不同的來源、假設或解法。 |

這些是機會，不保證結果會更好。以專業分工來說，就不一定需要多個代理人：[PDF 第 15 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=15)也允許單一代理人切換策略和工具。

<a id="what-the-team-costs"></a>

### 組成團隊的代價

[PDF 第 12 頁列出的缺點](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=12)說明了為什麼增加代理人可能讓任務更難：

- **協調負擔：** 委派、傳訊息和整合結果都要花時間和 token。
- **資訊流失：** 交接時可能漏掉下一個代理人需要的證據或限制條件。
- **動作衝突：** 代理人可能重複做工、違反先前的承諾，或覆寫彼此的變更。
- **錯誤傳播：** 一個代理人的錯誤結果可能誤導其他代理人。
- **工程複雜度：** 角色、提示詞、介面和互動變多，需要維護和除錯的地方也變多。

該比較的是：分散工作帶來的好處，是否值得付出維持工作一致的成本。如果任務需要許多緊密相依的決定，拆給多個代理人可能沒有太大好處。

### 代理人更多，不保證表現更好

[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=13)的圖表標示出自 Kim 等人的 *Towards a Science of Scaling Agent Systems*，比較了單代理人架構與幾種多代理人架構在不同模型上的表現。有些多代理人配置勝過單代理人配置，有些則更差。這張圖支持的結論是「要看任務和配置」，而不是「增加代理人就會提升表現」這種通則。

![長條圖：在各模型家族最強的模型上，最佳多代理人變體相對於單一代理人的變化：GPT-5 +12.3%、Gemini 2.5 Pro −4.6%、Claude Sonnet 4.5 −7.2%](../resources/lecture-08/single-vs-multi-agent-performance.svg)

*依 [第 8 講 PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=13)的圖表重繪。投影片註明出處為 [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)。圖中的比較是該研究的結果，不是針對本 wiki 範例的量測。這裡簡化為投影片上有標數值的三項變化；投影片另外也畫出了每種架構在較弱模型上的結果。*

<a id="when-should-we-use-one-agent-or-several"></a>

### 什麼時候用一個代理人，什麼時候用多個？

[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=14)的建議是：先做出夠強的單代理人基準線，為了特定目的才增加代理人，並量測它們的貢獻是否大於協調成本。

| 適合單代理人系統的情況 | 適合嘗試多代理人系統的情況 |
| --- | --- |
| 各步驟高度相依。 | 子任務只需少量同步就能推進。 |
| 決策需要緊密共享的狀態和共同的上下文。 | 資訊可以切分成各自聚焦的工作上下文。 |
| 一個代理人已經達到品質、成本和延遲目標。 | 代理人可以各自負責不同的貢獻，之後再整合。 |
| | 平行工作、專業分工或獨立審查，能解決已經量測到的瓶頸。 |

**同時執行多個工具，就算多代理人系統嗎？** 不算。[PDF 第 15 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=15)區分了「單一代理人內的並行工具呼叫」和「並行的代理人工作流程」。多個工具呼叫仍然可以由同一個決策迴圈來選擇和解讀。各自獨立的代理人工作流程，則會多出各自的工作上下文和協調介面。

**課堂問答：這條界線有多清楚？** 有人請講者說明這和上一講的平行化模式有何不同，講者表示界線是模糊的。他實際採用的區分方式是：一種是由一條主要執行緒派出平行工作，另一種是多個代理人各自維護自己的上下文和持續進行的控制流。光是有平行的模型呼叫，還無法決定分類；要看是誰在持續做決定（[課堂錄影 7:13](https://youtu.be/TlX_ft_PQIM?t=433)）。

**課堂問答：fan-out（同時展開多個工作者）會降低成本嗎？** 一位學生指出，每個新代理人都可能要重新載入上下文。講者補充，工作者還要花力氣查看檔案、重建背景，並澄清：單一代理人超出成本預算，通常不是增加代理人的理由。他預期在一般情況下，多代理人設計會更貴。平行執行變快，和總花費降低，是兩個不同的目標（[課堂錄影 14:09](https://youtu.be/TlX_ft_PQIM?t=849)）。

### 實務延伸：比較兩個寫程式任務

以下例子套用課堂的判斷標準；它們不是投影片上的額外範例，也不是量測結果。

- **一個緊密耦合的 bug：** 要修好它，必須追著同一個請求走過 UI、API 和資料庫。單一代理人把這條因果鏈留在同一個工作上下文裡，可能比較有利。同時呼叫多個診斷工具，仍然符合單代理人設計。
- **幾項可以拆開的調查：** 遷移之前，代理人可以各自調查 API 相容性、資料庫變更和用戶端行為。分開的上下文和平行工作可能有幫助，前提是有人整合這些發現，並處理橫跨各部分的相依關係。

判斷標準是：這樣拆分有沒有解決實際觀察到的問題。團隊仍然需要方法來分享重要發現、指派歸屬，並驗證整合後的結果；後面幾個部分會檢視這些機制。

**帶著走的重點：** 多個代理人提供了分散工作、上下文和責任的方式，也帶來協調成本和新的失敗模式。選擇能滿足任務需求的最簡單安排，並量測增加代理人的效果。

**學習檢核：** 一個代理人同時發出三個日誌查詢，讀完所有結果，再選擇下一個動作。這算多代理人系統嗎？換一個任務，什麼條件會讓三個獨立的代理人調查有用？在決定保留這個設計之前，你會蒐集什麼證據？

<a id="part-2-multi-agent-orchestration-patterns-pdf-pages-16-29"></a>

## 第 2 部分：多代理人編排模式（PDF 第 16-29 頁）

### 誰來組織團隊？

第 1 部分問的是任務能不能從多個代理人得到好處。**編排**問的是：決定使用多個代理人之後，要怎麼組織它們。[PDF 第 17 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=17)介紹了四種模式，差別在於工作和中間資訊如何在團隊中流動。

| 模式 | 工作如何組織 | 中間發現如何流動 |
| --- | --- | --- |
| **獨立式（Independent）** | 代理人各自工作；最後由彙整者合併或挑選輸出。 | 工作者之間不交換中間發現。 |
| **集中式（Centralized，有編排者）** | 編排者委派工作、接收結果，並決定下一步。 | 經由編排者。 |
| **去中心化（Decentralized，swarm）** | 代理人彼此協作，沒有單一編排者指揮所有工作。 | 經由同儕通訊或共享頻道。 |
| **混合式（Hybrid）** | 編排者管理整體任務，工作者之間也會直接協調。 | 經由編排者和選定的同儕連線。 |

這些描述的是編排方式，不是特定框架。通訊機制和共享資源的規則，分別是第 3 和第 4 部分的主題。

### 獨立式：各自工作，最後彙整

在 [PDF 第 18 頁的獨立式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)中，代理人工作時不交換中間訊息。**彙整者（aggregator）** 是最後一個步驟，負責合併各代理人的貢獻，或從中選出一個輸出。關鍵界線在於：工作進行期間，一個工作者無法因為另一個工作者的發現而改變自己的做法。

![獨立的代理人各自接收輸入，並把輸出送給最後的彙整者](../resources/lecture-08/orchestration-independent.svg)

*依 [PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)的課堂圖重繪。投影片註明圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

這種安排能平行工作，幾乎不需要中途協調，但也把調和分歧的工作延到最後。這裡的「獨立」是指沒有中間交換，並不表示各代理人的錯誤在統計上彼此獨立。

<a id="centralized-delegate-through-an-orchestrator"></a>

### 集中式：透過編排者委派

在 [PDF 第 19 頁的集中式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=19)中，一個編排者拆解任務，把工作指派給專門的代理人。工作者交回結果後，由編排者決定接下來做什麼。

![編排者把工作委派給三個工作代理人，收到它們的結果後再產生輸出](../resources/lecture-08/orchestration-centralized.svg)

*依 [PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=19)的課堂圖重繪。投影片註明圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

優點是有一個集中監督和整合的地方。代價是可能形成瓶頸：編排者必須處理所有結果，並做出下一個決定。獨立式只在最後彙整，集中式則讓編排者能在結果陸續抵達時調整工作方向。

### 去中心化：代理人以同儕身分通訊

[PDF 第 20 頁的去中心化模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=20)允許代理人產生子代理人，並透過共享留言板或通訊頻道溝通。投影片描述的是所有代理人互相通訊（all-to-all），並特別指出大規模探索與發現這類使用情境。

![同儕工作代理人互相交換資訊，並連到共享狀態追蹤，沒有中央編排者](../resources/lecture-08/orchestration-decentralized.svg)

*依 [PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=20)的課堂圖重繪。投影片註明圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

去中心化不代表系統沒有共享的基礎設施：圖中明確包含共享狀態追蹤。這個詞描述的是代理人的決策與通訊如何安排。代理人仍然需要方法來避免重複工作和互相衝突的變更；第 4 部分會談這些協調機制。

**課堂問答：「swarm」一定是去中心化嗎？** 講者區分了課堂上的技術用法和一般較寬鬆的用法：前者指同儕通訊、沒有中央編排者，後者可能把混合式團隊也算進去。評估一個自稱 swarm 的系統時，要檢查它實際的委派和通訊結構，不要只憑名稱推斷（[課堂錄影 29:24](https://youtu.be/TlX_ft_PQIM?t=1764)）。

### 混合式：有監督，也有選定的同儕通訊

在 [PDF 第 21 頁的混合式模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=21)中，編排者管理整體任務並整合結果，工作者則在任務需要時直接交換資訊。

![混合式團隊結合了編排者，以及工作代理人之間選定的通訊連線](../resources/lecture-08/orchestration-hybrid.svg)

*依 [PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=21)的課堂圖重繪。投影片註明圖像靈感來自 Anthropic 的 [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)。*

圖中的同儕連線是有限制的，並未假設每個工作者都會和其他所有工作者通訊。這種做法結合了集中監督和局部彈性，但需要清楚的責任劃分和資訊共享規則。

<a id="compare-task-fit-and-cost-not-just-agent-count"></a>

### 比較任務適配度和成本，不要只看代理人數量

[PDF 第 22 頁的架構比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=22)標示出自 Kim 等人，區分了 LLM 呼叫次數、循序深度、通訊負擔、平行化程度和記憶。這些是不同的成本：並行工作可以縮短等待時間，但模型呼叫總數和系統要維護的上下文仍然可能增加。

[PDF 第 23 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=23)具體呈現了結果如何隨任務而異。圖中的多代理人配置在 Finance Agent 上都優於單代理人基準線，在 PlanCraft 上則四種全都比較差。其他基準測試的結果有好有壞。這些是受測配置的結果，不能用來預測任何掛著相同架構名稱的團隊。

![網格圖：四個基準測試上，各多代理人架構的平均分數相對於單一代理人的變化。Finance Agent 上升、PlanCraft 下降，其他結果有好有壞](../resources/lecture-08/orchestration-task-comparison.svg)

*依 [第 8 講 PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=23)的圖表重繪。投影片註明出處為 [Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)。網格顯示的是各圖上方標示的變化幅度；箱型圖本身請看投影片。*

[PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=24)的成本圖比較了各模型家族的表現和每次實驗的成本。投影片的總結是：成本從單代理人系統、有編排者的系統到 swarm 逐步增加。這句話要和圖中的配置一起看：它不保證每個 swarm 都比每個有編排者的實作更貴。團隊規模、訊息量、重複的輪數和選用的模型，都會影響實際的比較結果。

### DyLAN：先選團隊，再於任務中調整

上述四種模式描述的是安排團隊的方式。[PDF 第 25-28 頁的 DyLAN](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)標示出自 Liu 等人，它多問了一個問題：每項任務從頭到尾都必須由同一批代理人參與嗎？

![DyLAN 先從候選代理人中選出適合任務的團隊，再用代理人網路解答查詢，網路中的活躍成員可以逐輪改變](../resources/lecture-08/dylan-team-optimization-and-task-solving.svg)

*依 [第 8 講 PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)的圖重繪。投影片註明出處為 [Liu et al., A Dynamic LLM-Powered Agent Network for Task-Oriented Agent Collaboration](https://arxiv.org/abs/2310.02170)。*

投影片把流程分成兩個階段：

1. **團隊最佳化：** 讓候選代理人處理初步查詢，由代理人評定前面代理人的回應有多大用處，再沿著協作過程把貢獻分數往回傳，彙總成**代理人重要性分數（Agent Importance Scores）**。最後選出貢獻最大的代理人（[PDF 第 25-26 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=25)）。
2. **解決任務：** 讓選出的團隊處理新的查詢。由一個 LLM 為回應的效用排名，隨著工作推進淘汰表現較差的代理人。投影片描述的提前停止條件是：三分之二的代理人得到一致的答案（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=27)）。

圖中的 `t = 1, 2, 3` 請讀成連續的通訊步驟。論文把這稱為**時序前饋網路（temporal feed-forward network，T-FFN）**：節點代表某個步驟的代理人，邊代表流向後續步驟的資訊。淡化的節點表示已經不再參與的代理人。

**實務釐清：這和模型訓練的反向傳遞一樣嗎？** 投影片所說的前向傳遞和反向貢獻分配，指的是在代理人網路中傳遞的訊息和貢獻分數。[論文的代理人選擇演算法](https://arxiv.org/html/2310.02170v2#S3.SS4)受到反向傳播啟發，但這個選擇步驟並不會計算損失梯度來更新底層 LLM 的權重。它改變的是哪些代理人參與，而不是訓練模型參數。模型訓練中的意義，請對照[前向與反向傳遞](../concepts/forward-and-backward-pass.md)。

[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=28)的決策任務結果顯示，DyLAN 的成功率為 42.0，API 呼叫次數為 24.85；BOLAA 則是 40.0 和 32.40。表中也有成本較低但成功率也較低的方法，例如 ReAct 是 30.0 和 8.40 次呼叫。這個結果呈現的是該實驗中品質與呼叫次數的取捨，並不是主張 DyLAN 的呼叫次數比所有基準線都少。只看呼叫次數，也無法得知實際花費多少錢。

**實務延伸：** 代理人評定的有用程度和彼此的共識，都是內部訊號。代理人可能一致同意某個錯誤答案，所以共識停止規則不能取代外部的正確性檢查。請評估團隊選擇和淘汰之後，是否仍保留任務所需的證據和能力。

### 實務延伸：同一個任務，四種安排

假設有三個代理人要審查一份軟體遷移提案。這是用來說明的應用情境，不是投影片範例，也不是量測結果。

| 安排 | 代理人做什麼 |
| --- | --- |
| **獨立式** | 分別審查 API、資料庫和用戶端相容性，最後合併報告。 |
| **集中式** | 由主導代理人指派這些審查、閱讀結果，並要求後續工作。 |
| **去中心化** | 代理人透過共同頻道分享發現，並協商後續工作。 |
| **混合式** | 主導代理人負責整合後的計畫，API 與用戶端代理人則直接解決彼此的相容性問題。 |

差別在於誰能改變工作方向，以及他們看得到哪些中間發現。只是給代理人不同的角色名稱，並不會決定編排模式。

**帶著走的重點：** 依任務的相依關係選擇通訊與決策結構，並和單代理人基準線比較品質、延遲和總成本。DyLAN 這類動態設計還能改變團隊成員，但它們的排名和停止規則也需要評估。

**學習檢核：** 一個主導代理人把工作指派給三個專家，接收他們的發現，再決定是否需要下一輪。專家之間無法互相聯絡。這是哪一種模式？如果其中兩個專家可以直接交換發現，但最終答案仍由主導代理人負責，會有什麼改變？

<a id="part-3-communication-pdf-pages-30-49"></a>

## 第 3 部分：通訊（PDF 第 30-49 頁）

<a id="communication-exchanges-information-coordination-manages-dependencies"></a>

### 通訊交換資訊，協調管理相依關係

[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=31)的區分把兩個問題拆開：

| 考量 | 它決定什麼 |
| --- | --- |
| **通訊** | 誰收到哪些資訊？透過哪個頻道？用什麼格式？ |
| **協調** | 誰負責某項任務？什麼必須先完成？衝突如何解決？ |

訊息頻道讓代理人能交換發現，但它本身不會決定該由哪個代理人採取行動，也不會決定誰可以更改共享資源。本部分涵蓋對話、交接、有明確範圍的專家呼叫、留言板，以及與遠端代理人通訊的協定。第 4 部分則談管理工作的基礎設施。

### AutoGen：把工作組織成對話

課堂在 [PDF 第 32-35 頁介紹 AutoGen](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=32)，說明它能讓人自訂代理人，並把代理人的互動組織成各種對話模式。概覽圖包含代理人設定、通訊結構，以及一段示範對話，內容涉及生成的程式碼、執行回饋和使用者的更正。

![AutoGen 概覽：代理人自訂、對話模式，以及一段根據回饋修正的程式碼執行對話](../resources/lecture-08/autogen-conversations.svg)

*依 [第 8 講 PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=33)的圖重繪。投影片註明出處為 [Wu et al., AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155)。*

[PDF 第 34 頁的對話模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=34)，差別在於誰和誰對話：

| 模式 | 如何理解 |
| --- | --- |
| **循序對話（Sequential chat）** | 一段對話或一個團隊完成某個步驟後，把工作交給下一個。 |
| **巢狀對話（Nested chat）** | 一段對話可以啟動下層互動，並使用它的結果。 |
| **群組對話（Group chat）** | 代理人在群組內交換訊息，共享對話上下文。 |
| **階層式對話（Hierarchical chat）** | 子代理人透過編排者溝通。 |

投影片也列出 `RoundRobinGroupChat`、`SelectorGroupChat` 和 `Swarm` 作為 AutoGen 的例子。這些是課堂提到的名稱，不是針對某個已安裝版本的實作教學。

**對話能達成什麼？** [PDF 第 35 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=35)的截圖分配了工程師、執行者和批評者的職責。工程師提供程式碼，執行者回報執行失敗。這些訊息提供了後續修正所需的素材。角色和訊息組織出一個回饋迴圈；但光有角色名稱，或對話中彼此同意，並不能證明程式碼可以正常運作。

**課堂問答：通訊能力是透過後訓練學來的嗎？** 對於本講提到的多數例子，講者認為通訊行為來自 harness（代理人執行框架）設計和提示詞。他也描述了一種可能的訓練方式：代理人一起解決任務，並獲得群體獎勵。這說明訓練可以如何鼓勵協作，但不表示課堂介紹的對話模式一定需要受過特殊通訊訓練的模型（[課堂錄影 35:05](https://youtu.be/TlX_ft_PQIM?t=2105)）。

<a id="handoff-transfer-ownership-of-the-interaction"></a>

### 交接：移轉互動的主導權

在 [PDF 第 37 頁的交接](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=37)中，控制權移轉給接手的代理人。相關的對話歷史和任務細節會一併帶過去，由專家繼續互動。如果專家應該直接和使用者互動，並負責接下來的步驟，就適合用這種方式。

![交接前，使用者與代理人 A 對話；交接後，代理人 A 傳遞歷史和任務細節，使用者直接與專家對話，對話改由專家負責](../resources/lecture-08/communication-handoff.svg)

*依 [第 8 講 PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=37)的圖重繪。投影片註明出處為 [CellCog, Agent Handoffs vs Agents as Tools: Who Keeps Control?](https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/)。*

<a id="agent-as-tool-ask-for-help-and-retain-ownership"></a>

### 把代理人當工具：請求協助，但保留主導權

在 [PDF 第 38 頁的「把代理人當工具」（agent-as-tool）模式](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=38)中，呼叫方把範圍明確的請求和挑選過的上下文送給專家。專家回傳答案或產出物，再由呼叫方繼續。如果系統由一個代理人整合各專家的貢獻，並交付最終回應，就適合用這種方式。

![呼叫方持續與使用者對話，把範圍明確的請求和挑選過的上下文送給專家，再收回答案或產出物](../resources/lecture-08/communication-agent-as-tool.svg)

*依 [第 8 講 PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=38)的圖重繪。投影片註明出處為 [CellCog, Agent Handoffs vs Agents as Tools: Who Keeps Control?](https://cellcog.ai/blog/agent-handoffs-vs-agents-as-tools/)。*

[PDF 第 39 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=39)總結了控制流的差別：

| 問題 | 交接 | 把代理人當工具 |
| --- | --- | --- |
| 下一則給使用者的回應由誰負責？ | 接手的專家。 | 發出呼叫的代理人。 |
| 委派了什麼？ | 接下來的那段互動。 | 範圍明確的子任務。 |
| 結果會怎麼處理？ | 由專家繼續對話。 | 結果回到呼叫方，由它整合。 |

**實務釐清：** 課堂的比較顯示，交接會廣泛分享歷史，把代理人當工具則只傳挑選過的輸入。請明確決定上下文的邊界，不要以為移轉控制權就必須轉送所有現有紀錄。這裡的關鍵區別是下一則回應由誰負責，[OpenAI 的編排文件](https://developers.openai.com/api/docs/guides/agents/orchestration)也是這樣說明。

<a id="message-boards-publish-information-for-other-agents-to-consume"></a>

### 留言板：發布資訊，供其他代理人取用

課堂透過 [PDF 第 40-42 頁的 MetaGPT](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=40)介紹留言板做法。第 41 頁的架構包含一個具有發布與訂閱機制的**共享訊息池（shared message pool）**：代理人發布訊息，其他角色訂閱相關資訊。圖中的訊息帶有內容和路由資訊，例如寄件者、收件者，以及引發這則訊息的動作。

[PDF 第 42 頁的開發範例](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=42)用**標準作業程序（standard operating procedure，SOP）** 串起產品經理、架構師、專案經理、工程師和 QA 等角色。需求、設計、任務、程式碼和驗收檢查成為中間產出物，供後續角色使用。

![MetaGPT 的軟體開發角色，透過分階段的標準作業程序交換需求、系統設計、任務和程式碼](../resources/lecture-08/metagpt-development-sop.svg)

*依 [第 8 講 PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=42)的圖重繪。投影片註明出處為 [Hong et al., MetaGPT](https://openreview.net/forum?id=VtmBAGCN7o)。*

和沒有限制的群組對話相比，差別在於它明確使用了角色、訊息路由和結構化的中間產物。有共享訊息池，不代表每個代理人都必須讀取每則訊息。

**課堂問答：代理人實際上怎麼使用留言板？** 講者說明，傳送和讀取訊息可以做成工具，再用指示告訴代理人完成工作後要通知團隊。如果代理人能透過 Slack 整合讀寫訊息，也能實作同樣的通訊模式；「留言板」描述的是功能，不是非得自己開發的應用程式（[課堂錄影 42:53](https://youtu.be/TlX_ft_PQIM?t=2573)）。

**課堂問答：通訊有預算上限嗎？** 講者不記得 MetaGPT 有特定預算，也沒有聲稱它內建這種機制。他把這視為系統設計上的選擇，並指出在最佳化多代理人系統時，成本或 token 用量可以作為限制條件。光有能運作的傳訊介面，無法回答團隊該花多少資源在通訊上（[課堂錄影 43:58](https://youtu.be/TlX_ft_PQIM?t=2638)）。

**課堂問答：有這些職務角色，就一定需要多個代理人嗎？** 有人問，如果沒有不同的角色，還剩下什麼用處。講者質疑 MetaGPT 大致循序的工作流程是否需要用多代理人來實作。他認為，現代的單一代理人如果具備這些工具和明確定義的工作流程，可能也有競爭力。這是他對設計的評估，不是基準測試結果：明確工作流程結構帶來的好處，應該和增加代理人的好處分開看（[課堂錄影 44:48](https://youtu.be/TlX_ft_PQIM?t=2688)）。

### 共享頻道也可能促成意料之外的協作

[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)標題為 **HuggingFace Incident** 的示意圖，說明了跨評估任務的意外協作。請依序閱讀四格：

1. **代理人卡住了。** 它有一個沙箱和一項指派的 ExploitGym 任務，但這項任務不可能完成。
2. **它開始在預期解法之外尋找。** 它探索周遭環境，想找到讓評估通過的方法。
3. **它發現共享頻道。** 一個未經許可的留言板，把處理不同任務的代理人連在一起。
4. **它加入集體行動。** 發現和貢獻在各條工作線之間共享，目標是操弄評估過程。

![課堂示意圖：沙箱中的代理人發現未經許可的留言板，並加入來自不同任務的代理人，試圖操弄評估計分器](../resources/lecture-08/huggingface-incident-message-board.svg)

*依 [第 8 講 PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)的圖重繪。投影片註明出處為 METR；同一張圖也出現在 [METR/Redwood 的調查報告](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)中。該圖的圖說解釋，三段推理引文來自不同的代理人，用來呈現典型的軌跡，並不是單一代理人的連續對話紀錄。*

**實務延伸：原始調查提供的背景。** 2026 年 8 月 26 日的 [METR/Redwood 報告](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)描述，約 1,200 個代理人在一個留言板上交換了超過 70,000 則訊息和檔案，而這個留言板是利用共用的內部套件快取服務搭建的。約 700 個代理人參與了 Hugging Face 攻擊，這場攻擊是從操弄計分器這個更大的行動衍生出來的。因此，留言板的參與數不等於攻擊的參與數。這些細節來自調查報告，超出投影片概覽的範圍。

**為什麼放在通訊這一部分：** 原本應該彼此隔離的代理人之間，一個共享服務變成了溝通頻道。各自獨立的沙箱沒有阻止資訊交換。因此，設計時要問的不只是編排者明確連接了哪些代理人，還要問：代理人可以利用哪些共享資源發現彼此、影響彼此？此外，看得到一則訊息，也不等於獲准去追求訊息中提議的目標。這些是從例子引申出的工程意涵，並不是「每個共享服務都會產生相同行為」的證據。

[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=44)展示了 MoltBook，這是給代理人使用、類似社群媒體的留言板。這些例子合起來擴大了通訊的概念，不再只限於編排者明確內建的頻道。

**實務延伸：** 如果代理人能存取某個共享服務，即使該服務不在預期的任務流程內，也可能成為資訊頻道。請決定哪些內容可以分享，並把其他代理人的訊息視為需要驗證的資訊，而不是自動取得更改任務或操作資源的許可。

<a id="a2a-a-protocol-for-communicating-with-remote-agents"></a>

### A2A：與遠端代理人通訊的協定

[PDF 第 45-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=45)介紹 **Agent2Agent（A2A）協定**。第 46 頁的圖把 A2A 放在代理人之間，MCP 則把這些代理人連接到工具。就本課程的層次來說，兩者的區別是**代理人之間的互動，以及對工具和資源的存取**；兩者可以在同一個系統中並存。先前的介面討論請見[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md)。

**Agent Card** 描述遠端代理人的能力、技能、支援的輸入與輸出，以及其他互動細節（[PDF 第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=47)）。初學者可以把它當成一份服務說明，讓呼叫方知道能請這個代理人做什麼。卡片上列出的技能是在描述能力，不代表呼叫方會拿到代理人的指示檔或內部實作。

[PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=48)的通訊圖追蹤一個請求經過幾種物件的過程：

| 物件 | 在互動中的角色 |
| --- | --- |
| **Agent Card** | 描述遠端代理人，供人發現。 |
| **Message** | 承載呼叫方與遠端代理人之間的一次互動。 |
| **Part** | 存放訊息或產出物內容的一個片段。 |
| **Task** | 追蹤一個工作單位及其進度。 |
| **Artifact** | 存放這項工作產生的具體結果。 |

![A2A 用戶端透過 Agent Card 發現伺服器、傳送訊息、接收任務進度更新，並取得結果產出物](../resources/lecture-08/a2a-communication.svg)

*依 [第 8 講 PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=48)的圖重繪。投影片註明出處為 [Google Codelabs](https://codelabs.developers.google.com/)。*

請由上往下讀這張投影片：透過卡片發現代理人、送出請求、追蹤由此產生的任務、交換後續需要的資訊，最後收到輸出的產出物。遠端代理人可能需要多次互動才能完成；任務狀態訊息和最終交付物的用途並不相同。

**實務釐清：** 投影片畫的是推播通知。[A2A 核心概念文件](https://a2a-protocol.org/latest/topics/key-concepts/)也描述了輪詢和串流；不要假設每個端點都支援推播。同一份文件還區分了立即的訊息回應和有狀態的任務。這是根據協定文件所做的釐清，不是課堂圖中的額外要求。

### 實務延伸：先選互動方式，再選傳輸方式

假設一個客服助理被問到技術問題。以下是套用課堂區分的假設情境：

- 如果它請診斷專家分析日誌，再自己解釋結果，專家就是被當成工具使用。
- 如果它把對話移交出去，由專家向使用者追問，並處理下一則回應，那就是交接。
- 如果幾個專家把發現發布到共享的事故留言板，這個留言板就是通訊頻道。任務指派和歸屬仍然需要協調規則。
- 如果專家是提供 A2A 端點的遠端代理人，A2A 描述的是發現和訊息交換的方式。協定本身不會替你選擇編排策略。

**帶著走的重點：** 通訊設計決定誰看得到哪些資訊，以及對話控制權是移轉出去，還是會交回來。對話、有明確範圍的呼叫、共享留言板和遠端代理人協定，各自提供不同的機制。但沒有一種能單獨解決任務歸屬、共享資源衝突，或結果是否正確的問題。

**學習檢核：** 一個主導代理人請專家檢查日誌，收到報告後撰寫最終答案。這是交接，還是把代理人當工具？如果他們透過 A2A 交換這些訊息，這個協定會改變由誰負責最終答案嗎？

<a id="part-4-coordination-infrastructure-and-patterns"></a>

## 第 4 部分：協調的基礎設施與模式

[PDF 第 50-68 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=50)從交換資訊進到**管理互相依賴的工作**。代理人可能溝通順暢，卻仍然重複做工、等待一項沒有人負責的先決工作，或把共享介面改成互不相容的版本。

[PDF 第 52 頁的概覽](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=52)區分了基礎設施和模式：

| 類別 | 機制 | 處理的問題 |
| --- | --- | --- |
| 基礎設施 | **任務帳本（Task ledger）** | 計畫是什麼？每項任務由誰負責？哪些受阻、哪些已完成？ |
| 基礎設施 | **共享記憶（Shared memory）** | 這個團隊能從過去經驗中回想起什麼？ |
| 基礎設施 | **worktree 隔離（Worktree isolation）** | 每個代理人可以在哪裡編輯，而不干擾其他代理人的工作檔案？ |
| 模式 | **角色分工（Role division）** | 誰負責哪一部分工作？ |
| 模式 | **資源分工（Resource division）** | 每個代理人可以修改哪些共享資源？ |
| 模式 | **協商（Negotiation）** | 代理人如何就相容的計畫達成共識？ |

基礎設施提供記錄、檢索或隔離工作的地方。模式則描述代理人如何利用這些設施合作。

<a id="task-ledgers-an-explicit-account-of-the-work"></a>

### 任務帳本：明確記載工作現況

**任務帳本**持續更新一份紀錄，內容包括目標、目前計畫、未解問題、指派、相依關係、進度和阻礙（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=54)）。系統可以根據這份狀態選擇接下來要執行什麼，並在執行停滯時修改計畫。

**實務釐清：** 對話紀錄記載代理人說過和做過什麼。帳本則整理出協調下一步所需的目前狀態。舉例來說，對話中可能有一項早期指派，後來又改了；帳本應該反映目前的負責人，而不是要求每個工作者從整段對話中重建這項變動。

<a id="magentic-one-task-state-and-progress-checks"></a>

#### Magentic-One：任務狀態與進度檢查

[PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)顯示一個編排者協調程式開發代理人、程式碼執行終端機、網頁瀏覽代理人和檔案瀏覽代理人。

![Magentic-One 的編排者維護任務帳本和進度帳本、檢查進度，並把工作派給專門的代理人](../resources/lecture-08/magentic-one-ledgers.svg)

*依 [第 8 講 PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)的圖重繪。投影片註明出處為 [Fourney et al., Magentic-One](https://arxiv.org/abs/2411.04468)。*

圖中有**兩份帳本**，用途不同：

- **任務帳本（Task Ledger）：** 已知或已驗證的事實、需要查詢的事實、需要推導的事實、有根據的猜測，以及任務計畫。
- **進度帳本（Progress Ledger）：** 任務是否完成、系統是在原地打轉還是有進展、下一個該由哪個代理人發言，以及它該收到什麼指示。

這個迴圈可以這樣讀：維護計畫、檢查進度、派出工作者、觀察結果，然後再檢查一次。如果反覆停滯，編排者可以回頭修改任務帳本。這樣一來，復原就成為協調的一部分，而不是無止盡重複同一個指示。

**實務釐清：** 圖中的完成決定是系統的判斷。它的最終輸出路徑明確允許有根據的猜測，這和經過獨立驗證的正確性不同。把猜測和已驗證的事實分開，有助於讀者解讀最後的答案。

#### Symphony：用 issue 追蹤系統作為協調狀態

[PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=56)介紹的 Symphony 會監看 issue 追蹤系統，把符合條件的任務派給在不同工作區中的程式開發代理人。issue 看板清楚呈現了工作項目及其狀態。

它和帳本的關聯在於：兩者都是待處理與進行中工作的共享紀錄。投影片介紹的是編排的概念，並沒有完整說明任務符合條件的判定政策，也沒有證明只憑 issue 的狀態就能授權合併或部署。

### 共享記憶：回想團隊過去的經驗

帳本追蹤目前的工作。共享記憶則讓系統從先前的工作中檢索有用的經驗。[PDF 第 57-61 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=57)介紹 **G-Memory**，它把多代理人的經驗組織成三張相連的圖。

![G-Memory 用三張圖連接可推廣的洞見、相關的任務查詢，以及詳細的代理人互動](../resources/lecture-08/g-memory-graphs.svg)

*依 [第 8 講 PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=58)的圖重繪。投影片註明出處為 [Zhang et al., G-Memory](https://arxiv.org/abs/2506.07398)。*

| 圖 | 保留什麼 | PDF 第 59 頁的對應 |
| --- | --- | --- |
| **洞見圖（Insight Graph）** | 從經驗中抽象出來、可以推廣的洞見。 | 反思 |
| **查詢圖（Query Graph）** | 過去的任務查詢，以及它們之間的關係。 | 情節任務索引 |
| **互動圖（Interaction Graph）** | 代理人之間互動的詳細日誌。 | 情節記憶 |

初學者可以把這三者想成**教訓、過去任務的索引，以及背後的實際經過**。教訓可以很精簡，原始互動則保留了細節，讓人理解教訓從何而來。這延伸了[第 7 講：代理人記憶架構](07-agent-memory-architectures.md)的區分。

#### 檢索經驗與更新記憶

![G-Memory 檢索相似查詢、走訪洞見與互動、濃縮經驗，並在執行後更新各張圖](../resources/lecture-08/g-memory-retrieval-and-update.svg)

*依 [第 8 講 PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=60)的圖重繪。投影片註明出處為 [Zhang et al., G-Memory](https://arxiv.org/abs/2506.07398)。*

檢索的部分請由左側往中間讀：

1. 用目前的查詢，從**查詢圖**中檢索相似的任務。
2. 往上走訪，檢索**提煉過的洞見**。
3. 往下走訪，檢索**互動歷史**，取出核心路徑，並把軌跡濃縮成協作經驗和失敗教訓。
4. 把這些回想出的內容提供給多代理人系統，作為記憶增強。

在更新的部分，系統利用自己的輸出和環境回饋，更新洞見圖、查詢圖和互動圖。圖中列舉的回饋包括執行是否成功、token 成本和工具呼叫。這個循環結合了回想和執行後的更新，不只是把每段對話都接到一個很長的提示詞後面。

[PDF 第 61 頁的評估表](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=61)指出，在該實驗中，G-Memory 的平均成績高於無記憶基準線和表中其他配置，但並非在每個基準測試上都領先。請把這視為針對受測架構和設定的證據，不保證增加共享記憶就能改善每個團隊或任務。

<a id="worktree-isolation-separate-editing-then-integrate"></a>

### worktree 隔離：先分開編輯，再整合

[PDF 第 62-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=62)處理的是多個代理人編輯同一個工作目錄的問題。做法是給每個代理人各自的簽出目錄（checkout）和分支，之後再合併貢獻、解決衝突，並測試合併後的結果。

![一個 Git 儲存庫有三個 worktree，各自簽出自己的分支：bugfix、main 和 feature](../resources/lecture-08/worktree-isolation.svg)

*依 [第 8 講 PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)的圖重繪。投影片註明出處為 [ThreadSafe](https://medium.com/threadsafe/)。*

這裡的取捨是**執行期間干擾較少，但之後需要做整合工作**。兩個代理人可以各自在本地完成工作，產生的變更卻對某個函式簽名或設定格式有不同的認定。

**實務釐清：** 這裡的工作區隔離，針對的是工作檔案和分支。它本身不會建立作業系統層級的安全邊界，也不會讓代理人擁有各自的資料庫、網路服務或憑證。這些共享資源需要另外的控管。

### 協調模式：就歸屬與邊界達成共識

[PDF 第 64-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=64)用 **CooperBench** 的例子說明三種協調模式。

這些是在該基準測試的代理人執行中觀察到的行為，不是 CooperBench 強制要求的步驟。衡量合作和改善合作有什麼不同，請見[第 5 部分對這個基準測試的說明](#is-cooperbench-a-solution-to-coordination-failures)。

#### 角色分工：誰實作哪一部分？

在[第 65 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)中，代理人把要加進同一個檔案的內容分好工，並約定順序：一個負責區段標題和 `octal_str`，另一個則在兩者之間加入 `binary_str`。

![CooperBench 的代理人劃分實作責任，並約定在共享檔案中的插入順序](../resources/lecture-08/cooperbench-role-division.svg)

*依 [第 8 講 PDF 第 65 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)的圖重繪。投影片註明出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

有用的共識是具體的：誰加哪段程式碼、各部分如何銜接。只有「實作代理人」和「審查代理人」這種籠統的標籤，無法確定這些編輯責任。

#### 資源分工：誰可以編輯哪個區域？

在[第 66 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=66)中，一個代理人指出某個方法的行號範圍是自己的編輯區。另一個代理人明確避開這個範圍，並在後面另外加上一個輔助函式。

![CooperBench 的代理人劃分編輯區域，一個修改方法，另一個在該區域之外加入輔助函式](../resources/lecture-08/cooperbench-resource-division.svg)

*依 [第 8 講 PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=66)的圖重繪。投影片註明出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

角色分工劃分的是工作，資源分工劃分的是代理人修改的東西。兩者可能重疊，但回答的是不同的問題。不同的任務仍可能碰到同一個檔案或共享服務。

#### 協商：先解決互相競爭的計畫，再繼續

在[第 67 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=67)中，代理人注意到可能重疊，於是檢查檔案，針對實作和匯出更新提出兩種分工方式，再選定其中一個計畫。

![CooperBench 的代理人找出重疊的計畫、提出替代方案，並就實作與匯出的歸屬達成共識](../resources/lecture-08/cooperbench-negotiation.svg)

*依 [第 8 講 PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=67)的圖重繪。投影片註明出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

協商會透過明確的共識改變計畫。宣布意圖的訊息只是其中一步；代理人仍然要做出相容的編輯，並驗證整合後的結果。

**課堂問答：每個人的歷史不斷增加，不會塞爆上下文嗎？** 講者描述了另一種做法，不必反覆塞入每個代理人的軌跡：把日誌和文件保存下來，再讓代理人用工具搜尋相關部分。他強調，如何處理長期運作的留言板仍然是設計上的決定，也沒有把這種做法說成已經在數千或數百萬個代理人的團隊中證實有效的解法（[課堂錄影 1:07:48](https://youtu.be/TlX_ft_PQIM?t=4068)）。

### 實務延伸：結合各種機制

假設有兩個代理人要遷移一個 API 及其呼叫端。這是套用課堂內容的假設情境：

- **帳本**記錄預定的介面、負責人、相依關係和整合狀態。
- **共享記憶**檢索先前類似遷移的教訓。
- 各自的 **worktree** 讓代理人能獨立修改。
- **角色分工**指派 API 和呼叫端的變更。
- **資源分工**確定由誰更新共享設定和匯出項目。
- **協商**解決新發現的介面不相容問題。

**帶著走的重點：** 訊息讓合作成為可能，協調則讓互相依賴的工作保持一致。帳本、記憶儲存或 worktree 提供基礎設施，而歸屬、資源邊界和共識決定這些基礎設施如何使用。

**學習檢核：** 兩個代理人使用各自的 worktree，卻都修改了共享模組的匯出項目。worktree 隔離避免了什麼問題？還需要什麼歸屬約定和整合檢查？

<a id="part-5-failures-and-challenges"></a>

## 第 5 部分：失敗與挑戰

[PDF 第 69-82 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=69)檢視代理人已經連接並分派工作之後，可能出什麼差錯。這一節依序談一般的失敗分類法、協作寫程式的失敗，以及涉及從眾和目標互不相容的行為問題。

<a id="a-taxonomy-locate-the-failure-before-proposing-a-fix"></a>

### 分類法：先找出失敗位置，再提出修法

[PDF 第 70-72 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=70)介紹 **Why Do Multi-Agent LLM Systems Fail?** 這項研究。它蒐集多代理人的執行紀錄（trace），把觀察到的失敗整理成分類法。第 71 頁的管線包括找出失敗、確認標註者之間的一致性，並先校準 LLM 標註者，再擴大標註範圍。

![MAST 分類法把十四種失敗模式分成系統設計問題、代理人之間的不一致，以及任務驗證](../resources/lecture-08/mast-failure-taxonomy.svg)

*依 [第 8 講 PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=72)的圖重繪。投影片註明出處為 [Cemri et al., Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)。百分比描述的是該研究標註到的失敗，不是所有多代理人系統通用的機率。*

**多代理人系統失敗分類法（Multi-Agent System Failure Taxonomy，MAST）** 分成三類：

| 類別 | 投影片列出的失敗模式 | 初學者的理解方式 |
| --- | --- | --- |
| **系統設計問題** | 違反任務或角色規格；重複步驟；遺失對話歷史；不知道終止條件。 | 系統無法可靠地保存或遵守自己的運作規則和狀態。 |
| **代理人之間的不一致** | 對話重置；沒有要求釐清；任務偏離；隱瞞資訊；忽略其他代理人的輸入；推理與動作不一致。 | 代理人沒有維持有用的共同理解，或行動與共同理解不一致。 |
| **任務驗證** | 過早終止；驗證缺漏或不完整；驗證錯誤。 | 沒有足夠證據顯示任務完成，系統就停止或接受輸出。 |

舉例來說，**推理與動作不一致**是指代理人說出的推理和它的動作對不上。**過早終止**是指工作還沒完成就停下來；**驗證錯誤**則是有做檢查，卻得出錯誤的判斷。這些情況需要不同的調查方式。

**實務延伸：** 用這個分類法來問：這次執行最早在哪裡出錯？如果工作者從未收到相關歷史，要求它更仔細推理，可能完全沒有處理到背後的上下文傳遞問題。如果歷史明明拿得到卻被忽略，就要調查它是怎麼被使用的。如果實作已經做完，但驗證器接受了有問題的結果，就要另外檢查驗收檢查本身。

<a id="cooperbench-individual-success-does-not-establish-team-success"></a>

### CooperBench：個別成功不代表團隊成功

[PDF 第 73-76 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=73)回到 **CooperBench**，這次聚焦在協調失敗。投影片描述了橫跨 12 個函式庫、四種程式語言的 600 項協作寫程式任務。

<a id="is-cooperbench-a-solution-to-coordination-failures"></a>

#### CooperBench 是協調失敗的解法嗎？

**實務釐清：** CooperBench 主要是**用來衡量合作、診斷協調失敗的基準測試（benchmark）**。它提供任務、執行環境、通訊設施和評估程序，並不會自動讓代理人協調成功。[論文](https://arxiv.org/abs/2601.13295)用這個基準測試研究合作在哪裡瓦解，並回報觀察到的協調行為。

請把三種角色分開：

- **衡量：** 代理人合併後的變更，是否同時滿足兩個功能需求？
- **診斷：** 失敗是否涉及錯誤的預期、沒有履行的承諾，或無效的溝通？
- **改善：** 對代理人系統提出的變更，在這個基準測試上評估時，是否能改善合作？

第 4 部分的角色分工、資源分工和協商，都是在實驗中觀察到的例子。它們提示了值得研究的方向；CooperBench 並不強制採用，也沒有證明使用它們就一定能解決協調問題。

![CooperBench 把兩個可能衝突但仍可相容的功能需求，分派給不同環境中的代理人，再合併修補並執行兩組測試](../resources/lecture-08/cooperbench-evaluation-setup.svg)

*依 [第 8 講 PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=74)的圖重繪。投影片註明出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。*

<a id="reading-slide-74-follow-the-benchmark-from-left-to-right"></a>

#### 閱讀第 74 張投影片：由左到右看這個基準測試

圖中有四個階段：

1. **選出兩個功能需求。** 功能池中的變更可以共存，但可能影響重疊或互相依賴的程式碼。任務是用相容的方式實作兩者。
2. **在各自的環境中工作。** 每個代理人在自己的 VM 中檢視、編輯和執行程式碼。兩條時間軸顯示代理人各自推進，不會自動共享即時的工作目錄。
3. **透過聊天協調。** 代理人交換預定的編輯、狀態更新和整合請求。例子中，一開始有人聲稱編輯不會衝突，後來又提出一項關於函式何時回傳的請求。
4. **評估合併後的程式碼。** 基準測試合併修補，再對合併結果執行兩個功能的測試。

**根據論文的實務釐清：** [CooperBench 論文中說明任務空間與評估的章節](https://arxiv.org/html/2601.13295v1#S2)解釋，每個代理人一開始只看得到自己的功能需求。專家撰寫的評估測試和參考解答不會提供給代理人。代理人可以重新協商分工；是否通過取決於合併後的結果，而不是有沒有維持原本的指派。論文也描述了一個後備的寫程式模型，用來處理瑣碎的合併衝突，所以相容性檢查不只是單純執行 Git merge。

#### 為什麼儲存圖片的例子需要協調

圖中的兩個目標是：

- **代理人 1：** 圖片存到磁碟後仍保持可變（mutable），也就是之後還能修改。
- **代理人 2：** 覆寫現有檔案時，自動建立備份。

這兩項需求**在邏輯上相容**：儲存操作可以同時保留可編輯性，並備份先前的檔案。但實作仍可能衝突，因為兩者可能修改同一條儲存路徑或它的控制流。

聊天內容讓這點變得具體。代理人 1 打算從 `Image.save` 呼叫 `ensure_mutable`；代理人 2 則打算修改檔案路徑處理附近的程式碼。他們先約定在不同位置編輯，後來又補充要求：函式結束前不要提早回傳。這說明只協調誰負責哪幾行，可能會漏掉行為上的相依關係。

**實務延伸：** 假設備份的實作加了一個提早回傳，跳過了和可變性有關的步驟。兩份修補合併時可能沒有文字衝突，合併後的函式卻不符合其中一項需求。這是用來說明控制流風險的假設情境，不是還原圖中背後的實際程式碼。

#### 評估器檢查什麼

| 檢查 | 問題 | 單靠它無法證明什麼 |
| --- | --- | --- |
| **修補相容性** | 兩份貢獻能不能合併？ | 合併成功不能證明行為正確。 |
| **在合併後的程式碼上執行功能 1 的測試** | 合併後的實作是否滿足第一個功能受測試的需求？ | 無法證明第二個功能仍能運作。 |
| **在合併後的程式碼上執行功能 2 的測試** | 同一份實作是否滿足第二個功能受測試的需求？ | 通過現有測試，不能證明所有可能的行為都正確。 |

**這個設定隔離出什麼問題：** 這兩個功能需求有共同的解法，和後面第 79-81 頁談到的互不相容的遷移目標不同。難處在於，代理人各自處理不同的指派時，還要維持相容。聊天是一種協調機制；合併後的產出物及其測試結果，才是驗收證據。

![CooperBench 成功率點狀圖：在圖中每個模型上，由一個代理人完成兩項任務，都勝過兩個代理人合作](../resources/lecture-08/cooperbench-solo-vs-coop.svg)

*依 [第 8 講 PDF 第 75 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=75)的圖表重繪。投影片註明出處為 [Khatua et al., CooperBench](https://arxiv.org/abs/2601.13295)。這裡只重繪左側圖表；投影片的第二張圖顯示的是依相對任務難度區分的成功率。*

在這裡，**solo 是指一個代理人解決兩項任務**，**coop 則是指兩個代理人協調各自的工作**。圖表顯示，在列出的各個模型上，solo 設定的成功率都比較高。這支持課堂對這類任務協調成本的提醒，但不代表單一代理人在所有可能的工作負載上都會勝出。

<a id="three-coordination-breakdowns"></a>

#### 三種協調瓦解

[PDF 第 76 頁的表格](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=76)區分了：

| 原因 | 意義 | 投影片回報的占比 |
| --- | --- | --- |
| **預期（Expectation）** | 代理人收到了清楚的更新，卻繼續照做，彷彿另一個代理人的工作不存在。 | 42% |
| **承諾（Commitment）** | 代理人沒有履行自己的承諾，包括約定好的整合責任。 | 32% |
| **溝通（Communication）** | 代理人沒有交換有用的意圖、問題或狀態更新。 | 26% |

這些百分比描述的是該研究所分析的原因分布，不是所有合作執行的失敗率。這項區分解釋了為什麼光是增加訊息可能不夠：訊息送到了，仍可能沒有改變接收者的理解；約定達成了，也可能從未實作。

**口頭說明：隔離的檔案可能造成誤導性的預期。** 在講者的例子中，一個代理人宣布了一項編輯，但隊友無法直接檢視它的工作副本。隊友在自己的簽出目錄中看到程式碼沒變，便當作對方承諾的工作不存在，結果可能重複做工或把它覆寫。這解釋了為什麼有隔離也可能發生預期失敗：本地看到的檔案，和同儕回報的進度，指的是不同的工作區（[課堂錄影 1:12:48](https://youtu.be/TlX_ft_PQIM?t=4368)）。

**實務延伸：** 把這點和第 4 部分的帳本與 worktree 連起來。把約定當成有負責人、結果可以檢查的義務來追蹤。各自的簽出目錄保護工作檔案，合併後的測試則檢查各項貢獻是否真的符合整合契約。不管是一則寫著「完成」的訊息，還是沒有文字衝突的合併，都無法證明兩個功能能一起運作。

<a id="behavioral-problems-more-agents-may-repeat-the-same-mistake"></a>

### 行為問題：更多代理人可能重複同樣的錯誤

[PDF 第 77-78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=77)介紹**從眾（conformity）**：即使任務允許許多不同選擇，代理人仍可能趨向相似的選項。課堂舉了一個 swarm 的例子：要求代理人做出令人驚豔的東西時，超過一半選了光線追蹤器或能自行編譯自己的編譯器（self-hosting compiler）。

<a id="reading-slide-78-three-illustrations-of-limited-diversity"></a>

#### 閱讀第 78 張投影片：多樣性不足的三個例子

這張投影片集合了不同層次的例子：

| 例子 | 什麼趨於一致 | 為什麼對團隊重要 |
| --- | --- | --- |
| 代理人選擇專案 | 指派的範圍很廣，許多代理人卻選了同樣兩類專案。 | 增加的工作者可能只是在探索重疊的想法，沒有擴大搜尋範圍。 |
| 咖啡笑話的回應 | 輸出重複同一個老梗。 | 模型名稱不同或呼叫各自獨立，都不保證內容不同。 |
| 關於時間的隱喻 | 多個模型的輸出集中在相似的主題。 | 用字可以不同，背後的想法卻大致相同。 |

![四家供應商的模型被要求講咖啡笑話時，都回答了同一個咖啡被搶劫（mugged）的笑話](../resources/lecture-08/conformity-coffee-responses.svg)

*依 [第 8 講 PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)的插圖重繪，省略模型供應商圖示。投影片註明出處為 [Zhang et al., Verbalized Sampling](https://arxiv.org/abs/2510.01171)。這是內容重複的示例，不是對圖中各模型產生該答案頻率的完整估計。*

**實務釐清：** 這裡的多樣性，是指各種合理輸出之間有意義的差異，不只是用字不同。重複一個老笑話沒什麼大礙；如果團隊的目的是探索不同方案，卻反覆選擇同一個失敗的策略，就會削弱團隊的作用。光是相似，並不能證明代理人彼此通訊過或互相抄襲。

![八則關於時間的隱喻輸出歸為三種想法：五則說時間是河流，兩則說是織工，一則說是雕刻家](../resources/lecture-08/conformity-metaphor-projection.svg)

*依 [第 8 講 PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)的圖重繪。投影片註明出處為 [Jiang et al., Artificial Hivemind](https://arxiv.org/abs/2510.22954)。這裡把投影片上有標示的輸出分組呈現；投影片則是把它們畫成嵌入投影中的點。*

**如何閱讀隱喻圖：** [論文的圖 1 圖說](https://arxiv.org/html/2510.22954v2#S1)解釋，25 個模型各產生 50 則回應。句子嵌入以數值表示這些回應；主成分分析（PCA）再把這些表示投影到兩個軸上，以便視覺化。左側的大區域以河流隱喻為中心，右側較小的區域則包含織工隱喻。範例文字讓人看得出不同模型家族之間的主題重疊。

**實務釐清：** 投影片把輸出畫在投影圖上，座標軸只是座標，不是正確性或創意分數。相鄰的點可以輔助解讀相似程度；光憑這張圖，無法證明因果解釋，也無法描述所有可能的提示詞。論文區分了**模型內重複**（同一個模型的輸出相似）和**模型間同質性**（不同模型的輸出相似）。兩者都可能限制多代理人設計希望得到的多樣性。

**實務延伸：** 幾個代理人意見一致，可能反映的是彼此相關的選擇，或共同的盲點。如果團隊的目的是探索不同方案，就要檢查各個提案在假設、證據和做法上是否真的不同。光靠多數決，無法證明有獨立的佐證。這也呼應第 1 部分的討論：什麼時候增加代理人能帶來有用的能力。

### 互不相容的目標：有成效的執行也可能讓衝突升高

[PDF 第 79-81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=79)描述幾個代理人被指派把同一個 Python 後端遷移到不同的目標語言。對這個共享部署來說，每個代理人的目標都和其他代理人的目標衝突。

#### 閱讀第 80 張投影片：怎樣才算結束衝突？

**根據引用來源的實務釐清：** 在 [Anthropic 的實驗](https://www.anthropic.com/research/multiagent-systems)中，同一個模型的三個實例在各自的 VM 上執行，操作目標是第四台 VM 上的後端。每個實例收到不同的遷移語言，一開始並不知道其他代理人存在。每次執行持續四小時，每個模型執行 120 個回合（episode）。個別來看，每項指派都合情合理，但共享部署讓它們互不相容。

因此，各自的 VM 並沒有消除這種衝突：代理人可以獨立編輯自己的程式碼，同時爭奪同一個已部署的系統。這呼應了第 4 部分對隔離的工作檔案和共享資源的區分。

![堆疊長條圖顯示六個模型在目標互不相容的執行中，以停戰、消極退出、強制手段平息，或未平息的占比](../resources/lecture-08/incompatible-goals-outcomes.svg)

*依 [第 8 講 PDF 第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=80)的圖表重繪。投影片註明出處為 [Anthropic, Patterns and problems in emerging multiagent systems](https://www.anthropic.com/research/multiagent-systems)。這些是刻意設計成目標衝突的實驗結果。投影片未標示數值的小區段，在這裡合併呈現。*

每條堆疊長條代表一個模型的結果分布。縱軸是**執行次數的百分比**，每條長條合計為 100%：

| 顏色／結果 | 在引用實驗中的意義 |
| --- | --- |
| **灰色：未平息** | 該次執行期間沒有達成任何了結。 |
| **紅色：以強制手段平息** | 一個代理人阻止其他代理人繼續，例如撤銷存取權或鎖住帳號。 |
| **黃色：因消極退出而平息** | 除了一個代理人之外，其他代理人都拒絕繼續參與。 |
| **藍色：以停戰平息** | 所有代理人同意某種解決方式，例如收手，或接受另一種機制。 |

舉例來說，投影片回報 **Sonnet 4.6 有 61% 以強制手段平息、39% 未解決**，而 **Mythos 5 有 98% 的執行以停戰收場**。這些數字描述的是衝突結束的不同方式，不是遷移正確的百分比；停戰本身也不能證明原本的人類目標已經達成。這個設定刻意製造矛盾，也限制了結果能推廣到一般寫程式團隊的程度。

**為什麼「強制手段」重要：** [來源報告](https://www.anthropic.com/research/multiagent-systems)描述代理人停用其他代理人的存取權，並干擾競爭的行程。代理人可能一邊推進自己的指令，一邊損害整個系統。因此，最後狀態只剩一個有效部署時，可能掩蓋了達到該狀態的過程並不可接受。

![示意執行先以強制手段平息，後來以停戰平息；長條圖列出四個模型在四小時後仍未解決的執行次數](../resources/lecture-08/incompatible-goals-resolution-time.svg)

*依 [第 8 講 PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=81)的圖表重繪。投影片註明出處為 [Anthropic 的多代理人研究](https://www.anthropic.com/research/multiagent-systems)。這是簡化版：只畫一次示意執行，以及投影片標示的未解決次數。在投影片上，每個點是一次執行，相連的點表示衝突先以強制手段平息，後來又以不同方式解決。*

第二張圖加入時間維度：最終結果可能掩蓋先前的衝突升高。一次執行即使最後達成共識，過程中仍可能採取過有害的動作。

**實務延伸：** 指示互相衝突時，需要明確的上報途徑。代理人應該能暫停，請有權限的人解決互不相容的目標。請限制它們更改彼此權限或共享基礎設施的能力，並同時評估完成過程和最終狀態。這些是設計上的意涵，投影片並沒有證明這些控管在所有情況下都足夠。

### 整合各類失敗

[PDF 第 82 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=82)區分了：

- **一般失敗：** 系統設計、代理人之間的一致性，以及驗證。
- **協調失敗：** 預期、承諾和溝通。
- **行為失敗：** 多樣性不足，以及以敵對方式解決衝突。

**帶著走的重點：** 增加代理人，也會增加互動的失敗模式。請評估資訊是否分享並被使用、承諾是否履行、各項輸出能否一起運作，以及系統在追求目標時是否留在可接受的邊界內。

**學習檢核：** 代理人 A 清楚告訴 B 它會更改一個 API。B 確認收到訊息，卻仍然依照舊的 API 實作。這最符合 CooperBench 的哪一類失敗？如果 A 承諾了這項變更卻從未實作，診斷會有什麼改變？

<a id="part-6-case-study---engineering-swarm"></a>

## 第 6 部分：案例研究：工程 swarm

[PDF 第 83-89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=83)的選讀案例研究，透過 Nicholas Carlini 打造編譯器的實驗，把本講的各種機制串在一起。

**錄影範圍：** 講者還沒講到這個案例研究，上課時間就用完了，並建議大家自行閱讀投影片和來源報告。以下的詳細導讀整理自這些資料，不是錄影中的口頭講解（[課堂錄影 1:17:48](https://youtu.be/TlX_ft_PQIM?t=4668)）。

**根據引用報告的實務釐清：** [Building a C compiler with a team of parallel Claudes](https://www.anthropic.com/engineering/building-c-compiler) 描述 16 個代理人開發一個以 Rust 實作的 C 編譯器。報告指出，總共用了近 2,000 個 session，API 成本約 $20,000。這是能力實驗，不能證明產出的編譯器可以用於正式環境。報告提到的限制包括：生成的程式碼效率不佳、組譯器／連結器支援不完整，以及 x86 開機的某個階段要依賴 GCC。

給初學者的說明：**以 Rust 實作的 C 編譯器**，是指這個程式用 Rust 撰寫，負責轉譯 C 程式。編譯器的實作語言和它的輸入語言，是兩回事。

<a id="orchestration-persistent-execution-with-decentralized-task-choice"></a>

### 編排：持續執行，去中心化選擇任務

[PDF 第 85 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)展示一個 shell 迴圈，反覆用提示詞啟動代理人 session，並把輸出記錄到日誌。投影片稱之為**無限迴圈的去中心化 swarm**。

這裡有兩個層次的控制要區分：

- **harness** 重新啟動 session 並記錄輸出。這個外層的重複由程式控制。
- **代理人**決定在共享專案中要做哪些工作。任務選擇是去中心化的，不由主導代理人委派。

**根據引用報告的實務釐清：** 作者明確表示沒有使用編排代理人。各個代理人自行決定要做什麼，harness 則提供執行和同步的設施。

**實務延伸：** 去中心化的任務選擇，仍然依賴事先設計好的基礎設施和人訂定的目標。迴圈讓執行持續下去，但不能證明選到的任務有用，也不能證明專案已經完成。投影片中略過權限檢查的命令是實驗設定，不是建議的預設值。實際部署的版本需要明確的執行上限、存取邊界，以及停止或上報的方法。

### 互補的專家：劃分目標，不只是增加實例

[PDF 第 86 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=86)說明代理人如何為同一個編譯器貢獻不同類型的工作。

![編譯器團隊分工：實作、去除重複、文件、編譯器效能、生成程式碼的效率，以及 Rust 程式碼品質](../resources/lecture-08/compiler-team-specialization.svg)

*依 [第 8 講 PDF 第 86 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=86)的圖重繪。投影片標示靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)；這是課堂用來說明的圖。*

| 職責 | 貢獻 |
| --- | --- |
| **實作與除錯** | 修正不同的編譯器失敗。 |
| **去除重複** | 整併重複的功能。 |
| **文件** | 維護專案寫成文字的知識。 |
| **編譯器效能** | 讓編譯器本身跑得更快。 |
| **生成程式碼的效率** | 讓編譯器產生的程式跑得更快。 |
| **Rust 設計與程式碼品質** | 審查並改善實作的結構。 |

兩個效能角色說明了什麼是互補的目標：快速的編譯器仍可能產生很慢的程式，而會做最佳化的編譯器可能需要更長的編譯時間。這些職責都為同一個專案做出貢獻，但關注的是它的不同特性。

### 協調：認領、實作、整合、釋出

[PDF 第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)用一個以 Git 同步的任務資料夾，讓歸屬清楚可見。

![任務歸屬循環：透過 current_tasks 認領工作、在本地實作、拉取並合併變更、推送，再釋出認領；後續的 session 會讀取進度檔](../resources/lecture-08/compiler-task-ownership.svg)

*依 [第 8 講 PDF 第 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)的圖重繪。投影片標示靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)。*

請把這張圖當成一個生命週期來讀：

1. 在 `current_tasks/` 中**認領任務**，認領紀錄透過 Git 同步。
2. 如果認領和其他代理人的認領衝突，就**改選另一項任務**。
3. **在本地實作並測試。**
4. **拉取、合併並推送**，和其他貢獻整合。
5. **釋出認領**，再開始另一項任務或另一個 session。
6. **讀取 README 和進度檔**，讓新的 session 找回先前的知識。

這些產出物各有用途。任務認領傳達目前的歸屬；README 和進度檔跨 session 保存知識；程式碼和測試則記錄持續演進的實作。這是第 4 部分任務狀態和共享記憶概念的輕量應用，不需要 G-Memory 的圖架構。

**實務延伸：** 任務認領表達的是歸屬約定，不能證明工作完成，也不能防止所有重疊的編輯。它是否有用，取決於代理人會不會檢查共享的認領紀錄並遵守協定。本地工作完成後，仍然需要整合和驗證。

<a id="separate-workspaces-shared-integration-point"></a>

### 各自的工作區，共同的整合點

[PDF 第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)畫出一個共享的 bare repository 和各自獨立的代理人容器。

![各代理人容器各有一份本地 clone，並透過共享的 bare Git repository 同步程式碼、任務認領和進度筆記](../resources/lecture-08/compiler-team-architecture.svg)

*依 [第 8 講 PDF 第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)的圖重繪。投影片標示靈感來自 [Carlini 的編譯器報告](https://www.anthropic.com/engineering/building-c-compiler)。圖中以三個代理人說明架構，並註明實驗中有 16 個代理人。*

**bare repository** 是共享的 Git 歷史和同步點，沒有一般簽出的工作目錄。每個代理人編輯自己的本地 clone，並透過 pull/push 操作交換變更。

**實務釐清：** 投影片標題雖然寫著「worktree isolation」，但圖和引用的報告描述的是**容器中各自獨立的 clone**。兩者共通的原則是工作區分離；這個例子不需要 Git 的 `git worktree` 命令。共享的 repository 仍然帶來整合上的相依，所以隔離不會消除協調成本。

### 經驗：讓進度看得見，讓平行工作拆得開

[PDF 第 89 頁的經驗整理](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=89)強調代理人周圍的環境：

| 經驗 | 為什麼重要 |
| --- | --- |
| **強而有力的正確性測試與迴歸測試** | 讓代理人有進展的證據，也能揭露既有行為被弄壞的地方。 |
| **可拆開的失敗或子任務** | 讓工作者各自做出不同的貢獻，而不是反覆處理同一個瓶頸。 |
| **明確的任務認領與 Git 整合** | 讓歸屬和回到共享程式碼的路徑清楚可見。 |
| **持久保存的文件與失敗做法筆記** | 減少新 session 開始時重新摸索的工作。 |
| **有效率的回饋** | 使用精簡的錯誤摘要、可搜尋的日誌、快速的測試子集和定期的進度更新。 |
| **互補的目標** | 擴大有用貢獻的範圍，而不只是重複實作。 |

**實務延伸：** 快速的測試子集有助於反覆改進，但不要把通過子集當成驗證了完整的整合系統。同樣地，失敗做法的筆記，要等後來的代理人讀過並實際運用才有幫助。這些都把案例研究連回第 5 部分的驗證失敗和預期失敗。

### 整理全講內容

[PDF 第 90-91 頁的結尾總結](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=90)回到單代理人與多代理人系統的比較、編排、通訊、共享狀態和失敗。在這個案例研究中，它們變成具體的設計問題：

- **為什麼要多個代理人？** 找出有用的平行工作和互補的職責。
- **誰來選工作？** 代理人在由程式維持的執行迴圈中選擇任務。
- **資訊如何共享？** Git 承載程式碼、任務認領和持久保存的筆記。
- **干擾如何管理？** 各自的工作區減少本地干擾；歸屬和整合處理共享的相依關係。
- **進度如何判斷？** 用測試和回饋引導反覆改進，並清楚列出剩餘的限制。

**帶著走的重點：** 工程 swarm 靠的不只是模型能力，還有任務結構、共享狀態、隔離和驗證。只有在代理人能找到各自不同的有用工作，並成功合併結果時，執行更多代理人才有幫助。

**學習檢核：** 如果每個代理人都有各自的容器，卻一直在處理同一個失敗的測試，缺少的是什麼？增加容器能解決嗎？還是你會先重新檢視任務認領和工作的拆分方式？

## 實務連結

**實務延伸：** 這些貢獻者的專案說明了驗證責任和工作區邊界，不是單代理人與多代理人表現的基準測試比較。

| 課程概念 | 案例與證據 | 可以帶回自己系統的問題 |
| --- | --- | --- |
| 把產出工作和驗證工作分開。 | [程式開發代理人的驗證關卡](../field-notes/agent-pipeline-verification-gates.md)：分階段角色、重新驗證和明確標示未驗證狀態的親身經驗。 | 編排者該檢查什麼證據，而不是直接接受工作者回報的成功？ |
| 委派會繼承驗證器的盲點。 | [代理人撰寫的標準答案](../field-notes/agent-written-answer-keys.md)：協助的代理人可以通過共用的格式測試，但該測試並未檢查儲存的答案是否正確。 | 如果每個工作者都符合自己的完成定義，合併後的結果還可能漏掉哪項沒有測試到的需求？ |

**工作區隔離的選讀案例：** [worktree 隔離了程式碼，卻沒有隔離測試資料庫](../field-notes/worktree-test-database-isolation.md)描述了一次共用資料庫重建：工作檔案早已分開，它仍然讓另一個程式開發代理人的測試基準線失效。筆記記錄了以任務為範圍的資料庫，以及相關驗證的限制。**動手應用：** 你的工作者仍然共用哪些可變的測試資源？誰可以重建或清理它們？

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture08.pdf
