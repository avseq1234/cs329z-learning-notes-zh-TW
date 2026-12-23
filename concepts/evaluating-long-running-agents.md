# 評估長時間執行的代理人任務

**課程來源：** [第 4 講：為什麼要重複同一個任務？](../lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [第 5 講：編排與遙測](../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [第 5 講：最佳實務與挑戰](../lectures/05-frameworks-and-orchestration.md#part-6-best-practices-and-challenges-pdf-pages-123-132)

## 核心問題

代理人任務會重試、等待，或執行好幾個小時。除了最後一次嘗試是否成功之外，評估還應該計算什麼？

<a id="count-attempts-not-only-outcomes"></a>

## 計算嘗試，而不只是結果

長時間執行的任務中，有兩種不同的東西會重複，評估應該說明計算的是哪一種。

- **活動重試**（activity retry）發生在單次執行之內。第 5 講的示範讓一個活動失敗兩次，在第三次嘗試時成功，之後工作流程就完成了（[PDF 第 107-111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）。重試政策會設定預算；備份示範最多允許五次嘗試（[PDF 第 101-104 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)）。重試對暫時性失敗有幫助，但不會讓模型錯誤的解讀變正確。
- **試驗**（trial）是從評估的角度來看，從頭完整執行任務一次。[第 10 講的共通詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)把試驗定義為「對任務的一次嘗試」，因此同一個任務可以有好幾次試驗（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。第 4 講的 `pass@k` 與 `pass^k` 就是針對 `k` 次這樣的試驗定義的（[PDF 第 64-65 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=64)）：`pass@k` 問是否至少有一次試驗成功，`pass^k` 問是否全部成功。某次試驗中的活動即使需要三次嘗試，只要該次執行在重試預算內完成，仍算一次成功的試驗。

因此，長時間執行的任務有三種不同的成功衡量方式：每個活動是否第一次嘗試就成功、該次執行最終是否在重試預算內成功，以及多次試驗的完整執行是否能重複成功。單次執行最終成功，並不能說明第三項；必須從頭再執行任務，才能知道。

[第 15 講的重複試驗一節](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-5-handling-nondeterminism-pdf-pages-83-88)以彙整之前的各任務計數，正式定義 `pass@k` 與 `pass^k`。[重複試驗的成功與一致性](repeated-trial-success-and-consistency.md)提供公式，並說明有限樣本估計與假想母體機率之間的差別。把失敗送進下一次嘗試的自適應修復迴圈，與彼此獨立的完整任務試驗，是不同的協定。請回報哪些上下文或狀態會延續、環境如何重設，以及整個「重試加挑選」程序的成本。

重試也會改變一次執行的成本，以及它可能重複做的事。寫入外部系統時，除非寫入是冪等的，否則重試可能重複產生副作用；請見[持久化執行與重試](durable-execution-and-retries.md)。談失敗的投影片把逾時、重試上限與執行預算，和執行紀錄、監控並列（[PDF 第 125 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=125)）；談評估的投影片則把準確率、成本與延遲列為要依自己任務選擇的指標（[PDF 第 127-128 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=127)）。

**實務延伸：** 課程並沒有為長時間執行的任務定義一組指標。應用這些投影片的一種方式，是為每個任務記錄：

| 衡量項目 | 回答的問題 | 課程依據 |
| --- | --- | --- |
| 最終結果 | 任務結束時的狀態正確嗎？ | [評估工具使用](evaluating-tool-use.md)中的結果檢查 |
| 單次執行內的活動重試 | 每個活動需要幾次嘗試？有沒有活動用盡重試預算？ | 重試政策與不穩定活動的示範（第 5 講，PDF 第 101-111 頁） |
| 跨試驗的可重複性 | 從頭完整執行 `k` 次，有幾次成功？ | `pass@k` 與 `pass^k` 的比較（第 4 講，PDF 第 64-65 頁） |
| 經過時間，包括等待 | 有人需要結果時，能及時據以行動嗎？ | 延遲（第 5 講，PDF 第 127-128 頁） |
| 所有嘗試的總成本 | 一次成功的結果花了多少成本？ | 成本與執行預算（PDF 第 125、127-128 頁） |
| 升級給人處理的次數與原因 | 任務多常交給人？為什麼？ | 實務延伸：[結構化輸出與驗證](structured-output-and-validation.md)中的權限檢查；重試上限與執行預算（PDF 第 125 頁） |
| 重複的副作用 | 重試是否把同樣的內容寫了兩次？ | [持久化執行與重試](durable-execution-and-retries.md)中的冪等性 |

<a id="telemetry-is-not-evaluation"></a>

## 遙測不等於評估

執行時間軸與追蹤工具會顯示活動順序、重試、等待、延遲與成本（[PDF 第 106-121 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=106)）。結尾的回顧（[PDF 第 122 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=122)）涵蓋編排、可觀測性、軟體工程實務與建立評估，但沒有對遙測做不到什麼下結論。[課堂筆記對這部分的解讀](../lectures/05-frameworks-and-orchestration.md#what-telemetry-shows)則得出一個結論：持久化的編排與遙測，無法取代領域專屬的驗證、人工核准或答案品質評估。本頁採用這項解讀作為實務整理，並不是投影片上的主張。執行紀錄說明發生了什麼，評估則判斷結果好不好。

[第 10 講結果投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#results-with-receipts)上的範例憑證，要求排行榜「每一列都要有完整憑證」（FULL RECEIPTS FOR EVERY ROW），並把一次試驗的狀態與獎勵放在不同欄位（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。那次試驗的總時間為 1h 21m 21s，狀態是 Completed，獎勵卻是 0.00。[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md#a-stopping-rule-is-not-a-success-rule)把結束執行的條件，與為成果評分的驗證器分開。

**實務延伸：** 對於無人看管的工作，一次執行可能依自身狀態回報成功，卻沒有產生任何有用的東西。檢查工作上次產生輸出的時間，並對每條後備路徑發出警示，能抓到執行成功率抓不到的失敗。

## 與實務的連結

以下是貢獻者使用特定系統的經驗，不是課程的研究結果：

- [非確定性代理人測試](../field-notes/testing-non-deterministic-agents.md#handling-non-determinism-repeated-runs--a-pass-rate-gate)筆記在部署到開發環境後，每個案例重複 5 次，部署到正式環境後重複 10 次，並以平均通過率作為關卡；對會寫入外部系統的案例，門檻更嚴格。作者指出，平均通過率與 `pass^k` 不是同一個指標。
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#tiered-confidence-and-handoff)只有在部署檢查通過時才自行提交修正，證據較弱時則交回給人。在那裡，升級給人處理是設計好的結果，每一級的條件也都說明缺少哪種證據。
- [驗證關卡](../field-notes/agent-pipeline-verification-gates.md#layer-3-authority--who-is-allowed-to-say-done)筆記把每項主張回報為已驗證、已完成但未驗證，或受阻，因此未完成的主張不會回報為完成。
- [個人代理人作業系統](../field-notes/personal-agent-os-memory.md#lessons-and-trade-offs)筆記描述有些排程工作維持載入六個月卻沒有任何輸出，還有一個通知工作因為後備機制沒有發出警示，以降級模式執行了約兩個月。
- [語意不明的派送逾時](../field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)筆記重建了一起事件：呼叫方回報逾時，同一個任務提示詞卻在兩個時間重疊的代理人工作階段中執行，兩者都有工具活動；第二個工作階段是由什麼啟動的，並未經過驗證。作者把四種各自需要證據的狀態分開：請求已送出、執行者已接受、執行正在進行或已終止，以及結果已抵達目的地。用作者的話說，「成功送出並不能證明已執行；等待失敗也不能證明未被接受」。筆記也沒有把兩個有工具呼叫的工作階段算成兩次副作用；外部結果仍未驗證。

## 檢查你的理解

1. 某個工作流程的活動失敗兩次，第三次嘗試成功，執行也完成了。這次執行算一次通過的試驗嗎？要讓 `pass@k` 與 `pass^k` 對這個任務有任何說明力，還需要什麼？除了「成功」之外，關於這次執行，你會記錄什麼？
2. 某個代理人沒有完成任務，而是把它交給人。什麼情況算失敗？什麼情況是系統依設計運作？要分辨兩者，你需要記錄什麼？
3. 某個排程工作每天都回報執行成功，但它的輸出一週前就不再改變。哪項衡量會抓到這個問題？哪些不會？
