# 評估工具使用

**課程來源：** [第 4 講：評估工具使用](../lectures/04-tool-use.md#part-5-evaluating-tool-use-pdf-pages-58-68) | [PDF 第 58-68 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=58)

**其他課程來源：** [第 13 講：代理人基準測試](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [PDF 第 30-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)

## 核心問題

如果代理人給出看似合理的最終答案，我們要怎麼知道它是否正確使用了工具，並讓系統處於正確的狀態？

<a id="evaluate-at-several-levels"></a>

## 在多個層級上評估

| 層級 | 要檢查什麼 | 可能漏掉什麼 |
| --- | --- | --- |
| **呼叫（Call）** | 是否選對工具或正確地不用工具、介面是否真實存在、引數是否恰當。 | 後續的呼叫、違反政策的情況和最終結果。 |
| **執行紀錄（Trace）** | 必要的證據、呼叫順序、錯誤、重試和核准關卡。 | 過程看似合理，最終狀態卻不正確。 |
| **結果（Outcome）** | 產生的資料庫或系統狀態，與任務目標比對。 | 中途有不安全的動作，最後卻碰巧處於正確的狀態。 |
| **可重複性（Repeatability）** | 同一項任務在重複試驗中是否都成功，例如 `pass^k`。 | 個別失敗是由哪個步驟造成的。 |

課堂介紹的基準測試各自強調不同的層級。BFCL 包含函式呼叫比對，以及正確行為是「不呼叫」的任務。ToolBench / ToolEval 以自動評估器評量較長的 API 使用解法。最初的 tau-bench 把最終資料庫狀態與標註的目標比對，並重複試驗，以揭露不穩定的成功。沒有任何單一分數能證明四個層級都沒問題；各基準測試的設定和限制，見[課堂筆記](../lectures/04-tool-use.md#three-benchmarks-three-views-of-success)。

[第 5 講的結語建議](../lectures/05-frameworks-and-orchestration.md#evaluate-the-task-you-actually-have)把這點延伸到工具呼叫之外：在最佳化工作流程或 harness 之前，先選擇有代表性的任務和領域專屬的指標。遙測顯示發生了什麼，評估則判斷結果是否符合任務要求。

在[第 10 講對單回合評估與代理人評估的比較](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#single-turn-versus-agent-evaluation)中，代理人受命撰寫 MCP 伺服器，它做了一連串工具呼叫，然後宣布「我做到了！」，但評分來自檢查伺服器是否真能運作的測試（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=41)）。該講的[評分器比較](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)在程式碼式方法中，列出了結果驗證、針對所用工具及其參數的工具呼叫驗證，以及針對回合數和 token 用量的對話紀錄分析（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=50)）。前兩種方法分別對應上面的「結果」和「呼叫」層級。

## 從工具檢查到一次基準測試嘗試

第 13 講把這些檢查放進互動式任務中：一段問題敘述、一個起始環境，以及一條驗證規則。交付成果或最終狀態提供結果證據；軌跡則能揭露中途的違規，或解釋失敗的原因。光是最終回應正確，不一定能確立執行成功（[PDF 第 30-33 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=30)）。

[評估協定](benchmark-tasks-and-evaluation-protocols.md)還會指定嘗試次數、停止規則、工具、存取權限和預算。測量可重複性時，必須寫明這些條件。在一次執行內重試某個工具，和重複整個任務，是不同的操作；見[評估長時間執行的代理人](evaluating-long-running-agents.md)。[不確定性與成本](evaluation-uncertainty-and-cost.md)則有助於解讀最後得到的彙總分數。

## 為每個證據層級選擇評分器

[第 15 講的評分器比較](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-2-grader-types-pdf-pages-12-23)把可執行的檢查、人類判斷和模型判斷，與它們所檢視的證據區分開來。上述層級描述的是要評量什麼，而不是必須由哪種評分器評量：腳本可以檢視執行紀錄，模型或人也可以檢視最終成品。

[評分器設計與證據](grader-design-and-evidence.md)說明如何選擇標準、辨識偽陽性與偽陰性，以及結合多種檢查。[以模型為評審](model-based-judging.md)說明評分標準（rubric）的形式和主動檢視；[評審偏誤與驗證](judge-biases-and-validation.md)則探討那些判定是否可信。關於可重複性層級，[重複試驗的成功與一致性](repeated-trial-success-and-consistency.md)提供 `pass@k` 和 `pass^k` 的公式，不會把平均通過率和「每次嘗試都成功」的一致性混為一談。

## 與實務的連結

以下是關於執行期證據的**實務延伸**。有用的執行期紀錄會記下提議的工具和引數、驗證結果、實際的呼叫和結果、重試、核准決定，以及最終狀態。這有助於除錯和評估，也讓未經授權或重複的動作看得見。寫入類工具逾時要特別小心：重試之前，先檢查第一次呼叫是否已經改變狀態。[持久化執行與重試](durable-execution-and-retries.md#activities-history-and-replay)針對這種情況，說明了冪等寫入和穩定的去重鍵。對於高風險的動作，預覽和人類核准可以是預期執行紀錄的一部分。這些防護措施是設計上的選擇，不是基準測試提供的保證。

在[警示調查實務筆記](../field-notes/alert-investigation.md)中，目前是在分析看起來不對時，由人審查推理和工具呼叫。把有效的回饋轉成評估案例，用來檢查證據、參數和最終分析，是規劃中的工作，尚未實作。

[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md)描述了一條寫程式管線：編排者會自行重新執行建置、測試和變異檢查，而不是接受子代理人回報的數字；而且只有在確認過使用 mock 的相依項目和收集到的測試數量之後，才能把測試回報為通過。這是貢獻者的經驗，不是課程範例。

[OCR 到 ERP 實務筆記](../field-notes/ocr-to-erp-validation-gates.md)回報，在其批次中，記錄到最頻繁的排除檢查，是在寫入之前查詢某個信用狀號碼是否已存在於 ERP 資料表；另外，有個欄位在同一份 PDF 的不同次執行之間格式會變，作者的處理方式是把它移出檢查，而不是重試。這是貢獻者的經驗，不是基準測試結果。

還有更多實務筆記應用了這些層級：

- [測試非確定性代理人的筆記](../field-notes/testing-non-deterministic-agents.md#part-2-revisiting-it-through-the-four-level-framework--what-we-did-and-what-each-level-actually-signals)把測試套件對應到全部四個層級。作者在「呼叫」和「執行紀錄」層級做得最扎實，並以平均通過率關卡搭配重複執行；「結果」層級最弱，因為沒有任何檢查拿最終系統狀態與目標比對。它的大多數指標是與門檻比較的彙總分數，「不是逐項的保證」。
- [修正錯誤的代理人](../field-notes/bug-fixing-agent.md#what-i-learned)把檔案 diff 檢查視為執行紀錄層級的評估，把部署檢查視為結果層級的評估：「兩者都能抓到只看最終答案的檢查會漏掉的失敗。」
- [影片成品實務筆記](../field-notes/agent-video-artifact-validation.md#failure-2-the-expected-cuts-passed-but-the-serialized-timeline-disagreed)描述了一項檢查：它核准了預定的剪輯，儲存的剪輯專案播放的卻是不同素材。實際播放才顯露問題；檢視產出的專案檔，而不是預期的選取清單，才找到原因。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#measured-production-impact)回報了變更前後的工具偽陽性率，也就是非預期的、會改變狀態的呼叫。作者指出，這兩個數字來自不同的群體，不是配對比較。
- [狀態不明的派工逾時實務筆記](../field-notes/ambiguous-agent-dispatch-timeout.md#course-connections)把呼叫者看到的逾時放在其中一道邊界，把兩個代理人工作階段的紀錄放在執行紀錄層級，並把外部結果列為仍未查證：「只憑助理最後的說法，就會漏掉重複執行。」
- [遮蔽實務筆記](../field-notes/redaction-rules-and-downstream-extraction.md#course-connections)借用呼叫、執行紀錄和結果的區分，套用到有兩條偵測路徑的文件管線：「偵測器的回應有助於解釋決定，算繪後的文件則顯示實際上隱藏了什麼。」作者的合成失敗表，把「偵測器選到了允許保留的地址」和「選取正確，但算繪出的遮罩仍蓋住了它」分開，並把必要欄位的擷取視為獨立的結果檢查。

## 檢查你的理解

代理人以有效的 JSON 呼叫了真實存在的工具，並回傳看起來正確的摘要，卻用錯了帳號 ID。哪些評估層級能抓到這個錯誤？為什麼只檢查最終答案可能會漏掉它？
