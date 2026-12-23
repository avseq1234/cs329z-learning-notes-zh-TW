# 代理人 harness 設計

**課程來源：** [第 5 講：開源代理人 harness](../lectures/05-frameworks-and-orchestration.md#part-4-open-source-agent-harnesses-pdf-pages-78-89) | [PDF 第 80-89 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)

## 核心問題

如果兩個代理人使用同一個模型，為什麼可能採取不同動作，或得到不同結果？

<a id="what-the-harness-decides"></a>

## harness 決定什麼

harness（代理人執行框架）是圍繞模型「觀察、行動」迴圈的軟體。課堂特別指出工具、記憶、上下文管理和執行方面的選擇（[PDF 第 80-81 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=80)）。比較不同 harness 時，可以問：

| 設計選擇 | 對代理人有什麼影響？ |
| --- | --- |
| **工具介面** | 它可以請求哪些動作，以及如何描述這些動作。 |
| **歷史與上下文** | 哪些先前的訊息、事件、檔案或記憶會送進下一次模型呼叫。 |
| **執行環境** | 命令是共用持續存在的 session，還是各自獨立執行。 |
| **控制與停止** | 迴圈何時繼續、結束、逾時或要求核准。 |
| **權限** | 在主機的政策下，哪些請求的動作實際上可以執行。 |

課堂的 Mini SWE-Agent、OpenHands、Pi Agent 和 OpenClaw 例子，在這些面向上做了不同選擇（[PDF 第 82-85 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=82)）。這些例子是課堂當時的快照，不是目前的功能排名。[Terminal-Bench 2 圖表（PDF 第 86 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=86)顯示，即使模型相同，不同 harness 的成功率和成本也可能不同。這項結果只適用於特定任務和設定；選擇 harness 之前，請用自己的工作負載比較。

[第 10 講的共同詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)區分了代理人 harness 和評估 harness：前者是「讓模型能以代理人方式行動的系統」，後者是「從頭到尾執行評估的基礎設施」（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。本頁談的是代理人 harness。

[第 13 講的評估協定](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task)問的是：代理人 harness 是固定的，還是可以自備？允許使用哪些工具？能不能連上網際網路（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）？課堂的檢查清單則問：評估是否使用基準測試的 harness，以及模型快照和 harness 版本是否「固定並記錄」（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)）。固定 harness 和自備 harness 的比較各自回答什麼不同的問題，請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md#state-which-system-is-being-compared)。

harness 設計和[工作流程與代理人](workflows-vs-agents.md)互補：後者問*誰選擇下一步*，harness 則決定有哪些選擇和觀察，以及它們如何執行。它也和[上下文工程](context-engineering.md)與[工具執行邊界](tool-interfaces-and-execution-boundaries.md)有交集。

[第 18 講的 SWE-agent 案例](agent-computer-interfaces-for-coding.md)更仔細地檢視 harness 裡的代理人與電腦介面，說明代理人的搜尋結果、檔案檢視和編輯回饋如何改變，以及研究者如何測試這些改變的效果。

## 讓團隊跨 session 持續工作

[第 8 講的工程 swarm](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm)把 harness 設計延伸到多個工作者（[PDF 第 85-89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)）。由程式控制的迴圈維持執行，代理人則自行選擇工作。透過 Git 同步的任務認領傳達歸屬；各自的 clone 提供編輯空間；README 和進度檔把知識帶進後續的 session。

投影片的經驗強調強而有力的迴歸測試、可拆開的工作、精簡的錯誤摘要、可搜尋的日誌和快速的測試子集。只有在代理人能辨識進度時，持續執行才有用。單靠重新啟動的迴圈，無法決定哪些工作有價值，或專案何時完成。

**實務延伸：** 為長時間執行加上明確的上限和上報途徑。把快速的測試子集當成反覆改進時的回饋，在接受整合後的變更之前，再做更廣的檢查。針對團隊的邊界，請見[共用狀態與任務歸屬](shared-state-and-task-ownership.md)和[工作區隔離與整合](workspace-isolation-and-integration.md)。

