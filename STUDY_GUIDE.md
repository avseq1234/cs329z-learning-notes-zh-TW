# 學習指南

這份指南建議你接下來讀什麼。有兩種切入方式：

- **[依序學習一個主題](#learn-a-topic-in-order)。** 三條簡短的閱讀路線從基礎開始，每次建立一個概念。
- **[回答特定問題](#answer-a-specific-question)。** 十條路徑從打造代理人時可能遇到的問題出發，再比較真實案例。

一次讀一個步驟，已經懂的可以跳過，發現不足再回來。表格中的時間是閱讀加上回答問題的粗略估計，只供規劃參考，沒有固定時程。

這些順序由本 wiki 的編輯挑選，不是課程的官方順序。實務筆記是貢獻者自己的經驗，每篇都會說明它顯示了什麼、沒有顯示什麼。如果要依課程順序找每一講的導讀，請使用[索引](INDEX.md#lectures)。如果要搭配 AI 助理學習，請使用 [AI 學習指南](LEARN_WITH_AGENT.md)。

<a id="learn-a-topic-in-order"></a>

## 依序學習一個主題

| 目標 | 路線 | 時間 |
| --- | --- | --- |
| 了解模型、迴圈、工具與控制流如何組合在一起 | [理解代理人如何運作](#understand-how-agents-work) | 約 1.5 小時 |
| 檢查結果、從失敗中恢復，並限制代理人能做的事 | [讓代理人更可靠](#make-an-agent-more-reliable) | 約 1 小時 |
| 了解檢索、上下文與記憶如何決定代理人知道什麼 | [管理代理人知道的內容](#manage-what-an-agent-knows) | 約 2 小時 |

<a id="understand-how-agents-work"></a>

### 理解代理人如何運作

**適合從這裡開始的情況：** 你想在選擇框架之前先了解基礎。知道什麼是 API 會有幫助，不需要打造過代理人。

![建議閱讀順序：模型基礎、代理人迴圈、工具呼叫與控制流。](resources/learning-roadmap-foundations.svg)

1. **從模型開始。** 閱讀[第 2 講：什麼是語言模型？](lectures/02-llms-for-builders.md#part-1-what-are-language-models-slides-6-23)模型會為每個可能的下一個 token 給出機率。還需要什麼，才能從中選出一個並產生文字？先做完該部分的學習檢核再往下走。架構與訓練的章節可以晚點再讀。
2. **追蹤一次迴圈。** 閱讀[第 1 講：代理人迴圈](lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與 [ReAct 和 CoT 的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)。什麼樣的新觀察可能改變下一個動作？想觀察真正的迴圈，請執行[你的第一個代理人迴圈](examples/first-agent/README.md)。[腳本化示範](examples/react-trace/README.md)則在不使用模型的情況下展示同樣的步驟。
3. **找出呼叫在哪裡執行。** 閱讀[第 4 講：工具呼叫時發生了什麼？](lectures/04-tool-use.md#what-happens-in-a-tool-call)與[工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md)。模型提議一個呼叫。由誰執行，又有誰可以拒絕？
4. **找出由誰決定。** 閱讀[第 5 講：控制流在哪裡？](lectures/05-frameworks-and-orchestration.md#where-does-control-flow-live)與[工作流程與代理人](concepts/workflows-vs-agents.md)。接著閱讀[在正式環境的客服中選擇固定工作流程](field-notes/choosing-fixed-workflow-over-plan-first-agent.md)。貢獻者先部署了 ReAct 代理人，後來改用固定工作流程；也曾考慮先規劃再執行的設計，但從未實作。提示詞與上下文同時也有變動，因此結果無法單獨顯示控制流的影響。

**你應該能夠：** 追蹤一次迴圈、區分「提議呼叫」與「執行呼叫」，並說出每個決策是由程式碼還是模型做出。框架的名稱不會告訴你由誰決定。

**下一步：** 想做實務比較，請試試[由工作流程還是模型決定](#workflow-or-model-decision)。想了解可能出什麼錯，請接著走可靠性路線。

<a id="make-an-agent-more-reliable"></a>

### 讓代理人更可靠

**適合從這裡開始的情況：** 你已經能追蹤代理人由模型呼叫與工具呼叫構成的迴圈。如果還不行，請從[第一條路線](#understand-how-agents-work)開始。做練習時，想像中的工作流程就夠用了。

![建議閱讀順序：結果檢查、產物證據、恢復、執行政策與監督。](resources/learning-roadmap-reliability.svg)

1. **不依賴代理人的回報來定義成功。** 閱讀[第 13 講：任務制定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification)與[評分器設計與證據](concepts/grader-design-and-evidence.md)。對每項需求來說，哪個檔案、狀態或其他結果能證明它已經達成？
2. **檢視一個失準的成功訊號。** 閱讀[影片產物驗證](field-notes/agent-video-artifact-validation.md)。計畫寫了什麼、存下了什麼、播放出來的又是什麼？這是一個人遇到的事件，並未衡量這種問題有多常發生。
3. **恢復時不要重複產生副作用。** 閱讀[第 5 講：重試與等待](lectures/05-frameworks-and-orchestration.md#retries-and-waits-solve-different-failures)與[持久化執行與重試](concepts/durable-execution-and-retries.md)。你要如何區分「操作失敗」與「操作已完成但回應遺失」？
4. **限制代理人能做與能分享的內容。** 閱讀[第 17 講：威脅建模](lectures/17-safety-and-risks.md#threat-modeling-four-questions-before-choosing-an-evaluation)與[控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md)。再與[程式開發代理人的最小權限](field-notes/least-privilege-for-a-coding-agent.md)比較：指示、命令模式檢查與移除憑證，各自限制了什麼？筆記中的事件都是意外，因此無法顯示這套設定能否抵擋蓄意攻擊。
5. **把偵測與行動連結起來。** 閱讀[執行階段監控與監督](concepts/runtime-monitoring-and-oversight.md)。如果偵測器或人員標記出問題，系統能不能在動作發生之前停下來？缺少決策所需的證據時，應該怎麼辦？

**你應該能夠：** 說明結果檢查、恢復規則與權限檢查各自能顯示什麼、漏掉什麼，以及系統的哪個部分負責停止或暫停動作。完成這條路線，並不代表代理人已經可以上線到正式環境。

**下一步：** 依照你發現的缺口，選擇[呼叫成功但結果錯誤](#successful-calls-and-wrong-outcomes)、[工具失敗與恢復](#tool-failure-and-recovery)或[執行前核准](#approval-before-execution)。

<a id="manage-what-an-agent-knows"></a>

### 管理代理人知道的內容

**適合從這裡開始的情況：** 你能分辨哪些內容在模型目前的輸入中，哪些存放在外部工具與儲存空間。想了解迴圈本身，請從[第一條路線](#understand-how-agents-work)開始。

![建議閱讀順序：檢索、上下文選擇、記憶載入、載入證據與適當使用。](resources/learning-roadmap-information.svg)

1. **把找到證據與使用證據分開。** 閱讀[第 3 講：為什麼需要 RAG，以及管線如何運作](lectures/03-rag-and-agents.md#part-1-why-rag-and-how-the-pipeline-works-slides-9-22)，搭配[檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md)。把重點放在管線概覽與失敗診斷：來源是否存在、是否被檢索到、是否支持答案？訓練的數學可以等需要時再讀。
2. **檢查哪些內容送進下一次模型呼叫。** 閱讀[第 6 講：上下文管理](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)與[上下文工程](concepts/context-engineering.md)。修剪或摘要上下文時，哪些指示與證據必須保留？光是 token 變少，並不會讓上下文變得更好。
3. **區分儲存與可用的記憶。** 閱讀[第 7 講：代理人為什麼需要記憶](lectures/07-agent-memory-architectures.md#part-1-why-agents-need-memory-pdf-pages-8-13)與[儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md)。已儲存的事實要出現在後續提示詞中，中間必須發生什麼事？
4. **跟著一次真實的調查走。** 閱讀[個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)。作者對「載入了什麼」下的結論有哪些證據支持？檔案讀取次數為什麼需要更正？這是一套特定設定，並未衡量所有記憶系統。
5. **思考資訊是否應該使用。** 閱讀[個人記憶的適當使用](concepts/appropriate-use-of-personal-memory.md)。記住的事實即使送到了模型，也可能已經過時、出於猜測、不相關，或屬於隱私。

**你應該能夠：** 分辨來源缺失、檢索失敗、上下文缺失，以及證據不支持的結論，並說出什麼證據能顯示發生的是哪一種。

**下一步：** 選擇[診斷缺失的證據](#diagnosing-missing-evidence)、[選擇性上下文](#selective-context)或[上下文與記憶](#context-and-memory)。想看檢索的原始碼研究，[RAGFlow 實務筆記](field-notes/ragflow-hybrid-retrieval.md)追蹤了篩選與排序；它並未衡量實際部署的品質。

<a id="answer-a-specific-question"></a>

## 回答特定問題

選擇最接近你的問題。每條路徑都會指出要留意的區別、連到課堂或概念頁，並依閱讀順序列出兩到三個案例。先讀概念與第一個案例；等你能說出第一個案例顯示了什麼、留下什麼未解之後，再打開下一個。每條路徑最後都有**動手應用**，讓你在自己的系統或想像的系統上練習。

不同案例支持的結論類型不同：第一手敘述、原始碼研究與小型實驗，各自能顯示不同的事。每個案例都保留貢獻者的署名，並說明自身限制。案例的選擇不代表對貢獻者的排名。想瀏覽所有實務筆記，請使用[完整目錄](INDEX.md#field-notes)。

| 你的問題 | 路徑 | 時間 |
| --- | --- | --- |
| 代理人怎麼知道何時該停止？ | [停止與完成](#stopping-and-completion) | 約 45 分鐘 |
| 如何要求影響重大的動作須經人工核准？ | [執行前核准](#approval-before-execution) | 約 45 分鐘 |
| 工具一直失敗：該重試、停止還是回報？ | [工具失敗與恢復](#tool-failure-and-recovery) | 約 45 分鐘 |
| 代理人何時該停止自主行動，把決定交還給人？ | [把控制權交還給人](#returning-control-to-a-person) | 約 1.5 小時 |
| 何時該由程式碼固定工作流程，何時該由模型選擇？ | [由工作流程還是模型決定](#workflow-or-model-decision) | 約 1 小時 |
| 規則寫在 skill 裡，代理人為什麼沒有遵守？ | [Skill 的載入與強制執行](#skill-loading-and-enforcement) | 約 1.5 小時 |
| 工具呼叫成功了，結果為什麼還是錯的？ | [呼叫成功但結果錯誤](#successful-calls-and-wrong-outcomes) | 約 1 小時 |
| 代理人找不到資料：是哪一層失敗了？ | [診斷缺失的證據](#diagnosing-missing-evidence) | 約 1.5 小時 |
| 如何提供足夠的上下文，又不必載入整個 repo？ | [選擇性上下文](#selective-context) | 約 45 分鐘 |
| 我修改提示詞或 skill 之後，行為真的改善了嗎？ | [檢查改進是否有效](#checking-an-improvement) | 約 45 分鐘 |

<a id="stopping-and-completion"></a>

### 停止與完成

**要區分的是：** 模型回合結束、任務符合驗收條件，以及因預算或迭代上限而結束嘗試。控制邊界請參考[代理人 harness 設計](concepts/agent-harness-design.md)。這些案例談的是任務層級的停止，不是特定供應商 API 迴圈的參考資料。

1. [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)：一項固定版本的原始碼研究，把「由模型判斷是否足夠」與「由程式碼強制執行的迴圈上限」分開。達到上限時，可能在證據仍有缺漏的情況下就產生最終答案。
2. [影片產物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs)：一起第一手事件，檢查的是存下的產物與實際播放結果，而不是把計畫或成功的呼叫當作完成。
3. [失效關閉的記憶批評者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)：一起事件與一項小型實驗說明，以預設核准來結束評估迴圈為什麼不安全。其中建議的重試／升級處理政策，並不是經過衡量的恢復實作。

**動手應用：** 為「已驗證完成」、「預算用盡」與「驗證受阻」分別定義不同的結果。什麼證據能確立完成？想做更長的比較，請看[檢查與結果](#checks-and-outcomes)。

<a id="approval-before-execution"></a>

### 執行前核准

**要區分的是：** 模型提議的動作、有效的參數值，以及經過授權的操作。從[結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)開始。

1. [有界的警報調查](field-notes/alert-investigation.md#approach-and-evidence)：已部署的工作流程會驗證提議的值、暫停等待人工核准，之後才執行程式化的執行節點。參數有效，並不能證明建議是恰當的。
2. [程式開發代理人的最小權限](field-notes/least-privilege-for-a-coding-agent.md#lessons-and-trade-offs)：以第一手事件對照指示、命令模式檢查與移除憑證。針對某一種命令形式設置的關卡，無法涵蓋通往同一動作的所有路徑。

**動手應用：** 假設退款超過某個門檻就需要主管核准，請指出程式碼在執行前會在哪裡檢查金額、核准者的權限，以及核准對象是否就是所提議的那個動作。列出其他也必須強制執行同一規則的執行路徑。這是一項遷移應用練習，兩篇筆記都沒有實作退款系統。接著可以看[控制與權限](#control-and-authority)。

<a id="tool-failure-and-recovery"></a>

### 工具失敗與恢復

**要區分的是：** 正當的空結果、拒絕存取、暫時性失敗，以及執行狀態不明的操作。恢復語意請參考[持久化執行與重試](concepts/durable-execution-and-retries.md)。

1. [無聲的資訊補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors)：一起第一手的權限事件回傳了成功，卻沒有資料。介面隱藏了錯誤，代理人因此無法正確恢復。
2. [語意不明的派送逾時](field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)：一起重建的事件證實了重複執行，但重試在其中的因果角色仍是假設。筆記提議的恢復方式，是在重試之前先核對操作識別與持久化狀態；單憑逾時，並不能證明什麼都沒有執行。
3. [失效關閉的記憶批評者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)：無法使用的評估者輸出需要有自己的狀態，而不是捏造一個通過的判定。

**動手應用：** 針對每一類錯誤，明定工具必須回報什麼、重試是否有幫助，以及恢復何時結束。對於有副作用的操作，說明你會如何避免重複執行。這些案例並未提供通用的錯誤分類法，也沒有經過測試的「失敗三次」門檻。

<a id="returning-control-to-a-person"></a>

### 把控制權交還給人

**要區分的是：** 核准一個已經提議的動作，與系統無法證明下一步可靠的情況。從[代理人 harness 設計](concepts/agent-harness-design.md)開始；這個問題除了客服，也適用於程式開發、維運與資料工作流程。

1. [有界的警報調查](field-notes/alert-investigation.md#limits-and-open-questions)：一篇第一手敘述指出，即使有值的驗證與 skill 指示，建議仍會過度自信。筆記提議測試「有證據支持的動作」或「附帶保留說明的交接」，但尚未實作。
2. [程式開發代理人的驗證關卡](field-notes/agent-pipeline-verification-gates.md)：第一手的分階段工作流程會保留未解決的問題、負責人，以及已驗證／未驗證／受阻的主張，而不是默默把缺少的決定當成已經定案。這不是對交接效果的對照評估。
3. [審查與修正迴圈的停止條件](field-notes/review-fix-loop-stop-condition.md#each-stop-ended-with-my-decision)：關於代理人審查迴圈的第一手敘述。依照後來的進度規則，只要有一輪的阻擋性問題數量沒有下降，就要先檢驗前提並提出新計畫，才能進行下一次修正；連續兩輪如此，或第 5 輪仍有阻擋性問題，就停止該項工作，由貢獻者決定下一步。上限結束了迴圈，但並未證明工作已經完成。這些規則是在事件發生後修改的，沒有經過對照比較。

**動手應用：** 定義可觀察的交還控制權理由，例如有人明確要求、出現政策未涵蓋的情況、缺少必要證據，或一再沒有進展。說明交接時要附上哪些發現、已嘗試的動作與未解決的決定。這些是有待測試的候選政策，不是案例已經確立的觸發條件；單靠模型的信心程度，無法填補案例中的證據缺口。

<a id="workflow-or-model-decision"></a>

### 由工作流程還是模型決定

**要區分的是：** 由程式碼選擇允許的下一步，與由模型提供判斷供程式碼使用。從[工作流程與代理人](concepts/workflows-vs-agents.md)開始。

1. [有界的警報調查](field-notes/alert-investigation.md#approach-and-evidence)：已知的警報與 skill 對應、規定的檢查、參數處理與核准都保持程式化；模型負責解讀證據。
2. [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)：模型產生的查詢與是否足夠的判斷，會影響由程式碼定義的搜尋迴圈。這是原始碼檢視，不是與警報系統的部署比較。
3. [固定工作流程還是模型決定](field-notes/fixed-workflow-or-model-decision.md#lessons-and-trade-offs)：關於步驟如何在程式碼與模型之間移動的第一手敘述。取決於使用者意思的步驟移給了模型，寫入與其周邊的檢查則留在程式碼，而程式碼發出的提醒並沒有轉移決定權。後來的一次實驗同時移除了模型周圍十組檢查中的大部分、提高上限，並更換模型，因此無法顯示是哪一項改變起了作用。

**動手應用：** 選一個分支決策。哪些輸入與規則事先已知？哪些需要判斷？哪些模型輸出需要驗證？使用相同的框架，並不表示決策者就相同。接著可以看[控制與權限](#control-and-authority)。

<a id="skill-loading-and-enforcement"></a>

### Skill 的載入與強制執行

**要區分的是：** skill 存在、被選中、進入上下文、受到遵守，以及其限制被強制執行。請參考[上下文工程](concepts/context-engineering.md)與[工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)。

1. [Hook 與 skill 的比較](field-notes/hooks-as-guardrails-skills-as-advice.md)：在貢獻者模擬新手的執行中，有一個 skill 沒有載入；修改兩處路由文字之後，又重新執行了一次。由主機執行的 hook 會強制執行不同的邊界，筆記也明確列出缺口與主機之間的差異。
2. [有界的警報調查](field-notes/alert-investigation.md#lessons-and-trade-offs)：即使載入了整個相符的 skill，仍不能保證正確推導參數，或套用每一項條件。把已知的值往後傳遞是一項設計上的觀察，不是經過衡量的改進。
3. [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)：貢獻者檢查預期的檔案是否真的被讀取，並更正了會誤導的計數。單有儲存或提到檔名，並不能證明內容受到使用。

**動手應用：** 選一條沒被遵守的指示，分別追蹤它的選取、載入、解讀與強制執行。什麼觀察能定位失敗所在？接著可以看[上下文與記憶](#context-and-memory)。

<a id="successful-calls-and-wrong-outcomes"></a>

### 呼叫成功但結果錯誤

**要區分的是：** 成功的工具回應、預期的狀態變更，以及最終結果的驗收。請參考[評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)。

1. [影片產物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs)：核准的剪輯計畫、存下的時間軸與播放的影片，需要不同的檢查。
2. [無聲的資訊補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#lessons-and-trade-offs)：某條管線持續產出修正草稿，但負責補充上下文的步驟其實無法存取所需的日誌，而且沒有任何提示。
3. [代理人撰寫的標準答案](field-notes/agent-written-answer-keys.md#testing-one-proposed-fix)：一項小型的自建實驗顯示，只看輸出的評分器會接受未經修改的重構練習；額外的檢查涵蓋了不同的需求，但並未證明普遍正確。

**動手應用：** 指出一個你目前的成功訊號可能誤判為通過的結果。什麼樣的獨立回讀，或針對特定需求的檢查，能讓它現形？接著可以看[檢查與結果](#checks-and-outcomes)。

<a id="diagnosing-missing-evidence"></a>

### 診斷缺失的證據

**要區分的是：** 來源資料不存在、資料無法讀取、候選缺漏、排序不佳，以及證據從未送到模型。從[檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md)開始。

1. [無聲的資訊補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors)：實際上是存取失敗，看起來卻像沒有符合的結果；改變查詢路徑之後，才暴露出權限錯誤。
2. [RAGFlow 檢索](field-notes/ragflow-hybrid-retrieval.md)：一項固定版本的原始碼研究，獨立於答案生成之外，追蹤篩選、候選檢索、排序與檢索測試設定。它沒有回報已部署系統的品質實驗。
3. [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md)：即使儲存的內容存在，也可能沒有載入；關於讀取與上下文注入的證據也有自身的限制。

**動手應用：** 選擇你能測試的最早邊界，並為它準備一個已知答案的探測。什麼結果能讓你有理由往下一層調查，而不是重複同樣的搜尋？接著可以看[檢索與停止](#retrieval-and-stopping)。

<a id="selective-context"></a>

### 選擇性上下文

**要區分的是：** 找到相關內容、在適當的時機載入，以及確認必要證據在篩選後仍然保留。從[上下文工程](concepts/context-engineering.md)開始。

1. [OpenWrt 目錄選擇](field-notes/openwrt-directory-selection.md#approach-and-evidence)：一個第一手的除錯案例，利用目錄範圍指示與摘要來縮小調查範圍；它沒有回報 token 或準確率的對照比較，而且靜態排除規則可能會漏掉另一項任務的相關內容。
2. [Skill 分層](field-notes/skill-layering.md#after-each-layer-has-a-separate-responsibility)：一項文件結構比較，把入口、階段與方法分開。它提議選擇性載入，但沒有衡量代理人實際讀取的情況或任務品質。
3. [繼承的 CLI 設定](field-notes/cli-calls-inherit-user-config.md#lessons-and-trade-offs)：一次第一手調查發現，主機加入了個人上下文，而應用程式的提示詞日誌中看不到。只檢查你刻意選擇的上下文，可能會漏掉模型實際收到的內容。

**動手應用：** 定義最小的入口上下文、需要載入更多內容的訊號，以及確認篩選沒有藏住必要證據的檢查。不要認為檔案更多或 token 更少本身就能證明上下文更好。接著可以看[上下文與記憶](#context-and-memory)。

<a id="checking-an-improvement"></a>

### 檢查改進是否有效

**要區分的是：** 指示的改變、衡量方式的改變，以及在可比較任務上行為的改善。請參考[以回饋為依據的修訂](concepts/feedback-grounded-revision.md)。

1. [植入缺陷的審查測試](field-notes/code-review-rules-planted-defects.md#lessons-and-trade-offs)：一項小型測試樣本的比較，把審查發現的分流與重複發現的減少，和尚未證實的召回率提升區分開來。
2. [擷取分數與變動的標準答案](field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs)：審查不公開的參考表後發現，預期值混雜了來源事實、業務預設值與外部紀錄。看似模型的錯誤，需要的可能是修正標籤或釐清任務。
3. [Tax AI 的改進迴圈](field-notes/tax-ai-feedback-driven-improvement.md)：一個已公開發表的工程案例，把從業人員的更正，與經過審查的發現、候選變更和評估串連起來。這是外部的敘述，並未重現其回報的成果。

**動手應用：** 保留一個失敗案例、定義預期行為，並以相同的任務與評分政策比較改動，同時搭配回歸案例或保留案例。回報哪些有改善、哪些仍未測試。接著可以看[回饋與改進](#feedback-and-improvement)。

## 延伸比較

以下較長的順序可以選讀。處理完一個聚焦的問題之後，可以用它們做更廣的比較。

| 學習重點 | 順序 | 時間 |
| --- | --- | --- |
| 呼叫、檢查與實際的任務成功 | [檢查與結果](#checks-and-outcomes) | 約 1 小時 |
| 哪些內容進入上下文、哪些受到信任 | [上下文與記憶](#context-and-memory) | 約 1.5 小時 |
| 尋找證據與搜尋迴圈的上限 | [檢索與停止](#retrieval-and-stopping) | 約 1 小時 |
| 決策者與執行邊界 | [控制與權限](#control-and-authority) | 約 5 小時 |
| 回饋、評估與發布決策 | [回饋與改進](#feedback-and-improvement) | 約 3.5 小時 |

<a id="checks-and-outcomes"></a>

### 檢查與結果

**課程起點：** [第 10 講：驗證器](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)、[第 12 講：任務驗證](lectures/12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them)與[第 13 講：任務制定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification)。利用[評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)區分呼叫、執行紀錄、結果與可重複性。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [代理人撰寫的標準答案](field-notes/agent-written-answer-keys.md#testing-one-proposed-fix) | 一個不公開的家教專案與一項小型自建實驗：只看輸出的評分接受了未經修改的重構練習；結構檢查與額外輸入則抓到了不同的錯誤提交。 | 原本的檢查缺少哪項需求？新的控制措施仍然沒有證明什麼？ |
| [影片產物驗證](field-notes/agent-video-artifact-validation.md#lessons-and-trade-offs) | 一起第一手事件，把核准的剪輯計畫、存下的時間軸與實際播放分開。 | 為什麼計畫可能是對的，產物或觀看體驗卻是錯的？ |
| [擷取分數與變動的標準答案](field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs) | 審查不公開的參考表後發現，預期值中混雜了文件事實、業務預設值與外部紀錄。 | 什麼時候該修正標籤、釐清任務或提供另一個來源，而不是改動模型？ |

**動手應用：** 從你自己的系統挑一項需求。寫下能證明它達成的證據、目前的檢查可能接受的一個不完整結果，以及一個應該失敗的對照。用假想的系統也可以。

<a id="context-and-memory"></a>

### 上下文與記憶

**課程起點：** [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)、[第 6 講：上下文管理](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)與[第 7 講：評估記憶](lectures/07-agent-memory-architectures.md#what-should-a-memory-evaluation-test)，接著讀該講的[診斷記憶失敗的實務延伸](lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)。從[儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md)開始。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [個人代理人作業系統的記憶](field-notes/personal-agent-os-memory.md) | 一次第一手調查發現，預期的自動載入並沒有發生；筆記也說明了讀取次數的限制與更正。 | 什麼能顯示內容已送達模型？檔案讀取次數為什麼可能漏掉注入的內容？ |
| [繼承的 CLI 設定](field-notes/cli-calls-inherit-user-config.md#lessons-and-trade-offs) | 在這個不公開的開發設定中，CLI 加入了個人設定，而應用程式自己的提示詞日誌並未顯示。 | 即使應用程式的提示詞很小，哪些不需要的上下文仍可能透過主機進來？ |
| [核准記憶更正](field-notes/inferred-attribution-in-durable-memory.md#lessons-and-trade-offs) | 一起第一手的更正事件：授權整批變更，並未驗證推斷出來的行為者；結構性關卡也無法確立語意上的正確性。 | 上下文送達之後，哪些主張是觀察、哪些是推斷、哪些是逐一驗證過的更正？ |

**動手應用：** 追蹤一項事實從來源經過儲存、載入到解讀的過程。標出你在每個邊界能觀察到什麼，以及你所知的範圍到哪裡為止。不要只憑已儲存或提到檔案，就推論內容受到使用。

<a id="retrieval-and-stopping"></a>

### 檢索與停止

**課程起點：** [第 3 講：檢索、排序與衡量](lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54)。請參考[檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md)與[代理人式檢索與停止](concepts/agentic-retrieval-and-stopping.md)。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [RAGFlow 檢索](field-notes/ragflow-hybrid-retrieval.md) | 一項固定版本的原始碼研究，不是部署實驗：把篩選、候選檢索、排序與檢索測試設定，和生成分開檢視。 | 需要的文件區塊可能在哪裡消失？哪些設定真的會送達已部署的流程？ |
| [Gemini LangGraph 研究迴圈](field-notes/gemini-langgraph-research-agent.md#what-the-code-does) | 另一項固定版本的原始碼研究：模型的判斷會影響由程式碼定義、設有硬性上限的搜尋迴圈；其中提議的品質測試並不是衡量結果。 | 達到迴圈上限，能確立證據已經足夠嗎？最終答案應該揭露什麼？ |
| [無聲的資訊補充失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md#the-turning-point-a-path-that-reports-errors) | 一起第一手的權限事件，讓無法存取的日誌看起來像普通的空結果。 | 在調校檢索或要求模型再次搜尋之前，你要如何區分「沒有證據」與「無法讀取」？ |

**動手應用：** 針對一個缺失的答案，選擇要檢查的第一個邊界：來源是否存在／能否存取、索引、候選檢索、排序、解讀或停止。說明什麼觀察會讓你轉往下一個邊界。

<a id="control-and-authority"></a>

### 控制與權限

**課程起點：** [第 1 講：複合系統](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control)、[第 4 講：工具使用](lectures/04-tool-use.md)與[第 8 講：多代理人系統](lectures/08-multi-agent-systems.md)。從[工作流程與代理人](concepts/workflows-vs-agents.md)和[結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)開始。

若要從資安角度了解，請繼續閱讀[第 17 講：從設計著手防禦](lectures/17-safety-and-risks.md#part-5-defense-by-design-pdf-pages-50-62)與[控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md)。利用[執行階段監控與監督](concepts/runtime-monitoring-and-oversight.md)思考審查者能觀察與停止什麼。以下案例說明執行與審查的邊界，並不能證明能抵抗課堂中的注入或共謀攻擊。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [有界的警報調查](field-notes/alert-investigation.md) | 第一手實務：程式碼負責已知的路由與值，模型解讀證據，系統變更需要人工核准。它的「回饋到評估」迴圈仍在規劃中。 | 哪些決策是固定的、哪些需要判斷？參數驗證器沒有確立什麼？ |
| [Hook 與 skill 的比較](field-notes/hooks-as-guardrails-skills-as-advice.md#lessons-and-trade-offs) | 貢獻者的 plugin 測試把模型載入的建議與主機執行的關卡區分開來；新手情境是模擬的，各主機的能力也不同。 | 規則的哪個部分是強制執行、哪個部分只是放進上下文、哪個部分留給人工核准？ |
| [程式開發代理人的驗證關卡](field-notes/agent-pipeline-verification-gates.md) | 分階段管線、重新驗證，以及分開記錄已驗證／未驗證狀態的第一手經驗；沒有對關卡效果做對照比較。 | 誰產生產物、誰檢查？驗證無法完成時會怎麼樣？ |

**動手應用：** 選一個影響重大的動作，標出它經過提議、值的驗證、授權、執行與回讀的過程，並寫出每個步驟的決策者。缺少的哪一項控制，無法靠再加一條 skill 指示來補上？

<details>
<summary>試做報告分享練習</summary>

一個代理人查詢內部資料、草擬報告，並提議以電子郵件寄出。地址格式正確。系統在寄出之前還應該檢查什麼？

![代理人提議一份報告與一位收件人。政策檢查會評估受信任的身分、資料範圍與收件人權限。允許則寄出，拒絕則阻擋，暫停則等待缺少的授權得到解決。](resources/policy-before-send.svg)

1. 閱讀[第 17 講的隱私討論](lectures/17-safety-and-risks.md#privacy-leakage-access-does-not-establish-permission-to-share)，了解讀取資料與分享資料的區別。
2. 決定程式化檢查需要知道已驗證身分的使用者、報告資料與收件人的哪些資訊。找出每一條需要套用這項檢查的寄送路徑。
3. 用三種情境測試你的設計：有效但未經授權的地址、合併了不同分享限制資料的報告，以及無法取得政策資訊。決定何時該暫停，以及誰能解決缺少的授權。

這是假想的練習。

</details>

<a id="feedback-and-improvement"></a>

### 回饋與改進

**課程起點：** [第 9 講：最佳化](lectures/09-optimization.md)與[第 12 講：資料品質](lectures/12-data-selection-and-quality.md)。請參考[以回饋為依據的修訂](concepts/feedback-grounded-revision.md)與[代理人驅動的最佳化迴圈](concepts/agent-driven-optimization-loops.md)。

| 依此順序閱讀 | 要檢視什麼 | 繼續之前要回答的問題 |
| --- | --- | --- |
| [Tax AI 的改進迴圈](field-notes/tax-ai-feedback-driven-improvement.md) | 一個已公開發表的工程案例研究，不是對內部實作的稽核：從業人員的更正會變成經過審查的發現，以及經過評估的候選變更。 | 什麼條件能讓一項更正成為正當的工程任務？誰保有評估與發布的權限？ |
| [植入缺陷的審查測試](field-notes/code-review-rules-planted-defects.md#lessons-and-trade-offs) | 一項不公開的小型測試樣本比較，發現審查發現的分流與重複情況有所改變，但沒有顯示 bug 召回率變好。 | 哪個指標改善了？要支持另一項主張，還需要哪些範例？ |
| [失效關閉的記憶批評者](field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs) | 一起第一手事件，加上一項已公布結果、使用模擬失敗的小型本機實驗，把「批評者無法使用」與「核准」區分開來。 | 評估者失敗時，哪些事情可以繼續？失效關閉會改善評估者的判斷嗎？ |

**動手應用：** 把一次失敗變成候選評估案例。把觀察到的問題、預期行為、提議的修復，以及保留案例或回歸檢查分開。說明什麼結果能讓你有理由保留這項修復；不要把修改過的評分器給出較高分數，自動當成行為變好。

## 搭配助理使用路徑

請依照 [AI 學習指南](LEARN_WITH_AGENT.md#learn-from-a-field-note)進行。先說明你是想理解概念、做設計決策，還是除錯。一次讀一個案例，用自己的話說明它的證據顯示了什麼、沒有顯示什麼，再把你的決定與對照案例比較。等你能為一項決定提出理由，並指出仍缺少的證據時，就可以停下來；讀完每個連結頁面並不是目標。

<a id="maintaining-the-paths"></a>
<a id="keeping-the-routes-useful"></a>

<a id="maintaining-this-guide"></a>

## 維護這份指南

- 每個新頁面都要加入 [INDEX.md](INDEX.md)，它始終是完整目錄。是否把頁面加入路線或路徑，則是另外經過篩選的決定。
- 每條主題路線保持簡短的核心順序，每條問題路徑約三個案例。如果某個案例能帶來不同的失敗、限制、設計選擇或更清楚的解釋，就可以新增或替換。盡量以替換取代增加清單長度。如果是為了不同的讀者，也可以附上簡短、清楚標示為選讀的替代案例。順序改變時，要一併更新問題與**動手應用**練習。
- 只有在現有路徑都無法回應某個學習問題時，才建立新路徑。新路徑要有課程起點、兩到三個附有限制的案例，以及一項練習，再加入問題表格。停止、授權、恢復，以及把決定交還給人，即使共用案例，也要保持為各自獨立的路徑。需要更深入的閱讀時，請連到延伸比較，不要複製內容。
- 「你應該能夠」描述的是讀者能夠說明的內容，不是課程的評分要求，也不是經過驗證的評量。
- 透過連結的筆記，讓每位貢獻者的署名與每個案例的證據限制保持可見。選入哪些內容由審查者判斷；CI 只檢查新頁面是否已加入索引。Pull request 可以註明「不需要更新精選內容」（No curated update needed）並說明原因。
- 路線或入口改變時，要檢查連結，並同步更新 [README](README.md)、[AGENTS.md](AGENTS.md) 與 [AI 學習指南](LEARN_WITH_AGENT.md)。只是新增案例，則不需要這些更新。
