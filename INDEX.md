# 筆記索引

想跟著課程走，就從某一講開始；有特定問題，就瀏覽概念頁與實務筆記。相關頁面請依需要開啟，不必一次載入全部內容。投影片與課程時程的更新仍以 [CS 329Z 官方網站](https://cs329z.stanford.edu/)為準，Stanford Online 的 [CS 329Z 課程播放清單](https://www.youtube.com/playlist?list=PLPRcF5HR02_U)則收錄了課堂錄影。有錄影的課堂導讀會附上連結。

<a id="lectures"></a>

## 課堂導讀

- [第 1 講：代理式系統導論](lectures/01-introduction-to-agentic-systems.md)（20 分鐘）：代理人迴圈、ReAct、記憶、工具、複合系統與課程挑戰。
- [第 1 講延伸閱讀：代理人的歷史](lectures/01a-history-of-agents.md)（5 分鐘）：早期的代理人定義、任務協商，以及《心智社會》（Society of Mind）。
- [第 1 講延伸閱讀：反思與多代理人協調](lectures/01b-reflection-and-multi-agent-coordination.md)（10 分鐘）：第 39-43 張投影片的 Reflexion、多代理人辯論與編排者。
- [第 1 講延伸閱讀：工作流程與代理人範例](lectures/01c-workflow-and-agent-examples.md)（10 分鐘）：第 56 張投影片的 Agentless、SWE-agent 與 AlphaCode 2：由誰決定步驟，以及各篇論文回報了什麼。
- [第 1 講延伸閱讀：對抗式彈出視窗與動作驗證](lectures/01d-adversarial-popups-and-action-validation.md)（10 分鐘）：第 66 張投影片背後論文的閱讀指南與評估概念。
- [第 1 講延伸閱讀：PrivacyLens](lectures/01e-privacylens.md)（15 分鐘）：第 67 張投影片背後的論文：它如何建構隱私測試案例，以及為什麼模型被問到可不可以分享時答得正確，實際行動時卻仍會洩漏。
- [第 1 講延伸閱讀：The Mom Test、提問框架與 LLM 的諂媚行為](lectures/01f-sycophancy-and-question-framing.md)（5 分鐘）：提示詞範例、實測到的諂媚表達減少幅度，以及改變原始任務的風險。
- [第 2 講：寫給開發者的 LLM](lectures/02-llms-for-builders.md)（30 分鐘）：語言模型基礎、架構、訓練、解碼、推論與代理人。
- [第 2 講延伸閱讀：從輸入 token 到下一個 token](lectures/02a-transformer-worked-example.md)（5 分鐘）：逐步示範嵌入、注意力、下一個 token 的預測，以及 KV cache 的重複使用。
- [第 2 講延伸閱讀：LLM 推論與訓練手算演練](lectures/02b-inference-and-training-dry-run.md)（15 分鐘）：逐步示範 token 選擇、溫度、因果遮罩，以及兩輪反向傳播與權重更新。
- [第 3 講：RAG 與代理人](lectures/03-rag-and-agents.md)（30 分鐘）：RAG 管線、索引、檢索、排序、代理式搜尋與失敗模式。
- [第 3 講延伸閱讀：對檢索到的段落做邊際化](lectures/03a-rag-marginalization.md)（5 分鐘）：PDF 第 16-17 頁中，負邊際對數概似如何在沒有段落標籤的情況下訓練檢索器，以及單一提示詞的設計放棄了什麼。
- [第 3 講延伸閱讀：索引](lectures/03b-indexing.md)（5 分鐘）：文件區塊、上下文檢索、索引結構，以及 PDF 第 24-35 頁。
- [第 4 講：工具使用](lectures/04-tool-use.md)（30 分鐘）：工具的學習、選擇、介面、MCP 與評估。
- [第 4 講延伸閱讀：τ²-Bench 與雙重控制](lectures/04a-tau2-bench-dual-control.md)（5 分鐘）：使用者也會用工具時，評估問題如何改變，以及消融實驗如何把推理與協調分開。
- [第 5 講：框架與編排](lectures/05-frameworks-and-orchestration.md)（30 分鐘）：DSPy、LangGraph、harness、持久化執行、遙測與評估。
- [第 6 講：代理人設計模式與鷹架](lectures/06-agent-design-patterns-and-scaffolds.md)（30 分鐘）：工作流程與代理人的比較、推理與行動、上下文管理，以及 Pi。
- [第 7 講：代理人記憶架構](lectures/07-agent-memory-architectures.md)（65 分鐘）：記憶的動機、類型、架構與評估，以及在保留、信任、隱私與適當使用上的挑戰。
- [第 8 講：多代理人系統](lectures/08-multi-agent-systems.md)（50 分鐘）：架構、編排、溝通、A2A、帳本、G-Memory、工作區隔離、協調模式、失敗分類法，以及工程代理人群打造編譯器的案例研究。
- [第 9 講：最佳化](lectures/09-optimization.md)（50 分鐘）：最佳化的條件、少樣本與反思式提示詞搜尋、SFT、PPO/GRPO、on-policy 蒸餾、由代理人驅動的實驗，以及策略的選擇或組合。
- [第 10 講：用 Terminal-Bench 與 Harbor 評估代理人](lectures/10-evaluating-agents-terminal-bench-and-harbor.md)（45 分鐘）：演繹式與歸納式開發、以評估作為事實依據、Terminal-Bench 任務範例、代理人評估詞彙、任務資料夾格式、撰寫指示與驗證器、環境設計、防範獎勵作弊、rollout 基礎設施、任務 QA、CI/CD、版本管理，以及每次試驗的紀錄憑據。
- [第 11 講：代理人需要什麼資料？](lectures/11-what-data-do-agents-need.md)（50 分鐘）：軌跡、示範、挖掘與合成的資料、可驗證任務、使用者／環境模擬、獎勵作弊、記憶、harness 過度擬合與訓練動態。
- [第 12 講：資料選擇與品質](lectures/12-data-selection-and-quality.md)（35 分鐘）：任務效度與難度、軌跡選擇、加上標籤的失敗、資料整理與規模的取捨、恢復行為、資料多樣性，以及選擇檢查表。
- [第 13 講：評估基礎與基準測試設計](lectures/13-evaluation-fundamentals-and-benchmark-design.md)（35 分鐘）：基準測試基礎、任務／環境／驗證器設計、評估協定、案例研究、基準測試的品質與生命週期、可重現性、不確定性、成本與誠實報告。
- [第 15 講：LLM 評審與評估基礎設施](lectures/15-llm-as-judge-and-evaluation-infrastructure.md)（55 分鐘）：驗證與評分器類型、文字／偏好／動作評審、位置與長度偏誤、AutoMetrics、以人類判斷為依據的驗證、pass@k 與 pass^k 的比較、有限樣本估計，以及以部署為導向的可靠度報告。
- [第 17 講：安全與風險](lectures/17-safety-and-risks.md)（70 分鐘）：威脅建模、代理人事故、注入與濫用、內部威脅、共謀、自適應攻擊、架構式防禦、CaMeL、模擬、執行期監控、可擴展監督、評估缺口與人的能動性。
- [第 18 講：程式開發與軟體代理人](lectures/18-coding-and-software-agents.md)（45 分鐘）：以終端機為基礎的程式開發代理人、程式合成、HumanEval、InterCode、SWE-bench、SWE-agent 的介面設計，以及針對終端機工作、程式建構與找 bug 的新基準測試。
- [第 19 講：主動式代理人](lectures/19-proactive-agents.md)（20 分鐘）：混合主導的協助、持續在線的觀察、GUM 與 GUMBO、以 NAPsack 與 LongNAP 預測下一個動作、以 ProactiveBench、ProAgentBench 與 Coco 評估介入，以及本機觀察者的隱私界線。

<a id="concepts"></a>

## 概念

簡短、可重複使用的說明。先選主題，再瀏覽問題來找頁面。每個概念只在主要主題下出現一次；其他關聯請循頁面中的課堂與相關連結前往。

[模型基礎與推論](#model-foundations-and-inference) · [上下文與記憶](#context-and-memory) · [檢索與來源依據](#retrieval-and-grounding) · [工作流程與編排](#workflows-and-orchestration)

[工具與執行邊界](#tools-and-execution-boundaries) · [評估與可靠度](#evaluation-and-reliability) · [學習與最佳化](#learning-and-optimization) · [多代理人協調](#multi-agent-coordination) · [安全與資安](#safety-and-security)

<a id="models-and-context"></a>

<a id="model-foundations-and-inference"></a>

### 模型基礎與推論

- [編碼器-解碼器架構的歷史](concepts/encoder-decoder-architecture-history.md)：編碼與解碼為什麼會成為兩個分開的步驟？
- [前向傳播與反向傳播](concepts/forward-and-backward-pass.md)：兩種傳播各做什麼？模型生成文字時執行的是哪一種？
- [解碼策略的歷史](concepts/decoding-strategy-history.md)：束搜尋、top-k 與 top-p 如何把模型預測變成生成的文字？
- [Prefill、decode 與 KV cache](concepts/prefill-decode-and-kv-cache.md)：為什麼長提示詞會延後第一個 token，而長回答在那之後還要花時間？
- [推論期擴展](concepts/inference-time-scaling.md)：額外的推理、重複嘗試或驗證，什麼時候能改善答案？

<a id="context-and-memory"></a>

### 上下文與記憶

- [注意力與可用的上下文](concepts/attention-and-usable-context.md)：為什麼細節明明放得進上下文視窗，模型卻可能忽略？
- [上下文工程](concepts/context-engineering.md)：下一次模型呼叫該放入什麼？哪些該之後再檢索，或加以壓縮？
- [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md)：保存了代理人的歷史，是否代表模型在下一個提示詞中看得到？
- [代理人記憶的類型與表示方式](concepts/agent-memory-types-and-representations.md)：代理人可以保留哪些事實、經驗、程序與工作狀態？
- [記憶更新與遺忘](concepts/memory-updates-and-forgetting.md)：什麼時候該新增、修訂、刪除記憶，或維持不變？
- [觀察與推論出的記憶](concepts/observations-and-inferred-memories.md)：如何避免推論出的教訓變成沒人質疑的事實？
- [個人記憶的適當使用](concepts/appropriate-use-of-personal-memory.md)：什麼時候適合擷取、保留、使用或揭露個人或旁人的資訊？
- [下一步動作預測](concepts/next-action-prediction.md)：標註過的事件與檢索到的歷史，如何幫助模型預測使用者接下來會做什麼？

<a id="retrieval-and-evidence"></a>

<a id="retrieval-and-grounding"></a>

### 檢索與來源依據

- [檢索單位與索引](concepts/retrieval-units-and-indexing.md)：搜尋結果應該是檔案、段落還是文件區塊？又該如何保持最新？
- [詞彙、密集與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)：BM25、向量搜尋、融合與重排序，如何處理確切的識別碼與換句話說？
- [檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md)：對的證據有沒有送到模型手上？它是否支持答案？
- [代理人式檢索與停止](concepts/agentic-retrieval-and-stopping.md)：由誰決定要搜尋什麼、要不要再搜尋，以及證據何時足夠？

<a id="tools-control-flow-and-reliability"></a>

<a id="workflows-and-orchestration"></a>

### 工作流程與編排

- [工作流程與代理人](concepts/workflows-vs-agents.md)：下一步由程式碼還是模型選擇？為什麼這個區分重要？
- [工作流程的組合模式](concepts/workflow-composition-patterns.md)：任務結構已知時，該如何組合模型呼叫？
- [何時決定下一個動作](concepts/when-to-decide-the-next-action.md)：模型應該在每次觀察後重新規劃，還是先規劃好幾個動作再執行？
- [代理人 harness 設計](concepts/agent-harness-design.md)：為什麼使用同一個模型的代理人，會因工具、上下文、權限與停止規則而有不同表現？
- [持久化執行與重試](concepts/durable-execution-and-retries.md)：工作流程如何在重新啟動與等待之後繼續，又不重複已完成的動作？
- [持續在線的代理人架構](concepts/always-on-agent-architecture.md)：觸發器、短暫執行與持久工作階段，如何讓代理人在模型呼叫之間仍可使用？
- [混合主導互動與打斷時機](concepts/mixed-initiative-interaction-and-interruption-timing.md)：主動式代理人什麼時候該保持安靜、提問、提供協助或採取行動？

<a id="tools-and-execution-boundaries"></a>

### 工具與執行邊界

- [學習與選擇工具](concepts/learning-and-selecting-tools.md)：模型如何學會何時呼叫工具、選哪一個，以及提供什麼引數？
- [工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md)：REST、函式呼叫、MCP 與 skill，和執行與授權有什麼關係？
- [工具的可讀性](concepts/tool-legibility.md)：什麼能幫助代理人找到、呼叫、解讀、修復並驗證工具呼叫？
- [用於程式撰寫的代理人與電腦介面](concepts/agent-computer-interfaces-for-coding.md)：終端機命令、搜尋結果、檔案檢視與編輯回饋，如何幫助程式開發代理人恢復並取得進展？

<a id="evaluation-and-reliability"></a>

### 評估與可靠度

- [基準測試任務與評估協定](concepts/benchmark-tasks-and-evaluation-protocols.md)：任務定義、預算、工具、嘗試次數與停止規則，能確立比較的哪些部分？
- [基準測試品質與生命週期](concepts/benchmark-quality-and-lifecycle.md)：什麼讓基準測試有用、有鑑別力且耐用？它什麼時候不再能區分系統？
- [評分器設計與證據](concepts/grader-design-and-evidence.md)：每項需求該由程式碼、人類還是模型評分器驗證？通過的判定可能漏掉什麼？
- [以執行為基礎的程式碼評估](concepts/execution-based-evaluation-of-code.md)：對於產生的函式、patch 或程式，行為測試、fail-to-pass 檢查與迴歸測試能確立什麼？
- [以模型為評審](concepts/model-based-judging.md)：逐一評分、兩兩比較、參考答案引導與以代理人為評審的評估，如何把證據變成分數或獎勵？
- [評審偏誤與驗證](concepts/judge-biases-and-validation.md)：位置、冗長度、自我偏好、人類校準與保留檢查，如何影響我們對評估器的信任？
- [重複試驗的成功與一致性](concepts/repeated-trial-success-and-consistency.md)：pass@k 與 pass^k 估計的是什麼？重試能力與每次都成功的一致性有何不同？
- [可重現且誠實的評估](concepts/reproducible-and-honest-evaluation.md)：哪些該固定並揭露？針對測試集調校、挑選有利結果與發行版本不符，如何削弱分數的可信度？
- [評估的不確定性與成本](concepts/evaluation-uncertainty-and-cost.md)：把重複執行的變異、信賴區間與資源使用納入考量後，較高的分數是否能證明系統更好？
- [結構化輸出與驗證](concepts/structured-output-and-validation.md)：有效的 JSON 能否證明參數正確、執行安全或已獲人類核准？
- [評估工具使用](concepts/evaluating-tool-use.md)：除了看似合理的最終答案，該如何檢查呼叫、執行紀錄、結果與可重複性？
- [評估主動協助](concepts/evaluating-proactive-assistance.md)：如何分別衡量介入的時機、相關性、界線與結果？
- [以回饋為依據的修訂](concepts/feedback-grounded-revision.md)：回饋什麼時候足以支持修訂一次嘗試？這個訊號有多可信？
- [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md)：任務會重試、等待或執行數小時的時候，除了最後一次嘗試是否成功，還該衡量什麼？
- [獎勵作弊與代理目標](concepts/reward-hacking-and-proxy-objectives.md)：獎勵如何在任務並未做對的情況下提高？針對監控器最佳化，會不會掩蓋失敗？
- [評估汙染與評估察覺](concepts/evaluation-contamination-and-awareness.md)：記住的任務、洩漏的修復與認出基準測試，如何改變分數所能證明的事？

<a id="learning-and-optimization"></a>

### 學習與最佳化

- [訓練階段](concepts/training-stages.md)：預訓練、中期訓練與後訓練（包括 SFT、RL 與蒸餾）之間有什麼變化？
- [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md)：rollout 記錄了什麼？哪些代理人、任務或工具 token 會成為 SFT 的預測目標？
- [軌跡品質與片段選擇](concepts/trajectory-quality-and-segment-selection.md)：為什麼成功的執行可能是差勁的示範？哪些片段該成為 SFT 目標？
- [從失敗軌跡中學習](concepts/learning-from-failed-trajectories.md)：結果標籤、從中間狀態接續執行與錯誤遮罩，如何從失敗中找回有用的行為？
- [資料策展、規模與多樣性](concepts/data-curation-scale-and-diversity.md)：訓練的進步是因為選得更好、範例更多，還是任務與環境的涵蓋範圍更廣？
- [合成示範與資料出處](concepts/synthetic-demonstrations-and-data-provenance.md)：哪些步驟是錄下的、執行過的、以逆動力學推斷的，或以反向任務合成產生的？
- [可驗證的任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md)：任務指示、可執行的環境與驗證器，如何為代理人打造練習？
- [使用者與環境模擬](concepts/user-and-environment-simulation.md)：模型模擬使用者，與預測動作的後果，有什麼不同？模擬器的錯誤又如何影響學習？
- [LM 程式與最佳化](concepts/lm-programs-and-optimization.md)：任務契約與指標，如何引導我們在上下文最佳化與權重最佳化之間選擇？
- [少樣本示範與 bootstrapping](concepts/few-shot-demonstrations-and-bootstrapping.md)：如何選擇或產生範例？加入範例與訓練有什麼不同？
- [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md)：TextGrad 與 GEPA 如何用回饋改進可重複使用的提示詞，而不只是單一答案？
- [蒸餾與 on-policy 學習](concepts/distillation-and-on-policy-learning.md)：模仿老師的解法，和由老師針對學生自己的嘗試給予指導，有什麼不同？
- [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md)：PPO 與 GRPO 如何利用基準線或組內比較，把獎勵變成學習訊號？
- [任務難度與自適應課程](concepts/task-difficulty-and-adaptive-curricula.md)：哪些任務能為目前的策略提供有資訊量的獎勵？什麼時候該用難度篩檢或產生新任務來更新練習？
- [學習與重用程序](concepts/learning-and-reusing-procedures.md)：成功的執行如何變成可重複使用的 skill？這個 skill 又在什麼時候適用？
- [代理人驅動的最佳化迴圈](concepts/agent-driven-optimization-loops.md)：代理人如何提出並測試程式碼變更，同時讓評估的權限保持獨立？
- [自我改進系統](concepts/self-improving-systems.md)：當系統號稱自我改進或遞迴自我改進（RSI），它改變了什麼、什麼保持不變，又由誰判斷有進步？

<a id="multi-agent-systems-and-coordination"></a>

<a id="multi-agent-coordination"></a>

### 多代理人協調

- [多代理人編排](concepts/multi-agent-orchestration.md)：什麼時候組成團隊才值得付出成本？又由誰分配工作？
- [代理人溝通與委派](concepts/agent-communication-and-delegation.md)：交接、把代理人當成工具、共用看板與 A2A，在「由誰負責互動」上有何不同？
- [共用狀態與任務歸屬](concepts/shared-state-and-task-ownership.md)：帳本與任務認領，如何讓代理人知道目前的計畫，以及每項任務由誰負責？
- [工作區隔離與整合](concepts/workspace-isolation-and-integration.md)：分開的 worktree 或 clone 能避免哪些衝突？哪些仍需要整合檢查？
- [多代理人協調失敗](concepts/multi-agent-coordination-failures.md)：能力足夠的代理人，為什麼會因從眾、目標不相容或 MAST 分類中的失敗而一起出錯？

<a id="safety-and-security"></a>

### 安全與資安

- [代理人威脅建模](concepts/agent-threat-modeling.md)：誰能透過哪些管道影響代理人？它的存取權限可能造成什麼傷害？STRIDE 如何幫助列舉風險？
- [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md)：直接、間接與視覺注入如何取得指令的權威？知識庫投毒又如何破壞證據？
- [控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md)：動作選擇器、固定計畫、雙 LLM 與 CaMeL 限制了什麼？哪些仍需要授權？
- [多代理人共謀與驗證](concepts/multi-agent-collusion-and-verification.md)：即使任務答案正確，反覆合作與誘因如何削弱對證據的要求？
- [自適應攻擊與安全評估](concepts/adaptive-attacks-and-safety-evaluation.md)：當攻擊者針對防禦做最佳化，會有什麼改變？存取權限、預算、效用與攻擊成功率指標，如何影響安全主張？
- [執行階段監控與監督](concepts/runtime-monitoring-and-oversight.md)：動作紀錄、CoT 監控器與活化探針能偵測什麼？還需要哪些介入與人工審查的權限？

<a id="field-notes"></a>

## 實務筆記

真實世界的例子與實作研究。這些內容與課堂摘要分開。

- [以受限的代理人調查告警](field-notes/alert-investigation.md)：操作手冊、固定的查詢值、人工核准與評估計畫。
- [代理人影片產物的驗證](field-notes/agent-video-artifact-validation.md)：來源時間的對應，以及計畫驗證沒抓到的媒體檢查。
- [派送逾時，但代理人已經開始工作](field-notes/ambiguous-agent-dispatch-timeout.md)：兩個重疊的 CLI 代理人工作階段、跨層的逾時證據，以及從不完整的執行紀錄推斷重試的侷限。
- [PDF 擷取與驗證](field-notes/pdf-document-extraction.md)：OCR、縮寫、事件或圖片不確定時，決定要檢查什麼。
- [RAGFlow 混合檢索](field-notes/ragflow-hybrid-retrieval.md)：關鍵字／向量搜尋、加權計分與檢索測試。
- [Gemini LangGraph 研究代理人](field-notes/gemini-langgraph-research-agent.md)：研究迴圈中的證據判斷、路由與停止。
- [Tax AI：由回饋驅動的改進](field-notes/tax-ai-feedback-driven-improvement.md)：公開的案例研究，談從業人員的修正、經過審查的失敗模式、經過評估的程式碼變更，以及與 Meta-Harness 式最佳化的關聯。
- [稽核員事件擷取](field-notes/auditor-event-extraction.md)：在不一致的上游事件中找出欄位，並評估結果。
- [OpenWrt 目錄選擇](field-notes/openwrt-directory-selection.md)：指示程式開發助理在 SDK 中該讀什麼、該跳過什麼。
- [在 AI 協助下，透過規格理解快速成長的程式碼庫](field-notes/code-specs-for-agent-assisted-development.md)：用從程式碼推導的規格理解架構、重複使用驗證，並讓程式開發代理人看見既有介面。
- [測試與觀測非確定性代理人](field-notes/testing-non-deterministic-agents.md)：正式環境維運代理人的 CI/CD：評分器、LLM 評審、通過率關卡，以及呼叫／執行紀錄／結果／可重複性四個層級。
- [評審從未評估某個項目，工單卻通過了](field-notes/missing-judge-verdict.md)：多輪 QA 關卡如何區分「缺少評審判定」與「從前一輪正當沿用的項目」？
- [檢查模型評分器給的分數](field-notes/model-grader-verification.md)：評分器如何在兩個評分項目都判錯的情況下，總分卻剛好正確？
- [讓程式開發代理人不能替自己打分數的關卡](field-notes/agent-pipeline-verification-gates.md)：在 PM/SA/PG/QA 管線中使用寫入白名單、紅燈與變異關卡、三態報告，以及會重新驗證的編排者。
- [獨立驗證代理人退回了什麼，又漏掉了什麼](field-notes/verifier-agent-rejections-and-misses.md)：對某人代理人工作的 368 次驗證檢查：退回後的結局、修好要花幾輪，以及一項經過確認卻仍然錯誤的教訓。
- [還沒寫程式碼之前，獨立的計畫審查者要我改什麼](field-notes/plan-reviewer-before-implementation.md)：對某人代理人工作的 94 次計畫審查：審查者提出的六種阻擋問題，以及一份計畫要花幾輪。
- [審查與修正迴圈何時該停？從輪數上限，到一次審查加一次經驗證的修正](field-notes/review-fix-loop-stop-condition.md)：某人代理人審查五個月來的停止規則：一個跑了六輪仍失敗的迴圈、不斷變動的上限、要求阻擋性發現必須減少的規則、一次審查加一次驗證過的修復，以及驗證過的修復仍留下什麼。
- [skill 分層：從單一工作流程檔案，到分開的階段與 skill](field-notes/skill-layering.md)：把工作流程入口、階段文件與可重複使用的 skill 分開，以管理成長並減少重複的實作規則。
- [個人代理人 OS 的記憶：設計了什麼，又讀了什麼](field-notes/personal-agent-os-memory.md)：一條整併管線、一個關於自動載入的錯誤假設、從對話紀錄區分「提到檔案」與「讀取檔案」的證據，以及實務上使用的各專案交接檔案。
- [核准記憶更正，不代表已經驗證內容](field-notes/inferred-attribution-in-durable-memory.md)：代理人把推論出的行為者從一個組織改成另一個，作者卻指出那是聯合團隊時，發生了什麼事？
- [批評者失敗時：以失效關閉把關記憶寫入](field-notes/fail-closed-memory-critic.md)：批評者呼叫失敗時該放行什麼，以一項小型 7B 實驗測量失效開放與失效關閉兩種預設值。
- [用刻意植入的缺陷測試程式碼審查規則](field-notes/code-review-rules-planted-defects.md)：一組已知答案的測試素材，用來檢查新的審查規則能否正確分流既有問題並停止重複的發現，以及比較「報告中必填的閱讀範圍」與「把同一條規則寫成工作流程步驟」的效果。
- [應用程式的 `claude --print` 呼叫繼承了我的個人 Claude Code 設定](field-notes/cli-calls-inherit-user-config.md)：以子行程呼叫互動式 CLI，每次都載入約 74,000 個 token 的使用者層級設定；問題如何浮現、只要一個旗標的修法，以及 A/B 測量了什麼。
- [一次全部讀完比較便宜嗎？先是無效的比較，再是修正後仍有雜訊的比較](field-notes/context-read-comparison-validity.md)：遭截斷的工具結果，讓兩種閱讀策略無法比較；修正後的執行中，合併讀取省下一次往返，但 token 用量與回報的成本因測試設定而異。
- [從觀察到規則：帶有獨立評估階段的升級管線](field-notes/observation-to-rule-promotion.md)：晉升門檻、依記憶角色分流、像 skill 一樣載入的規則、不納入晉升工作輸入的評估階段，以及缺少的淘汰步驟。
- [多個代理人共用一份編譯出的 wiki](field-notes/shared-compiled-wiki-citation-recheck.md)：共用 wiki 的來源改變時會發生什麼事：過時的頁面、以詞彙比對的引用檢查、遭捨棄的替換內容，以及自動更新遇到手動編輯頁面時使用的修訂卡。
- [我改了一句話，它在別處的副本卻還在](field-notes/correction-copies-and-lexical-search.md)：AI 把一項事實改寫、翻譯、縮短後散布在許多筆記中，文字搜尋能找到其中多少副本？
- [評估 harness 裡的假綠燈](field-notes/eval-harness-false-greens.md)：為什麼客服代理人的迴歸測試套件通過了，上線後仍出現錯誤：harness 注入的訊號、錯誤的判定來源、過時的 LLM 評審、替代性斷言、依本地知識設定的預期值，以及記錄了「送出什麼」而非「聽到什麼」的語音逐字稿。
- [正式環境旅遊代理人的兩階段意圖路由與動態工具管控](field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md)：先用正規表示式規則，沒命中時再用逾時一秒的 31B 分類器，選出旗艦模型每回合看得到的工具 schema；延遲與 token 的節省、維護成本，以及為什麼這些測量不是配對的 A/B 試驗。
- [正式環境客服系統：選擇固定工作流程，而非先規劃的代理人](field-notes/choosing-fixed-workflow-over-plan-first-agent.md)：一套正式環境的旅遊客服系統，用同一套內部迴歸測試比較 ReAct 基準線與以程式碼定義的工作流程；為什麼考慮過具相依性感知的規劃者卻沒有打造、哪些決策仍由模型負責，以及為什麼延遲的改變不能只歸因於編排。
- [固定工作流程，還是交給模型決定？在兩個方向之間搬移步驟](field-notes/fixed-workflow-or-model-decision.md)：代理人產品的哪些步驟該寫成固定的程式碼，哪些該由模型決定：一張從固定順序工作流程改為「模型加工具」迴圈前後的步驟對照表、一套程式開發代理人設定的證據，以及一項後續實驗，它無法判斷差別來自較少的檢查、提高的上限還是較大的模型。
- [代理人決定怎麼做，程式碼決定接下來發生什麼](field-notes/agent-owns-one-step-parser-pipeline.md)：哪些決策從代理人移到程式碼或人身上，以及更換代理人 harness 與模型，讓周圍管線的哪些問題浮現。
- [先用便宜模型，檢查失敗才用更強的模型：以真實 API 配對執行選擇收據翻譯設計](field-notes/cheap-model-first-escalation.md)：一個幾乎沒有保留任何翻譯的平行設計、一個沒有勝過純文字的數字保護構想，以及在共用時間預算下先用小模型的升級機制，附上通過率、成本，以及在 8 份辨識文字輸入上執行 112 次的侷限。
- [修 bug 代理人：以外部證據驗證每個階段](field-notes/bug-fixing-agent.md)：搭配即時部署檢查的分級信心、作為受限指示的 skill 檔案，以及 harness 層級的驗證抓到的三種失敗模式。
- [修 bug 代理人管線無聲失敗時](field-notes/silent-failures-in-a-bug-fixing-pipeline.md)：程式開發代理人持續收到空的上下文，因為日誌查詢回傳成功卻沒有內容；針對步驟結果的告警如何揭露這件事、三個都能解釋空結果的錯誤猜測，以及一條會回報錯誤的查詢路徑。
- [沒有逐欄位信心分數的 OCR：哪些檢查會擋下 ERP 登錄，哪些只留下一行日誌](field-notes/ocr-to-erp-validation-gates.md)：在沒有逐欄信心值的情況下，從程式碼推導的一致性檢查，阻擋、替換與記錄的決策，以及 206 筆批次資料列與 19 個日誌檔呈現的結果。
- [調查遭雙路徑管線遮蔽的必填地址](field-notes/redaction-rules-and-downstream-extraction.md)：在部分改善之後，偵測器輸出與實際呈現的遮罩，如何幫助區分政策錯誤與遮罩位置錯誤？
- [較近的儲存處勝出：讀到的是較舊的記憶筆記，而不是剛驗證過的 wiki 頁面](field-notes/nearer-store-wins.md)：把代理人導向最新紀錄的七種方式，每種執行 50 次：開場摘要（brief）的措辭、舊筆記中的指引，以及永遠載入的 `MEMORY.md` 中的指引；另有兩個記憶儲存處之間的衝突，以及為什麼已在上下文中的指示仍然輸了。
- [hook 是護欄，skill 是建議：決定規則該放在哪裡](field-notes/hooks-as-guardrails-skills-as-advice.md)：在一個給非程式設計師使用的程式開發代理人外掛中，由宿主執行的 hook 與由模型選用的 skill：阻擋、詢問與告知三種強度、一個無聲載入失敗的 skill，以及一個無法詢問使用者的宿主。
- [以我的身分執行的程式開發代理人，該如何做到最小權限](field-notes/least-privilege-for-a-coding-agent.md)：程式開發代理人持有使用者的完整身分時，哪些限制不必仰賴代理人也能成立？比較三起事件中的指示、harness 權限檢查與範圍較窄的憑證。
- [把有風險的步驟排入佇列，而不是整次執行](field-notes/queue-the-risky-step-not-the-run.md)：沒有人在場核准有風險的步驟時，什麼要等待、什麼可以繼續執行？一個只把他人看得到的步驟排入佇列的程式開發代理人外掛、來自 13 項任務的 44 筆決策紀錄，以及它自身自主程度設定的缺陷。
- [代理人動手之前，先對問題達成共識：用第一原理文件防止偏離](field-notes/first-principles-document-against-drift.md)：人要如何避免代理人打造的概念驗證漂移成另一個產品？又由誰決定什麼是 MUST？
- [交付前的人為引導：抓出意圖漂移](field-notes/human-steering-during-agent-execution.md)：給使用者看的進度訊息，如何揭露實驗限制正變成產品範圍；使用者介入後有什麼改變；以及如何在不需持續監督的情況下，評估引導是否及時。
- [兩人團隊從截圖規格走到 UAT 瓶頸](field-notes/visual-contracts-for-a-two-person-agent-build.md)：業務使用者與工程師如何用視覺契約與一次性交接快速打造使用者旅程，以及使用者驗收測試成為瓶頸後有什麼改變。

- [參考答案從哪裡來？](field-notes/extraction-scores-and-changing-ground-truth.md)：漏標的標籤、業務填寫規則與後台資料，為什麼需要對擷取評估做不同的修正？
- [當使用者故事的邊界與工程變更的邊界不一致](field-notes/user-story-and-engineering-change-boundaries.md)：多個看得見的驗收範圍共用一條規則時，助理應該收到哪些共用業務規則與實作相依性的資訊，又有哪些工單或 pull request 邊界應由人確認。
- [代理人寫了 655 道練習：它自己的測試能確認哪些答案？](field-notes/agent-written-answer-keys.md)：由程式實際執行算出的答案，相對於測試只檢查格式的預存標準答案，並抽查了一套由代理人打造的 Python 家教。
- [語音代理人的一秒預算：用哪個時鐘計時？LLM 變快之後還剩下什麼？](field-notes/voice-agent-latency-budget.md)：在自架的中文電話代理人上，每回合有兩個延遲時鐘（從 VAD 判定起算，以及從來電者最後一個字起算）；前綴快取與關閉思考讓 LLM 只占少量成本、更快的硬體也動不了的 600 ms 結尾靜音，以及在這些設定下觀察到的通過率，但沒有開啟思考的基準線，所以不能稱之為代價。

- [worktree 隔離了程式碼，卻沒有隔離測試資料庫](field-notes/worktree-test-database-isolation.md)：重建共用資料庫，讓另一個程式開發代理人的測試基準線失效；以任務為範圍的資料庫、遷移輸入、清理的歸屬，以及驗證的侷限。
- [代理人的記憶該比對什麼？一個求職代理人因為比對職稱，默默丟掉了新職缺](field-notes/job-search-dedup-key.md)：去重鍵應該存什麼、兩個代理人各自維護同一條身分規則的一半時如何逐漸不一致並無聲擋下不同的職缺，以及用一週檢查規則只存在於提示詞中時，模型遵守了哪些。
- [qmd：追蹤本地混合搜尋管線，直到交接給代理人](field-notes/qmd-local-hybrid-search-for-agents.md)：本機 Markdown 搜尋工具負責哪些 RAG 階段，又把什麼留給代理人；經過評分的文件區塊邊界、課堂的 RRF 公式加上清單權重與榜首加分、避免重排序擠掉融合後第一名的排名混合，以及 README 與程式碼不一致之處。
- [依模型分派程式開發代理人的工作：估計成本與 token 用量](field-notes/model-routing-token-spend.md)：某人在 Codex 上的前後比較：導入路由後，每個 token 的估計成本較低，每個工作階段的 token 數沒有明顯減少，而十月的總估計成本較高。
- [當 LLM 寫的 SQL 幾乎都正確，成本護欄擋下了什麼](field-notes/sql-cost-guardrail-what-it-blocks.md)：一項預先註冊、在 BigQuery 上做 810 次呼叫的實驗：產生的 SQL 有 98.9% 正確時，執行前的位元組與 `SELECT *` 護欄會擋下什麼、遭擋下的查詢有多常是正確的，以及提示詞中的成本提醒改變了什麼？
- [剖析一次，按章節閱讀：不讓課程 PDF 塞進代理人的上下文](field-notes/course-pdfs-parsed-once-for-agents.md)：哪些 PDF 工作應該移出閱讀代理人的上下文：一次性轉換、用兩個命令按段落閱讀、頁面算繪的視覺標記、寫在工具說明與錯誤訊息裡的指示，以及由代理人規劃、使用者核准的教科書切分。
- [代理人在沒有原始碼的情況下重寫服務時，用黑箱契約測試當判準](field-notes/black-box-contract-tests-as-an-oracle.md)：服務的原始碼 repo 遺失、只剩編譯過的容器映像檔時，如何合成受控的容器測試環境，並先針對舊版二進位檔凍結黑箱契約驗證器，再讓程式開發代理人重寫服務。
- [跨 repo 累積程式碼審查知識，並界定適用範圍](field-notes/accumulating-and-scoping-code-review-knowledge.md)：由討論串觸發、合併到受保護分支的 `learn:` 規則擷取，依路徑劃定範圍、附下游說明與偽陽性清單的技術堆疊模組，以及尚未解決的驗證與漂移缺口。
- [判定「代理人沒有遵守」之前：這些指令能同時滿足嗎？](field-notes/instruction-conflict-in-evaluation.md)：一項提示詞與規則互相矛盾的委派測試，以及在稱某個結果為不遵守之前，如何區分指示衝突、規則缺口與工具故障。

- [建議有依據，承諾沒有](field-notes/assistant-advice-user-commitment.md)：一起據報的 GBrain 綜整失敗：有來源支持的助理建議，變成了沒有依據的使用者承諾；以及記憶與授權之間的區別。
- [哪些檢查該寫成程式碼，哪些需要模型？一個 HTML 投影片案例](field-notes/html-slide-layout-checks.md)：把一張投影片的驗收需求，分給以程式碼做的版面檢查與審查算繪結果的模型：超出邊界是通過或失敗的規則，重疊則作為視覺審查的證據，以及什麼時候版面檢查不值得保留。
- [每一層只以自己的身分簽署：在代理人工作階段的階層中，決定哪項核准歸誰所有](field-notes/approval-ownership-in-agent-hierarchies.md)：上層代理人工作階段向下傳達「請求者已核准這件事」時，誰可以記錄這項核准、又以誰的名義；並附上各層擁有哪些核准的對照表。
- [代理人寫出來的程式碼要花多少錢？一個多代理人 harness 的個人案例研究](field-notes/agent-built-code-cost-case-study.md)：以 Claude Code 外掛執行、由一個建構者加多個檢查者組成的工作流程中，332 項已合併變更的成本表：中位數 $22 且有長尾、依複雜度分級的成本、占比最大的監督工作階段，以及計量器出錯的兩種方式。
- [每個人都帶自己的代理人時，什麼會跨越角色邊界？軟體開發生命週期中的產出物與交接紀錄](field-notes/artifact-handoffs-between-human-roles.md)：開發團隊中的各個角色由不同人擔任、各有自己的代理人時，他們之間傳遞的是什麼：是對話，還是附交接紀錄的具型別文件；工具檢查了什麼（文件存在與否及其狀態欄位），又把什麼留給人（內容，以及由誰核准）。
- [寫下的規則，又被打破了：一份五個月的事件紀錄，能與不能說明規則在哪裡失效](field-notes/written-rules-broken-again.md)：170 起記錄的事件中，有 62 起標記為先前事件的重演：由兩位獨立讀者做的粗略原因標記、兩條從文字到防護再到腳本的規則追蹤，以及大多用更多規則文字回應事件，如何讓規則集持續膨脹。
- [常駐代理人團隊等待核准時：卡住的是編排者還是子代理人，差別很大](field-notes/always-on-team-approval-wait.md)：命令檢查無法解析某個 shell 命令而跳出的權限提示，讓編排者停了約五個半小時；子代理人的提示則只延誤了它自己的工作流程，因為編排者仍有回應，而且當時剛好沒有腳本通知到期；另附 shlex 根本原因與可用於自己環境的檢查表。

- [與代理人合作：先定義原則，再設計與驗證](field-notes/principle-driven-change.md)：一個決策模組的案例：設計前先核准書面原則，由原則推導驗證目標，並把流程記錄成 skill。
- [對照記錄下來的訪客回合調校聊天機器人檢索](field-notes/retrieval-changes-measured-on-logged-turns.md)：為了成本而調低 top-K，使得排名清單沒有重疊時，只由向量搜尋找到的頁面在 RRF 下只剩一個名額；從日誌推導的替代指標支持哪些變更、否決哪些常見想法，以及程式碼審查後縮水的增益。
- [壓縮之後，別假設規則還在](field-notes/verify-rule-delivery-after-compaction.md)：harness 如何知道每回合都必須適用的規則，在壓縮之後仍在模型的輸入裡？對每次模型請求做失效關閉的檢查、附上修正方法的拒絕訊息，以及一份破壞了 harness 自身回合檢查的壓縮摘要。

## 學習與參考

- [學習指南](STUDY_GUIDE.md)：接下來該讀什麼。[閱讀路線](STUDY_GUIDE.md#learn-a-topic-in-order)涵蓋代理人基礎、可靠度，以及代理人知道什麼；[問題路徑](STUDY_GUIDE.md#answer-a-specific-question)則談停止、核准、恢復、人工交接、控制流、skill、結果、缺少證據、上下文選擇與改進，每條都附有實務筆記案例與一個練習。
- [和 AI 助理一起學習](LEARN_WITH_AGENT.md)：學習時段用的提示詞與貢獻流程。
- [術語詞彙表](GLOSSARY.md)：縮寫與技術術語的快速定義。
- [你的第一個代理人迴圈](examples/first-agent/README.md)：可以執行的迴圈，由本機 3B 模型呼叫詞彙查詢工具與計算機；只用標準函式庫。
- [腳本化的 ReAct 示範](examples/react-trace/README.md)：依固定規則產生的執行紀錄，沒有呼叫語言模型。
- [失效開放與失效關閉的批評者](examples/fail-closed-critic/README.md)：小型的本機 7B 實驗與原始結果，支持失效關閉那篇實務筆記。
- [把有風險的步驟排入佇列](examples/queue-risky-step/README.md)：以標準函式庫模擬一條防護規則：哪個步驟直接執行、哪個要詢問、哪個在佇列中等待，支持「把有風險的步驟排入佇列」那篇實務筆記。
- [LangGraph 編排 notebook](examples/langgraph-orchestration/README.md)：可以執行的 LangGraph 範例，示範第 5 講的狀態、節點、邊與路由，並在模擬寫入行事曆之前暫停等待人工核准。不需要模型 API 金鑰。
- [給代理人的指引](AGENTS.md)：提供給助理的 repo 指示。

## 貢獻

各資料夾的指南說明了[課堂筆記](lectures/README.md)、[概念](concepts/README.md)與[實務筆記](field-notes/README.md)該收錄哪些內容。每個新的 Markdown 頁面，都要從這份索引加上連結。