## 訓練可能教會模型特定 harness 的習慣

[第 11 講：harness 過度擬合](../lectures/11-what-data-do-agents-need.md#harness-overfitting-learning-the-interface-along-with-the-skill)說明，為什麼執行紀錄教給模型的不只是解決任務的能力（[PDF 第 69-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=69)）。動作格式、工具名稱、觀察的慣例和完成訊號，會和有用的決策一起出現。如果模型受訓輸出帶標籤的命令區塊，部署到預期結構化函式呼叫的 harness 時，可能仍重複原來的格式；即使想執行的命令合理，也會無法執行。

課堂建議混合來自多種 harness 的 rollout、在訓練前把執行紀錄標準化，或讓訓練和部署介面一致。這些做法處理的是介面不相符，都不保證能轉移到每種新設定。請把模型和預定使用的 harness 一起評估，並區分任務能力與動作介面的相容性。請見[代理人軌跡](agent-trajectories-and-loss-masking.md)和[資料來源紀錄](synthetic-demonstrations-and-data-provenance.md)。

## 與實務的連結

在[告警調查實務筆記](../field-notes/alert-investigation.md)中，程式碼選擇符合的 skill，並把已知參數往後傳；驗證器檢查提議的值，由人核准會改變系統的動作。這些外圍規則塑造了模型的行為，卻沒有改變模型本身。該實務筆記描述的是真實系統，不是課堂投影片的案例研究。

[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md)展示了多代理人寫程式管線中的 harness 選擇：依角色設定寫入路徑、為工具呼叫設置斷路器、讓平行代理人處理互不重疊的檔案集合，以及只有負責編排的執行緒才能提交 commit。這些就是上表中的權限和停止決定，寫在檔案裡，而不是放在模型裡。

更多實務筆記展示了這些設計選擇的實際應用：

- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#timeout-scope-and-cancellation)為每則訊息分類意圖，再選擇旗艦模型可用的工具；逾時會改變這組工具介面。如果第二階段分類器超過 1.0 秒，路由器會指定 `CHAT`，「移除所有工具（`[]`），讓旗艦模型以對話方式回答」。作者稱這個逾時是「預先分類階段的有界取消門檻，而不是嚴格的即時保證」。
- [CLI 設定實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述一個網頁應用程式，它的模型呼叫在本地開發時會透過 Claude Code CLI 執行。提示詞由應用程式撰寫，但 CLI 做了上表中的歷史與上下文決定：它把作者的個人設定載入每次呼叫。作者的解讀是：「CLI 扮演了應用程式沒有設計過的 harness，而它的預設值是為互動使用而設的。」
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#approach-and-evidence)在 harness 中設定了兩項控制與停止上限：代理人要在 30 分鐘內修改程式碼，「以免消耗過多 token」；另外由一個輕量的審查代理人檢查修正，最多兩輪。先前曾使用詳盡的程式碼審查 skill，但它「占用了 30 分鐘預算中的太多時間」，所以作者簡化了審查者。作者想知道，如何判斷這個取捨是否值得。
- [hook 與 skill 的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#the-host-that-could-not-ask)在 Claude Code 和 Codex 上安裝同樣的 hook 檔案，`PreToolUse` hook 會在兩種主機的權限層加上規則。截至 0.166.0 版，Codex 不支援 hook 的「ask」決定，所以在那裡回傳「ask」的 hook 會讓命令繼續執行。作者的替代做法是阻擋命令，並告訴模型在聊天中詢問使用者：「hook 仍然保證模型會被中斷並收到通知；但不再保證使用者會被徵詢。」

## 檢查你的理解

代理人一再重複同一個不成功的命令。哪些 harness 選擇能幫你檢視並停止這個迴圈？為什麼只更換模型，會讓某些原因完全沒有處理到？
