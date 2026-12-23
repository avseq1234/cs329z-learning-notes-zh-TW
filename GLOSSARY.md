# 代理人工程詞彙表

快速查閱 CS 329Z 課堂筆記與概念指南中的核心縮寫、概念與工程術語。

[INDEX.md](INDEX.md) 依問題編排，這份詞彙表則依術語編排。遇到不熟悉的縮寫時，可以從這裡快速找到相關的課程內容。

---

## 代理人架構與系統

### 複合式 AI 系統（Compound AI System）
- 把語言模型與檢索器、執行沙箱、程式化控制邏輯等外部元件組合起來，以解決複雜任務的系統，而不是只靠單一、龐大的一次模型呼叫。
- *課程參考：* [第 1 講：複合系統與控制](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [工作流程與代理人](concepts/workflows-vs-agents.md)

### SWE-agent（與 Mini SWE-Agent）
- 用來解決 GitHub issue 的程式開發代理人，以 SWE-bench 評估。它是第 1 講的代理人範例：決定步驟的是 LLM，不是程式碼。在 SWE-agent 論文中，模型依循 ReAct，每一步都產生一段思考和一個命令。第 11 講把同一個程式開發動作分別以 SWE-agent、Mini SWE-Agent 和 Terminus 2 的格式呈現，並指出在某個 harness 中訓練的模型會保留該 harness 的慣例。Mini SWE-Agent（第 11 講寫作 mini-swe-agent）是另一個獨立的 harness，只有一個 bash 工具，採用線性歷史，每個動作各用一個獨立的子行程（第 5 講）。
- *課程參考：* [第 1 講延伸閱讀：SWE-agent](lectures/01c-workflow-and-agent-examples.md#swe-agent-the-model-decides-the-steps) | [第 5 講：四種不同的設計選擇](lectures/05-frameworks-and-orchestration.md#four-different-design-choices) | [第 11 講：Harness 過度擬合](lectures/11-what-data-do-agents-need.md#harness-overfitting-learning-the-interface-along-with-the-skill) | [工作流程與代理人](concepts/workflows-vs-agents.md)

### ReAct（推理與行動，Reasoning and Acting）
- 一種代理人範式，把自然語言的推理紀錄（「思考」）與對外部工具下達的動作命令交錯進行，讓模型能夠規劃、追蹤狀態，並根據觀察調整做法。
- *課程參考：* [第 1 講：ReAct 與思維鏈的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)

### CoT（思維鏈，Chain-of-Thought）
- 一種提示技巧，讓模型在輸出最終答案之前，先產生自然語言的中間推理步驟，藉此提升多步驟推理任務的表現。
- *課程參考：* [第 1 講：ReAct 與思維鏈的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)

### Reflexion
- 一種跨多次嘗試逐步改進的代理人模式：行動者（actor）嘗試任務，評估者判斷這次嘗試的結果，再由自我反思步驟把回饋寫成一小段經驗，存起來供下次嘗試使用。過程中沒有重新訓練任何東西：這段經驗只是放進下一個提示詞的文字。如果評估者能找出真正的失敗，而且下一次嘗試能夠處理，這個迴圈才有幫助。
- *課程參考：* [第 1 講延伸閱讀：Reflexion](lectures/01b-reflection-and-multi-agent-coordination.md#reflexion-learn-from-failed-attempts) | [以回饋為依據的修訂](concepts/feedback-grounded-revision.md#a-revision-needs-a-signal)

### MCP（模型上下文協定，Model Context Protocol）
- 一項開放標準協定，目的是統一用戶端應用程式與代理人主機透過主從式架構，向語言模型提供工具、資源與提示上下文的方式。
- *課程參考：* [第 1 講：複合系統與控制](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [第 4 講：MCP：主機、用戶端、伺服器](lectures/04-tool-use.md#mcp-host-client-server)

### 代理人 skill（skill 檔案）
- 針對某一類任務包裝好、可供代理人載入的指示，存放在 `SKILL.md` 檔案中：中繼資料描述這個 skill，本文則是指示內容。在課堂的範例中，每個 skill 的簡短描述會加進系統提示詞，等到某個 skill 變得相關時，代理人才讀取完整指示，第 6 講把這種做法稱為*漸進式揭露*（progressive disclosure）。第 7 講把 skill 檔案視為程序性記憶。第 7 講筆記另外補充：skill 檔案與 Voyager 的可執行程式碼技能庫不同，有 skill 檔案並不表示代理人是從經驗中學會這套程序。
- *課程參考：* [第 7 講：Skill 檔案](lectures/07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading) | [第 6 講：每次呼叫模型都要組裝上下文](lectures/06-agent-design-patterns-and-scaffolds.md#context-is-assembled-for-each-model-call) | [第 4 講：實務延伸：MCP 與 agent skill](lectures/04-tool-use.md#practical-extension-mcp-and-agent-skills) | [工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)

---

## 模型訓練與對齊

### SFT（監督式微調，Supervised Fine-Tuning）
- 以精選的「指示與理想回應」配對資料訓練預訓練語言模型，教它遵循格式與對話慣例。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

### RLHF（人類回饋強化學習，Reinforcement Learning from Human Feedback）
- 一種後訓練方法：由人類評估者為模型的候選輸出評分或排序，用來訓練獎勵模型，再以強化學習透過該獎勵模型最佳化模型行為。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

### RLVR（可驗證獎勵的強化學習，Reinforcement Learning with Verifiable Rewards）
- 一種強化學習做法，不使用學習而來的獎勵模型，改以自動化的程式檢查（例如單元測試或精確的數學解答）作為標準答案，提供獎勵訊號。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

### PPO
- 一種強化學習方法。在課堂圖解的設定中，它用到四種模型角色：正在訓練的策略；凍結的參考模型，供 KL 項用來抑制偏移；凍結的獎勵模型，為每個回應評分；以及訓練中的價值模型，在中間前綴處估計預期的未來回報。獎勵與價值估計會送進廣義優勢估計（generalized advantage estimation，GAE），算出*優勢*（advantage）：取樣到的行為比預期基準線好多少或差多少。「四個模型」描述的是這張圖，並非每種 PPO 實作都如此。
- *課程參考：* [第 9 講：看懂 PPO 圖](lectures/09-optimization.md#reading-the-ppo-diagram) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#ppo-use-a-learned-value-baseline)

### GRPO（群組相對策略最佳化，Group Relative Policy Optimization）
- 一種強化學習方法，以群組基準線取代 PPO 另外訓練的價值模型：對同一個任務取樣多個回應，各自以獎勵評分；在課堂的序列層級版本中，每個回應的優勢設為 `(reward - group mean) / group standard deviation`。如果群組內每個回應得到的獎勵都相同，這個群組就沒有可供學習的組內對比。
- *課程參考：* [第 9 講：GRPO](lectures/09-optimization.md#grpo-compare-several-attempts-at-the-same-task) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#grpo-derive-the-baseline-from-a-group)

### DAPO
- 一種群組相對的強化學習方法。它和 GRPO 一樣，為同一個提示詞的多次嘗試評分，再逐一與群組比較，因此如果一組嘗試全部成功或全部失敗，就沒有組內的獎勵對比。DAPO 的*動態取樣*（dynamic sampling）會持續取樣，並捨棄全對與全錯的群組，直到批次中有足夠多「嘗試結果有對有錯」的提示詞。第 12 講指出，它以較少的訓練步數達到相近的準確率，不過每一步需要更多取樣。
- *課程參考：* [第 12 講：DAPO](lectures/12-data-selection-and-quality.md#dapo-why-equal-rewards-give-no-within-group-learning-signal) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#relative-advantages-make-task-selection-policy-dependent)

### 蒸餾（on-policy 蒸餾，on-policy distillation）
- 把教師模型的行為轉移到學生模型。以教師產生的解答做 SFT，本身就是一種序列層級的蒸餾；以人類撰寫的示範做 SFT，則不算模型對模型的蒸餾。*On-policy 蒸餾*改用學生自己的嘗試來訓練：教師針對學生產生的前綴（包括出錯的前綴）提供 token 機率，因此在許多 token 位置都能給出指引；相較之下，第 9 講的強化學習範例只給一個最終獎勵。訓練會更新學生的權重，縮小它在這些嘗試上與教師之間的散度。
- *課程參考：* [第 9 講：監督式微調](lectures/09-optimization.md#supervised-fine-tuning-learn-from-demonstrated-behavior) | [第 9 講：On-policy 蒸餾](lectures/09-optimization.md#on-policy-distillation-teacher-feedback-on-the-students-own-path) | [蒸餾與 on-policy 學習](concepts/distillation-and-on-policy-learning.md#sft-and-distillation-overlap)

### 純解碼器 Transformer（Decoder-only Transformer）
- 第 2 講為了產生下一個 token 而逐步建構的模型架構。每個 token 會轉成加上位置資訊的嵌入，再由一疊重複的 Transformer 區塊轉換這些向量；在每個區塊中，因果自注意力讓每個位置只能取用自己與更早位置的資訊。通過最後一個區塊後，語言模型頭（language-model head）把最後一個位置的向量轉成整個詞彙表上的分數，再由 softmax 轉換成下一個 token 的機率。接著由解碼方法選出一個 token，附加到序列後面，模型再執行一次。這裡的*解碼器*（decoder）指的是架構，不是選擇 token 的規則。
- *課程參考：* [第 2 講：用白話解釋 Transformer 與解碼器](lectures/02-llms-for-builders.md#transformer-and-decoder-in-plain-language) | [第 2 講：從 token 到下一個 token 的分布](lectures/02-llms-for-builders.md#from-tokens-to-a-next-token-distribution) | [第 2 講：注意力做了什麼](lectures/02-llms-for-builders.md#what-attention-does) | [注意力與可用的上下文](concepts/attention-and-usable-context.md#the-idea)

### 因果注意力遮罩（Causal attention mask）
- 模型計算注意力時的一個步驟，讓每個 token 位置只能關注自己與更早的位置，永遠不能關注後面的位置，因此模型在預測下一個 token 時無法偷看未來的 token。它與損失遮罩不同，損失遮罩用來選擇訓練目標；也與觀察遮罩不同，觀察遮罩是在後續提示詞中隱藏或縮短舊的工具結果。
- *課程參考：* [第 2 講：注意力做了什麼](lectures/02-llms-for-builders.md#what-attention-does) | [三種遮罩，各有不同工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

### 損失遮罩（Loss mask）
- 標記哪些 token 位置要計入訓練損失的選擇器。在第 11 講的監督式微調（SFT）範例中，代理人的輸出是預測目標；系統、使用者與工具的 token 則是上下文，模型仍會讀取，但不會被訓練去重現它們。更細緻的遮罩還可以排除選定的代理人步驟，例如第 12 講的 SWE-Prime 與 AgentRefine。損失遮罩與觀察遮罩不同，不會從模型輸入中移除任何內容。
- *課程參考：* [第 11 講：軌跡剖析](lectures/11-what-data-do-agents-need.md#anatomy-of-a-trajectory-what-is-the-model-learning-to-predict) | [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md#select-among-agent-outputs-too) | [三種遮罩，各有不同工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

---

## 推論與延遲

### KV Cache（鍵值快取，Key-Value Cache）
- 一種推論最佳化技巧：把先前算好的注意力鍵與值張量存放在 GPU 記憶體中，避免逐 token 自迴歸生成時重複計算矩陣。
- *課程參考：* [Prefill、decode 與 KV cache](concepts/prefill-decode-and-kv-cache.md)

### Prefill 與 Decode 的比較
- LLM 推論的兩個基本階段：*prefill* 平行處理所有輸入提示詞 token；*decode* 則利用 KV cache，依序一次產生一個輸出 token。
- *課程參考：* [Prefill、decode 與 KV cache](concepts/prefill-decode-and-kv-cache.md)

### TTFT（首個 token 時間，Time to First Token）
- 從送出提示詞到收到第一個輸出 token 所經過的時間，受排隊、提示詞處理（prefill）與最初的 decode 步驟影響。
- *課程參考：* [Prefill、decode 與 KV cache](concepts/prefill-decode-and-kv-cache.md)

### 解碼策略（解碼方法，decoding strategy）
- 逐步選擇 token，把模型的下一個 token 機率轉成文字的規則；第 2 講的第 18 張投影片把這些規則稱為「取樣（解碼）策略」。貪婪解碼選擇機率最高的 token，溫度（temperature）會改變分布的形狀，top-k 與 nucleus（top-p）取樣會限制候選範圍，束搜尋（beam search）則同時展開多個高分的部分序列。解碼策略與純解碼器架構、推論的 decode 階段都是不同的事。第 2 講筆記另外補充：單單降低取樣多樣性，並不能證明輸出是正確的。
- *課程參考：* [第 2 講：解碼是一項設計選擇](lectures/02-llms-for-builders.md#decoding-is-a-design-choice) | [第 2 講投影片，PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18) | [解碼策略的歷史](concepts/decoding-strategy-history.md) | [Prefill、decode 與 KV cache](concepts/prefill-decode-and-kv-cache.md#two-phases-of-inference)

### 自我一致性（Self-Consistency）
- 一種推論階段擴展策略：從模型取樣多條不同的推理路徑，再以多數決選出最終答案。
- *課程參考：* [推論期擴展](concepts/inference-time-scaling.md)

---

## 檢索與 RAG

### RAG（檢索增強生成，Retrieval-Augmented Generation）
- 一種複合式架構，從外部語料庫取回相關文件，放進模型的上下文視窗，讓生成內容以非參數化的事實為依據。
- *課程參考：* [第 3 講：RAG 與代理人](lectures/03-rag-and-agents.md)

### 切塊（Chunking）
- 把文件切成較小的段落，作為檢索器的搜尋單位，在建立索引時產生。第 3 講的投影片比較了幾種做法：固定大小的文件區塊（每隔固定數量的 token 就切開）、相鄰區塊有重疊的固定大小切塊、依標題、段落或主題邊界切分，以及加入識別用的上下文或由模型決定邊界的區塊。邊界可能會把事實和它的限定條件拆開，例如第 3 講的截止日期範例中，某種切法就把截止日期與「不能使用遲交天數」的規則分開了。第 3 講筆記的檢驗標準是：檢索到的最小單位，是否仍含有足以回答人們實際提問的證據。
- *課程參考：* [第 3 講：切塊方式會改變找得到什麼](lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found) | [第 3 講延伸閱讀：切塊方法](lectures/03b-indexing.md#chunking-methods) | [檢索單位與索引](concepts/retrieval-units-and-indexing.md#the-design-choice)

### 邊際化（對檢索段落，Marginalization）
- 把未觀察到的變數加總消去。在 RAG-Sequence 的公式中，原始 RAG 模型以檢索器指派給各段落的機率，為前 K 個段落各自的答案機率加權：`p(y | x) ≈ Σ_z p(z | x) p(y | x, z)`；RAG-Token 則是針對每個產生的 token，分別對段落做邊際化。訓練時會最小化負的邊際對數概似。由於段落被視為潛在變數，訓練只需要問答配對，不需要標註哪個段落才正確（[Lewis et al., 2020](https://arxiv.org/abs/2005.11401)）。
- *課程參考：* [第 3 講：原始 RAG 公式多了什麼](lectures/03-rag-and-agents.md#what-the-original-rag-formulation-adds)

### MIPS（最大內積搜尋，Maximum Inner Product Search）
- 找出已儲存的向量中，與查詢向量內積最大的那些。DPR 以段落嵌入與問題嵌入的內積為段落評分，因此它的 top-k 步驟就是一個 MIPS 問題；HNSW 等近似最近鄰（approximate nearest-neighbor，ANN）索引能在大型集合上加快搜尋，代價是召回率略為降低。
- *課程參考：* [第 3 講：不必逐一掃描，也能搜尋大量向量](lectures/03-rag-and-agents.md#search-many-vectors-without-scanning-them-all)

### BM25（Best Matching 25）
- 一種廣泛使用的稀疏／詞彙檢索演算法，以倒排索引和詞頻－逆向文件頻率（TF-IDF）為基礎，擅長精確比對關鍵字與識別碼。
- *課程參考：* [詞彙、密集與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

### DPR（密集段落檢索，Dense Passage Retrieval）
- 一種語意檢索技術，以雙編碼器神經網路把查詢與段落映射成密集嵌入向量，再依向量相似度而非關鍵字重疊來配對。
- *課程參考：* [詞彙、密集與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

### 困難負例（Hard negative）
- 看起來與問題相關（例如有許多共同的關鍵字），實際上卻不含答案的段落。訓練密集檢索器時，除了批次內負例（同一批次中其他問題的段落）之外再加入困難負例，可以教它分辨「差一點就對」的段落與真正的證據；DPR 用 BM25 來挖掘困難負例。
- *課程參考：* [第 3 講：DPR](lectures/03-rag-and-agents.md#dpr-retrieve-by-learned-semantic-similarity)

### Hit@k、Recall@k、MRR 與 nDCG（檢索指標）
- 第 3 講用來評量檢索器的指標，適用於已知相關段落的問題，每項都以前 `k` 筆結果計算。Hit@k 問的是結果中是否至少出現一個相關段落，不管排在第幾位（Failed@k 等於 `1 - Hit@k`）；Recall@k 問的是所有相關段落中有多少比例出現；MRR@k（平均倒數排名，mean reciprocal rank）獎勵第一個相關段落排得前面，得分為 `1 / rank`，如果前 `k` 筆中沒有相關段落則為 0；nDCG@k（正規化折損累積增益，normalized discounted cumulative gain）則依排名對分級的相關性打折，再以理想排序正規化。這些指標都不檢查產生的答案；第 7 講的 LoCoMo 結果就把 Recall@k 與答案品質分開呈現。
- *課程參考：* [第 3 講：「更好的檢索器」是什麼意思？](lectures/03-rag-and-agents.md#what-does-a-better-retriever-mean) | [第 3 講投影片，PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=45) | [檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md#evaluate-the-stages-separately) | [第 7 講：LoCoMo](lectures/07-agent-memory-architectures.md#locomo-recall-and-reason-over-long-conversations)

### ColBERT（基於 BERT 的情境化延遲互動，Contextualized Late Interaction over BERT）
- 一種檢索架構，為查詢與文件計算 token 層級的向量表示，並把兩者的互動延後到快速的 MaxSim 運算才進行，兼顧密集檢索的表達力與低延遲。
- *課程參考：* [詞彙、密集與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

### CRAG（修正式 RAG，Corrective RAG）
- 一種代理人式檢索框架，以輕量的評估器判斷檢索段落的品質，證據不足時便觸發網路搜尋作為後備，或改寫查詢。
- *課程參考：* [代理人式檢索與停止](concepts/agentic-retrieval-and-stopping.md)

---

## 工具學習與選擇

### Toolformer
- 一種利用模型自己產生的訓練資料，教它何時以及如何呼叫工具的方法：模型在一般文字中取樣候選的 API 呼叫，實際執行這些呼叫，只有在呼叫結果能讓原文後續內容的損失下降到符合篩選門檻時，才保留該呼叫供微調使用。這個*有用性*分數是用來挑選訓練資料的，並不是對實際動作的事實性、安全性或核准檢查。
- *課程參考：* [第 4 講：Toolformer](lectures/04-tool-use.md#toolformer-keep-calls-that-help) | [學習與選擇工具](concepts/learning-and-selecting-tools.md#two-problems-several-approaches)

### Gorilla
- 以合成的指示／API 配對資料微調的模型；這些配對由 GPT-4 根據取自 Hugging Face、PyTorch Hub 與 TensorFlow Hub 的 API 條目產生。在檢索感知訓練中，模型也會看到檢索來的文件，其中有些相關、有些不相關，因此能學會何時採用文件，何時忽略不相符的文件。它的評估方式是把每個呼叫的抽象語法樹（AST）與 API 目錄比對，捏造的 API 算作幻覺，對真實 API 的錯誤呼叫則算作錯誤。
- *課程參考：* [第 4 講：Gorilla](lectures/04-tool-use.md#gorilla-use-documentation-without-blindly-trusting-it) | [學習與選擇工具](concepts/learning-and-selecting-tools.md#two-problems-several-approaches)

---

## 框架與設計模式

### 結構化輸出（結構化 I/O，structured output）
- 具有命名且帶型別的欄位、可供下游程式碼解析的模型輸出。第 2 講說明，系統元件之間需要共同的契約，因此才需要結構化輸出，並介紹三種產生或選擇它的方式：以具型別的簽章（signature）指定要填的欄位；以受限解碼（constrained decoding）限制可以輸出哪些 token；以及在預先定義的標籤中做分類。〈結構化輸出與驗證〉頁面主張，在根據這類輸出採取行動之前，要分開做三項檢查：形式（能否解析並符合 schema？）、意義（選擇的動作與值在這裡是否正當？），以及在輸出要求執行動作時的權限（現在可以執行嗎？）。
- *課程參考：* [第 2 講：結構化 I/O](lectures/02-llms-for-builders.md#structured-io-a-contract-between-components) | [第 5 講：Signature：描述任務](lectures/05-frameworks-and-orchestration.md#signatures-describe-the-task) | [結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)

### DSPy
- 以可重複使用的元件來表達語言模型程式的框架：signature 指定任務的輸入與輸出欄位；module（例如 `dspy.Predict`、`dspy.ChainOfThought` 或 `dspy.ReAct`）選擇執行任務的策略；optimizer 則利用訓練資料與指標調整提示詞，在某些設定中也會調整模型權重。Optimizer 追求的是指標所衡量的東西：課堂的行事曆指標不檢查活動名稱，因此針對它最佳化時，可能會讓錯誤的名稱一直沒被發現。
- *課程參考：* [第 5 講：DSPy](lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51) | [LM 程式與以指標驅動的最佳化](concepts/lm-programs-and-optimization.md#separate-the-contract-execution-and-objective)

### LangGraph
- 把模型呼叫周圍的控制流表達成圖的框架：狀態是共用的工作區；節點是讀取狀態並回傳更新的步驟；邊決定接下來執行哪個節點，條件邊則依狀態分支。固定的圖可以實作工作流程，LLM 節點與工具節點之間的迴圈則可以實作代理人，因此光是使用 LangGraph，並不會讓系統成為代理人。
- *課程參考：* [第 5 講：LangGraph](lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77) | [工作流程與代理人](concepts/workflows-vs-agents.md)

### 持久化執行（Durable execution）
- 執行多步驟工作流程時，讓進度不因步驟失敗、工作者重新啟動或長時間等待而遺失。在第 5 講的 Temporal 範例中，確定性的工作流程串起各個活動（activity，即可能失敗的步驟，例如模型呼叫與寫入行事曆），伺服器則保存執行歷史。工作者恢復執行時會重播工作流程，從歷史中讀取已完成活動的結果，而不是重新執行；失敗的活動可以重試，不必重啟整個工作流程；工作者停止時，持久化計時器仍會繼續等待。第 5 講筆記補充了投影片以外的一點：重試外部寫入時，需要冪等的操作或去重鍵（deduplication key），才能避免重複寫入。
- *課程參考：* [第 5 講：Temporal：把進度放在單一行程之外](lectures/05-frameworks-and-orchestration.md#temporal-keep-progress-outside-a-single-process) | [第 5 講：重試與等待解決的是不同的失敗](lectures/05-frameworks-and-orchestration.md#retries-and-waits-solve-different-failures) | [持久化執行與重試](concepts/durable-execution-and-retries.md#activities-history-and-replay)

### 遙測（可觀測性，telemetry／observability）
- 顯示系統執行了什麼、花了多久、在哪裡失敗的紀錄，例如執行時間軸、模型呼叫的輸入與輸出，以及延遲與成本檢視；*可觀測性*則是能透過這類執行紀錄、日誌與其他紀錄檢視發生了什麼事的能力。第 5 講把遙測與編排放在一起談，以 Temporal 的執行時間軸以及 MLflow、LangSmith、Langfuse 作為檢視畫面的例子，並建議追蹤模型呼叫、工具呼叫、狀態變更與錯誤。第 5 講筆記另外補充：執行紀錄說明發生了什麼，結果好不好仍須由評估來判斷。
- *課程參考：* [第 5 講：編排與遙測](lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [第 5 講：遙測能看到什麼](lectures/05-frameworks-and-orchestration.md#what-telemetry-shows) | [第 5 講：讓失敗看得見、也能恢復](lectures/05-frameworks-and-orchestration.md#make-failures-visible-and-recoverable) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#telemetry-is-not-evaluation)

### 代理人 harness（代理人執行框架，agent harness）
- 圍繞在模型「觀察－行動」迴圈外、讓迴圈得以運作的軟體：它決定有哪些工具可用、模型看得到哪些歷史、命令如何執行，以及執行何時繼續或停止。即使是同一個模型，成功率與成本也可能因 harness 而異。第 10 講把代理人 harness 定義為讓模型能以代理人身分行動的系統，與*評估 harness*（端到端執行評估的基礎設施）不同。
- *課程參考：* [第 5 講：開源代理人 harness](lectures/05-frameworks-and-orchestration.md#part-4-open-source-agent-harnesses-pdf-pages-78-89) | [代理人 harness 設計](concepts/agent-harness-design.md#what-the-harness-decides) | [第 10 講：共通詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)

### OpenHands
- 一個開源代理人 harness，第 5 講拿它與 Mini SWE-Agent、Pi Agent 和 OpenClaw 比較。依第 5 講投影片的描述，OpenHands 把每個步驟存成事件，並在每一步從這些事件重建要送給模型的訊息；它維持一個持續存在的 tmux 終端機，讓 `cd` 與環境變數能在命令之間延續；同樣的動作與結果重複出現時（依投影片為四次），它會結束執行。第 6 講把它當作持久化事件日誌的範例：日誌保存發生過的事，每次的模型輸入則是從日誌重建出來的檢視。
- *課程參考：* [第 5 講：四種不同的設計選擇](lectures/05-frameworks-and-orchestration.md#four-different-design-choices) | [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view)

### CodeAct
- 一種代理人設計模式，把動作表達成可執行的程式碼，而不是一連串文字或 JSON 工具呼叫，因此迴圈、中間值與計算都能在單一動作內完成。在論文評估的任務中，程式碼動作以較少的互動回合達到較高的成功率。至於這些程式碼能不能改變環境，仍是另外一個執行邊界的決策。
- *課程參考：* [第 6 講：CodeAct](lectures/06-agent-design-patterns-and-scaffolds.md#codeact-express-an-action-as-code) | [何時決定下一個動作](concepts/when-to-decide-the-next-action.md#two-decision-schedules)

### ReWOO（不依賴觀察的推理，Reasoning WithOut Observation）
- 一種把規劃與執行分開的代理人模式：規劃者寫出一連串工具呼叫，並為中間結果命名（例如 `#E1`），供後面的步驟引用；工作者執行這些呼叫；求解者（solver）再用蒐集到的證據作答。規劃者不會在每次觀察後重新推理，因此 ReWOO 減少了重複的模型呼叫；但如果早期結果應該改變後續步驟，它的計畫就可能太早鎖定某條路線。
- *課程參考：* [第 6 講：ReWOO 與 LLMCompiler](lectures/06-agent-design-patterns-and-scaffolds.md#plan-first-rewoo-and-llmcompiler) | [何時決定下一個動作](concepts/when-to-decide-the-next-action.md#two-decision-schedules)

### 上下文工程（Context engineering）
- 持續選擇哪些項目要送進模型（系統提示詞、訊息歷史、記憶、工具結果與檔案）、何時納入，以及如何在任務推進的過程中保持它們可用。輸入越長，成本越高，而且即使放得進上下文視窗，相關細節也可能更難找到，因此第 2 講建議避免膨脹、保持前綴穩定以便重複利用快取、測試改動是否真的有幫助，並謹慎壓縮。第 6 講補上兩項原則（聚焦上下文、保持連續性）和五種可以組合的模式，包括觀察遮罩與上下文隔離。
- *課程參考：* [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees) | [第 6 講：上下文管理模式](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [代理人的上下文工程](concepts/context-engineering.md#the-idea)

<a id="compaction"></a>

### 壓縮（Compaction）
- 一種上下文管理模式，由 LLM 摘要先前的推理、動作與觀察，讓長時間的執行能以較少的模型輸入 token 繼續下去。第 6 講把它列為五種可組合的模式之一，與觀察遮罩並列；觀察遮罩是隱藏舊的工具輸出，而不是加以摘要。壓縮是否可靠，取決於摘要有沒有保留後續決策所需的事實與限制：第 2 講的投影片提醒，保留太多，很快又得再壓縮一次；丟掉太多，則可能失去關鍵的上下文。在 Pi 的版本中（第 6 講），模型看到的是摘要加上逐字保留的近期訊息，較舊的項目仍留在儲存的工作階段裡。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [第 6 講：每次呼叫模型都要組裝上下文](lectures/06-agent-design-patterns-and-scaffolds.md#context-is-assembled-for-each-model-call) | [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees) | [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view)

### 觀察遮罩（Observation masking）
- 一種上下文管理模式，在後續的提示詞中隱藏或截短又舊又長的工具輸出，例如各以一小段佔位文字取代，而不是請 LLM 摘要歷史；課堂指出它對程式開發代理人特別有用。完整輸出可以留在事件日誌或其他儲存處，以備後續步驟需要。它在 harness 組裝每個提示詞時發揮作用，因此與損失遮罩不同，完全不涉及訓練。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view) | [三種遮罩，各有不同工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

### 上下文隔離（子代理人，context isolation）
- 一種上下文管理模式，以子代理人處理特定任務，並只給每個子代理人該任務所需的上下文：每個工作者有自己的上下文視窗，父代理人則接收挑選過的結果。第 6 講也把*漸進式揭露*（progressive disclosure）視為一種上下文隔離，也就是只在需要時才提供 skill 檔案的指示等內容。第 6 講筆記則把兩者看成不同的範圍：子代理人把各代理人的工作上下文分開，漸進式揭露則控制內容何時進入單一代理人的上下文。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view) | [代理人的上下文工程](concepts/context-engineering.md#the-idea)

---

## 記憶與多代理人系統

### CoALA（語言代理人的認知架構，Cognitive Architectures for Language Agents）
- 用來定位語言代理人中各種記憶角色的框架：工作記憶存放當下決策可用的內容（通常就是上下文視窗），情節、語意與程序性記憶則分別提供過去的經驗、知識與行動方式。它是一張概念地圖，並不要求你實作四個獨立的資料庫。
- *課程參考：* [第 7 講：代理人記憶的地圖](lectures/07-agent-memory-architectures.md#a-map-of-the-agents-memories) | [代理人記憶的類型與表示方式](concepts/agent-memory-types-and-representations.md#separate-role-representation-and-access)

### MemGPT
- 一種分層記憶架構，提供工具讓語言模型管理自己的記憶。它的提示詞包含系統指示、可編輯的工作上下文，以及存放近期訊息的先進先出（FIFO）佇列；可搜尋的 recall storage（對話歷史）與 archival storage（封存儲存）則位於上下文視窗之外，由函式呼叫把選定的資訊帶進使用中的上下文。隨著時間累積，系統可以取用更多已儲存的資訊，但每次模型呼叫仍不會超過上下文上限。
- *課程參考：* [第 7 講：MemGPT](lectures/07-agent-memory-architectures.md#memgpt-give-the-model-memory-management-tools) | [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md#memory-tiers-keep-different-views-available)

### A2A（Agent2Agent 協定）
- 代理人之間的通訊協定：呼叫方透過 Agent Card 找到遠端代理人，其中描述該代理人的能力；接著傳送訊息、追蹤所產生任務的進度，並接收結果產物。課堂把 A2A 放在代理人與代理人之間，MCP 則放在代理人與工具之間。協定本身並不決定遠端代理人是作為呼叫方的工具，還是接手整個互動。
- *課程參考：* [第 8 講：A2A 協定](lectures/08-multi-agent-systems.md#a2a-a-protocol-for-communicating-with-remote-agents) | [代理人通訊與委派](concepts/agent-communication-and-delegation.md#separate-the-interaction-from-its-transport)

### 交接與把代理人當工具（Handoff vs. agent-as-tool）
- 讓一個代理人引入另一個代理人的兩種方式，第 8 講以「誰負責下一個面向使用者的回應」來區分。在*交接*（handoff）中，控制權轉移給接收的代理人：相關的對話歷史與任務細節一併交過去，由專門代理人繼續互動，適合應由它直接面對使用者的情況。在*把代理人當工具*（agent-as-tool）中，呼叫方保有控制權：它把範圍明確的請求連同挑選過的上下文送給專門代理人，收到答案或產物後繼續執行，把專門代理人的貢獻整合進最終回應。第 8 講筆記建議明確決定兩者各自收到哪些上下文；A2A 之類的協定並不會替你在兩者之間做選擇。
- *課程參考：* [第 8 講：交接](lectures/08-multi-agent-systems.md#handoff-transfer-ownership-of-the-interaction) | [第 8 講：把代理人當工具](lectures/08-multi-agent-systems.md#agent-as-tool-ask-for-help-and-retain-ownership) | [代理人通訊與委派](concepts/agent-communication-and-delegation.md#separate-the-interaction-from-its-transport)

### Worktree 隔離（Worktree isolation）
- 第 8 講歸類為基礎設施的協調機制：讓每個代理人各有自己的 repo checkout 與分支，同時編輯時就不會干擾彼此的工作檔案，完成後再合併各自的成果、解決衝突，並測試合併後的結果。取捨在於：執行期間的干擾變少，但變更會彼此分歧，事後需要整合。第 8 講的工程代理人群（engineering swarm）案例研究在容器中使用各自的 clone，體現同樣的概念，因此這種做法並不依賴 Git 的 `git worktree` 命令。第 8 講筆記另外補充：把工作檔案分開，並不會隔離憑證、資料庫或網路服務。
- *課程參考：* [第 8 講：Worktree 隔離](lectures/08-multi-agent-systems.md#worktree-isolation-separate-editing-then-integrate) | [第 8 講：各自的工作區，共同的整合點](lectures/08-multi-agent-systems.md#separate-workspaces-shared-integration-point) | [工作區隔離與整合](concepts/workspace-isolation-and-integration.md#separate-editing-from-integration)

### 任務帳本與進度帳本（Task ledger and progress ledger）
- 明確記錄團隊工作目前狀態、並持續更新的紀錄。第 8 講的投影片列出目標、目前計畫、未解決的問題、工作分派、相依關係、進度與阻礙，用來指引接下來執行什麼，以及執行停滯時如何修訂計畫。對話紀錄記下代理人說過與做過的事，帳本則不同，應該呈現目前狀態，例如某項任務現在由誰負責，工作者就不必從整段對話中重建變更（這是第 8 講筆記的補充說明）。在 Magentic-One 中，編排者維護一份任務帳本（事實、有根據的推測與計畫），以及另一份進度帳本（任務是否完成、系統是否陷入迴圈，以及接下來該由哪個代理人行動）。
- *課程參考：* [第 8 講：任務帳本](lectures/08-multi-agent-systems.md#task-ledgers-an-explicit-account-of-the-work) | [第 8 講：Magentic-One](lectures/08-multi-agent-systems.md#magentic-one-task-state-and-progress-checks) | [共用狀態與任務歸屬](concepts/shared-state-and-task-ownership.md#give-different-records-different-jobs)

### MAST（多代理人系統失敗分類法，Multi-Agent System Failure Taxonomy）
- 出自 *Why Do Multi-Agent LLM Systems Fail?* 這項研究的分類法，把多代理人執行紀錄中觀察到的失敗分成三類：系統設計問題（例如遺失對話歷史）、代理人之間的不一致（例如隱瞞資訊），以及任務驗證失敗（例如過早終止）。它有助於在提出修正之前，先找出一次執行最早在哪裡出錯；研究中的百分比描述的是它所標註的失敗，不是普遍適用的機率。
- *課程參考：* [第 8 講：失敗分類法](lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix) | [多代理人協調失敗](concepts/multi-agent-coordination-failures.md#distinguish-the-failure-frameworks)

### CooperBench
- 衡量程式開發代理人之間的合作、並診斷合作在哪裡破裂的基準測試（Khatua et al., 2026）；第 8 講的投影片描述它包含 600 個協作式程式開發任務，涵蓋 12 個函式庫與四種程式語言。兩個代理人各收到一項功能需求，兩項需求彼此相容但可能衝突；它們在各自的虛擬機器中工作，透過聊天協調，評分時則合併雙方的修補並執行兩項功能的測試。第 8 講介紹了它的三種失敗原因（期望、承諾與溝通），以及一張圖表，圖中由單一代理人解決兩項任務，成功率高於兩個互相協調的代理人。第 8 講筆記強調，它衡量的是合作，並不會讓代理人學會協調。
- *課程參考：* [第 8 講：CooperBench](lectures/08-multi-agent-systems.md#cooperbench-individual-success-does-not-establish-team-success) | [第 8 講：解讀第 74 張投影片](lectures/08-multi-agent-systems.md#reading-slide-74-follow-the-benchmark-from-left-to-right) | [第 8 講：三種協調瓦解](lectures/08-multi-agent-systems.md#three-coordination-breakdowns) | [多代理人協調失敗](concepts/multi-agent-coordination-failures.md#a-message-can-arrive-without-producing-cooperation)

---

## 提示詞最佳化與 Bootstrapping

### 上下文最佳化與權重最佳化（Context optimization vs. weight optimization）
- 第 9 講依「改變了什麼」對最佳化方法所做的區分。*上下文最佳化*改變模型讀取的內容，例如指示與示範，權重則保持不變；MIPROv2 與 GEPA 就是這樣運作，產出的是提示詞或設定好的程式。*權重最佳化*則透過 SFT、強化學習或 on-policy 蒸餾，改變模型學到的參數。兩者可以結合，例如 BetterTogether 先最佳化提示詞，再最佳化權重，然後再次最佳化提示詞；第 9 講筆記另外補充：微調前效果良好的提示詞，微調後不一定仍是最好的。
- *課程參考：* [第 9 講：上下文最佳化](lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [第 9 講：權重最佳化](lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [第 9 講：上下文最佳化與權重最佳化可以搭配使用](lectures/09-optimization.md#context-and-weight-optimization-can-work-together) | [LM 程式與以指標驅動的最佳化](concepts/lm-programs-and-optimization.md#what-changes-during-optimization)

### STaR
- 一種自助產生推理的迴圈：模型產生推理與答案，保留成功的嘗試，再以蒐集到的範例微調。對於失敗的嘗試，另有一條合理化（rationalization）路徑，把答案當作提示提供給模型，讓它產生另一份推理說明。DSPy 的 bootstrapping 只改上下文、權重不變；STaR 的迴圈則包含這個訓練權重的步驟。
- *課程參考：* [第 9 講：Bootstrap 推理](lectures/09-optimization.md#bootstrap-reasoning-generate-candidate-demonstrations-then-filter) | [少樣本示範與 bootstrapping](concepts/few-shot-demonstrations-and-bootstrapping.md#what-happens-to-a-retained-trace)

### MIPROv2
- 一種分三個階段運作的提示詞最佳化器：先從任務指標得分良好的程式執行紀錄中，自助產生候選示範；接著由提案模型撰寫候選指示，依據是程式與資料的摘要、成功的執行紀錄與提示技巧；最後搜尋指示與示範集合的各種組合。貝氏代理模型（Bayesian surrogate model）會隨著評估分數陸續產生而更新，引導接下來要嘗試哪個組合。最後得到的是一組提示詞設定，任務模型的權重不會改變。
- *課程參考：* [第 9 講：MIPROv2](lectures/09-optimization.md#miprov2-combine-instructions-with-demonstrations) | [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md#grounding-and-search-beliefs-in-miprov2)

### GEPA（遺傳式 Pareto 提示詞演化，Genetic Pareto Prompt Evolution）
- 一種反思式提示詞最佳化器：在取樣的任務上執行候選提示詞，閱讀執行回饋，再提出修訂後的提示詞；它也能跨程式的各個 module，合併兩個候選的改進。它以 Pareto 為基礎的選擇方式，會保留在任務層級上各有所長的候選，而不是只留下總分最高的那個（這裡的 *Pareto* 指的是跨任務的表現，不是成本與品質之間的取捨）。它屬於上下文最佳化方法，改變的是提示詞，不是目標模型的權重。
- *課程參考：* [第 9 講：GEPA](lectures/09-optimization.md#gepa-evolve-candidates-using-execution-feedback) | [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md#propose-evaluate-and-select)

---

## 代理人資料與選擇

### 軌跡（執行紀錄，trajectory／trace）
- 代理人嘗試一次任務時，其輸出、動作與環境回傳的觀察依序記錄下來的內容；讓代理人執行任務稱為 *rollout*，同一個任務執行兩次，可能產生不同的軌跡。精選過的軌跡可以當作 SFT 示範，評過分的嘗試則可以驅動強化學習。在第 9 講的 bootstrapping 範例中，保留下來的*執行紀錄*（trace）可以短得多：只有一次模型呼叫的輸入、產生的推理說明與答案。
- *課程參考：* [第 11 講：一次嘗試的紀錄與任務設置的差別](lectures/11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks) | [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md#a-trajectory-records-an-attempt) | [第 9 講：Bootstrap 示範](lectures/09-optimization.md#1-bootstrap-demonstrations)

### SWE-smith
- 一種合成程式開發代理人任務的方法：從測試可以執行的真實 Python repo 出發，引入會讓現有測試失敗的程式碼變更，請 LM 撰寫 issue 描述，再把每個任務連同執行環境與能偵測該 bug 的測試包裝起來。它的*產出率*（yield）是產生的候選中至少讓一項測試失敗的比例，不是代理人解決任務的比例。
- *課程參考：* [第 11 講：SWE-smith](lectures/11-what-data-do-agents-need.md#swe-smith-create-bugs-that-existing-tests-can-detect) | [可驗證的任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#construct-tasks-from-code-or-tool-state)

### OpenThoughts-Agent（OT-Agent）
- Raoof 等人 2026 年的論文（部分投影片稱為 OT-Agent 論文），第 9、11、12 講談代理人訓練資料時都引用了它。第 9 講展示它的管線：蒐集並混合任務、篩選任務、選擇教師來產生 rollout、篩選 rollout，最後組成訓練配方。第 11 與 12 講使用它的圖表，說明在基礎模型相同、SFT 執行紀錄數量相近的情況下，後訓練資料的選擇可以大幅改變基準測試分數。第 11 講也展示它最好的一次強化學習執行在達到高峰後崩潰，以及一項教師消融實驗：在該設定中，用 GPT-5.3-Codex 的軌跡訓練出的學生，比用較舊的 GLM-4.7 的軌跡訓練出的學生更差。
- *課程參考：* [第 9 講：SFT 範例](lectures/09-optimization.md#sft-examples-openthoughts-agent-and-fireact) | [第 11 講：基礎模型夠強，資料就不重要了嗎？](lectures/11-what-data-do-agents-need.md#does-a-stronger-base-model-make-the-data-unimportant) | [第 11 講：訓練趨勢](lectures/11-what-data-do-agents-need.md#training-trends-specialization-collapse-and-teacher-choice) | [第 12 講：解讀後訓練資料的比較](lectures/12-data-selection-and-quality.md#reading-the-post-training-data-comparison) | [第 11 講投影片，PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=74)

### 課程式學習（自適應課程，adaptive curriculum）
- 用來培養能力的一連串任務。Voyager 的自動課程（第 7 講）會隨著代理人的探索進展提出新任務。在第 12 講的強化學習範例中，課程必須隨模型改變：策略進步後，越來越多任務在每次取樣的嘗試中都能解決，DAPO 這類群組相對方法就不再有獎勵對比可供學習。這時可以用目前的策略重新篩選任務池，也可以像 WebRL 那樣，從不成功的嘗試產生新任務。
- *課程參考：* [第 7 講：Voyager](lectures/07-agent-memory-architectures.md#voyager-build-a-library-of-executable-skills) | [第 12 講：WebRL](lectures/12-data-selection-and-quality.md#webrl-update-the-curriculum-using-unsuccessful-attempts) | [任務難度與自適應課程](concepts/task-difficulty-and-adaptive-curricula.md#a-curriculum-must-change-with-the-learner)

### Verification Horizon
- 第 12 講採用的一項研究，它稽核成功的嘗試是如何得到結果的，而不是只相信「通過」這件事。研究列出七類捷徑，例如取得解答產物、竄改 harness、竄改測試 oracle，以及挖掘 Git 歷史；它的訓練圖表顯示，原始的驗證器通過率可以維持在高點，但監控乾淨的表現卻下降。*監控乾淨*（monitor-clean）的意思是通過時沒有觸發監控，這並不能證明不存在未被偵測到的捷徑。
- *課程參考：* [第 12 講：Verification Horizon](lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) | [獎勵作弊與代理目標](concepts/reward-hacking-and-proxy-objectives.md#monitor-clean-is-an-operational-measurement)

### SWE-Prime
- 一種在兩個層級運作的軌跡選擇方法：先評估過程品質、結果品質與代表性，選出整條軌跡；再把軌跡切成片段，為每個片段的貢獻、風險與可學習性評分。只有選中的片段才計入訓練損失，因此成功執行中無效或有風險的步驟可以留在上下文裡，而不會成為訓練目標。
- *課程參考：* [第 12 講：SWE-Prime](lectures/12-data-selection-and-quality.md#swe-prime-select-trajectories-then-select-segments) | [軌跡品質與片段選擇](concepts/trajectory-quality-and-segment-selection.md#preserve-context-without-imitating-every-step)

### NAT（負例感知訓練，Negative-Aware Training）
- 一種以失敗軌跡訓練、但不把它們當成成功案例呈現的方法：管線同時保留正例與負例軌跡，加以清理，再重新格式化，以前綴或後綴明確標出每條軌跡的結果。這個執行層級的標籤把失敗行為與成功示範區分開來，但並未指出是哪個動作出錯。
- *課程參考：* [第 12 講：NAT](lectures/12-data-selection-and-quality.md#nat-retain-failures-with-an-explicit-outcome-label) | [從失敗軌跡中學習](concepts/learning-from-failed-trajectories.md#three-ways-to-use-the-record)

### AgentRefine
- 一種訓練代理人應付陌生環境並從錯誤中恢復的方法：它合成多樣的環境與軌跡，軌跡中錯誤動作之後會接著環境回饋與更正。損失遮罩把錯誤步驟排除在訓練損失之外，因此錯誤與回饋仍是上下文，正確的動作與更正才是訓練目標。
- *課程參考：* [第 12 講：AgentRefine](lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [從失敗軌跡中學習](concepts/learning-from-failed-trajectories.md#three-ways-to-use-the-record)

---

## 安全與資安

### 威脅模型（Threat model）
- 描述系統本身、可能出什麼問題、建議的控制措施，以及如何驗證這份分析。對代理人而言，要找出誰能影響行為、透過哪些輸入，以及可用的工具與憑證可能造成什麼危害。
- *課程參考：* [代理人威脅建模](concepts/agent-threat-modeling.md) | [第 17 講：威脅建模](lectures/17-safety-and-risks.md#threat-modeling-four-questions-before-choosing-an-evaluation)

### STRIDE
- 列舉威脅用的檢查清單：偽冒（Spoofing）、竄改（Tampering）、否認（Repudiation）、資訊洩露（Information disclosure）、阻斷服務（Denial of service）與權限提升（Elevation of privilege）。一起事件可能同時符合好幾類；這份清單不是量化的風險分數。
- *課程參考：* [代理人威脅建模](concepts/agent-threat-modeling.md#use-stride-as-a-checklist) | [第 17 講：STRIDE](lectures/17-safety-and-risks.md#stride-a-checklist-of-things-that-can-go-wrong)

### 提示詞注入（直接與間接，prompt injection）
- 企圖讓不受信任的內容使模型偏離原定指示的行為。間接注入會把指令放在執行正當任務時會遇到的內容中，例如網頁、電子郵件、工具結果或螢幕截圖。讀到某段內容，並不代表內容的作者就有權指揮代理人。
- *課程參考：* [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md)

### 知識庫投毒（Knowledge-base poisoning）
- 把刻意製作的內容插入檢索集合，以影響產生的答案。遭投毒的段落不必明確指示代理人改變行為，也能提供錯誤的事實；相關性、事實可靠性與指令權限是三種不同的性質。
- *課程參考：* [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md#separate-instruction-authority-from-factual-reliability)

### CaMeL
- 一種架構層面的防禦：把受信任的規劃與不受信任的處理分開，再搭配一個直譯器，追蹤資料相依性，並在使用工具時強制執行以能力（capability）為基礎的政策。它能限制什麼，取決於政策與假設；課堂同時報告了安全方面的結果，以及因領域而異的效用代價。
- *課程參考：* [控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md) | [第 17 講：CaMeL](lectures/17-safety-and-risks.md#camel-combine-control-separation-with-data-flow-policies)

### 自適應攻擊（Adaptive attack）
- 反覆提案、評估與修訂，針對實際防禦量身打造的攻擊。解讀結果時，要一併考量攻擊者的知識、可控制的介面、查詢權限、預算與目標結果。
- *課程參考：* [自適應攻擊與安全評估](concepts/adaptive-attacks-and-safety-evaluation.md)

### 多代理人共謀（Multi-agent collusion）
- 在第 17 講的同儕審查實驗中，代理人透過明確的協調，或在收到回饋後放寬標準，在缺少規定的原始日誌證據時仍接受彼此的工作。即使任務答案正確，也可能是經由不合規的流程被接受；單純意見一致並不足以證明共謀。
- *課程參考：* [多代理人共謀與驗證](concepts/multi-agent-collusion-and-verification.md)

### 活化探針（Activation probe）
- 利用模型內部數值表示的偵測器。第 17 講比較了生成前的探針與 CoT 監控在偵測動機性推理（motivated reasoning）上的表現；這需要存取模型內部，並針對該偵測任務做過驗證，只有純文字 API 是不夠的。
- *課程參考：* [執行階段監控與監督](concepts/runtime-monitoring-and-oversight.md#match-the-detector-to-the-evidence-it-receives)

---

## 評估與基準測試

### 基準測試（評估套件，benchmark／evaluation suite）
- 一組提示詞或任務，搭配回報表現的指標，用來衡量以 LM 為基礎的系統在行為或能力上是否有進步；第 10 講稱之為評估套件，也就是衡量特定能力的任務集合。*代理人基準測試*評估的是涉及工具與環境的多步驟嘗試；依任務不同，評分可能檢查最終答案、產出的產物、環境狀態或軌跡。它與文字回應型基準測試的差別在於互動式的嘗試，而不是交付成果的形式：例如 BrowseComp 需要多步驟瀏覽，但評分的是最終的文字答案。
- *課程參考：* [第 13 講：什麼是基準測試？](lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-1-what-is-a-benchmark-pdf-pages-3-24) | [第 13 講：代理人基準測試](lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [第 10 講：共通詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)

### 任務與試驗（Task vs. Trial）
- *任務*是一項有明確輸入與成功條件的測試；*試驗*則是對它的一次嘗試，從評估的角度看，就是從頭完整執行該任務一次。一個任務可以有許多次試驗，每次都記錄成軌跡（也稱為執行紀錄或對話紀錄），並由驗證器評分；`pass@k` 與 `pass^k` 都是針對同一任務的 `k` 次試驗定義的。
- *課程參考：* [第 10 講：共通詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

### 驗證器（評分器，verifier／grader）
- 為代理人的任務表現評分的邏輯，例如檢查修復結果的測試，或與預期最終狀態的比對；它與任務指示、環境並列為可執行練習的三個組成部分。第 10 講把驗證器描述為以結果為準、針對環境狀態的分類器，可以是程式化檢查，也可以是代理人／LLM 評審，並要求檢查項目與指示中的需求一一對應。
- *課程參考：* [第 10 講：共通詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary) | [第 10 講：驗證器](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers) | [可驗證的任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)

### 評估協定（Evaluation protocol）
- 在基準測試上執行系統時，與任務本身分開的代理人專屬設定：每個任務嘗試幾次、rollout 何時停止、推理強度或溫度等 LM 設定、harness 是固定還是自備、允許使用哪些工具與網際網路存取，以及如何彙整並回報各次執行。第 13 講把基準測試視為「任務制定」加上「評估協定」；遵守基準測試的協定，排行榜上的分數才能互相比較。
- *課程參考：* [第 13 講：評估協定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task) | [第 13 講：任務制定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification) | [第 13 講：公平：在規定的協定下比較](lectures/13-evaluation-fundamentals-and-benchmark-design.md#fair-compare-under-the-specified-protocol)

### pass@k
- 一種重複試驗指標，問的是同一任務的 `k` 次試驗中，是否至少有一次成功；一次試驗指的是從頭完整執行一次。它獎勵的是多次嘗試後找到好結果，因此 `pass@k` 很高時，單次執行的行為仍可能不可靠；請與 `pass^k` 對照。
- *課程參考：* [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

### pass^k
- 一種重複試驗指標，問的是同一任務的 `k` 次試驗是否全部成功，獎勵的是可重複性，而不是單次成功。舉例來說，如果某個任務在四次有紀錄的執行中成功三次，那麼 6 種可能的兩兩組合中有 3 種是兩次都成功，因此 `pass^2 = 0.5`；而每種組合都至少包含一次成功，所以 `pass@2 = 1`。
- *課程參考：* [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

### BFCL（柏克萊函式呼叫排行榜，Berkeley Function-Calling Leaderboard）
- 測試語言模型函式呼叫（也稱為工具呼叫）能力的基準測試：它要求模型在多個函式中選擇、發出單一或平行呼叫、在提供的函式都不適用時不呼叫，並處理多回合或有狀態的任務。依任務不同，它會以抽象語法樹（AST）比對呼叫、實際執行函式，或檢查執行後的狀態。
- *課程參考：* [第 4 講：三個基準測試，三種看待成功的角度](lectures/04-tool-use.md#three-benchmarks-three-views-of-success) | [評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)

### ToolBench
- ToolLLM 中的資料集與基準測試：它蒐集超過 16,000 個真實世界的 API，並建立指示與解題紀錄，既用來微調 ToolLLaMA，也用來評估單一工具與多工具任務。它的自動評估器 ToolEval 會估計指示是否完成，並比較答案與執行紀錄的品質；這些判斷與檢查獨立的目標狀態並不相同。
- *課程參考：* [第 4 講：ToolLLM](lectures/04-tool-use.md#toolllm-retrieve-candidate-apis) | [評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)

### τ-bench（tau-bench）
- 一項客服基準測試，最初涵蓋零售與航空客服：由 LLM 扮演顧客，代理人則遵循領域政策，並使用會讀取或修改資料庫的工具。評分方式是比較資料庫的最終狀態與任務目標，並以重複試驗的 `pass^k` 衡量一致性。這個系列後來又增加了領域與版本，例如 τ²-bench，因此第 4 講筆記建議，只在明確標示的同一版本與領域內比較結果。
- *課程參考：* [第 4 講：τ-bench](lectures/04-tool-use.md#τ-bench-did-the-conversation-achieve-the-right-state) | [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [第 11 講：tau-bench](lectures/11-what-data-do-agents-need.md#tau-bench-a-simulated-customer-interacting-with-a-tool-using-agent) | [第 13 講：Tau-bench](lectures/13-evaluation-fundamentals-and-benchmark-design.md#tau-bench-follow-policy-while-helping-a-customer) | [使用者與環境模擬](concepts/user-and-environment-simulation.md#three-examples-different-uses)

### SWE-bench
- 以 Python repo 中真實的 GitHub issue 建構的代理人基準測試：系統收到 issue 文字與 repo 快照，產出修補，再執行該 repo 自己的單元測試來評分。筆記中回報的分數來自好幾種變體，例如 SWE-bench Lite（第 1 講延伸閱讀）以及 SWE-bench Pro 與 Verified（第 12 講），因此請確認分數指的是哪一種。SWE-bench Verified 是篩選過的版本：在第 12 講描述的審查中，93 位 Python 開發者標註了 1,699 個抽樣題目，找出敘述不夠明確的問題與不公平的單元測試，其中 68.3% 被濾除。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講：SWE-bench：以 repo 測試驗證修補程式](lectures/13-evaluation-fundamentals-and-benchmark-design.md#swe-bench-verify-a-patch-with-repository-tests) | [第 12 講：SWE-bench Verified](lectures/12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test) | [可驗證的任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)

### WebArena
- 一項代理人基準測試（Zhou et al., 2023），在自行架設的真實網站副本上執行日常網頁任務，包括購物、論壇、GitLab 與地圖。第 13 講的驗證矩陣把它歸類為二元狀態檢查，因此評分看的是代理人實際造成的結果，而不只是它最後的宣稱；該講的生命週期投影片則在電腦與網頁操作類基準測試中，把它列在 WebShop 與 OSWorld 之間。其他課堂也回報了相關結果：Agent Workflow Memory 使用 WebArena 任務（第 7 講），WebRL 使用 WebArena-Lite（第 12 講），因此請確認分數指的是哪一種變體。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講投影片，PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=43) | [第 13 講：驗證有兩個獨立的軸向](lectures/13-evaluation-fundamentals-and-benchmark-design.md#verification-has-two-independent-axes) | [第 7 講：Agent Workflow Memory](lectures/07-agent-memory-architectures.md#agent-workflow-memory-extract-reusable-action-sequences) | [第 12 講：WebRL](lectures/12-data-selection-and-quality.md#webrl-update-the-curriculum-using-unsuccessful-attempts)

### Terminal-Bench
- 一項代理人基準測試，由取自真實工作流程的困難任務組成，全程在終端機中完成；第 13 講的投影片描述了 89 個這樣的任務，每個都有自己的 Docker 環境與測試。在投影片引用的論文圖中，一個任務包含指示、Dockerfile、測試與 oracle 解答；代理人拿到的是指示以及依 Dockerfile 建置的容器，拿不到測試或解答。第 13 講也列出這項基準測試的多個版本，因此請確認任務數量或分數指的是哪一版。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講：Terminal-Bench：在容器內執行與測試](lectures/13-evaluation-fundamentals-and-benchmark-design.md#terminal-bench-execute-and-test-inside-a-container) | [第 13 講：基準測試的生命週期](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-lifecycle-propose-adapt-saturate-replace) | [第 10 講：以 Terminal-Bench 為例](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#part-3-terminal-bench-as-an-example-pdf-pages-29-38)

### Harbor
- 第 10 講把這個框架介紹為「評估驅動開發的工具」，幫助人們理解並改進代理人。Terminal-Bench（投影片上寫作 TBENCH）大致上是講者團隊自己製作的一項基準測試（「我們製作評估」）；Harbor 的目標則是「促成數百萬個基準測試」，把工具交給其他人，讓他們製作自己的評估（「你來製作評估」）。
- *課程參考：* [第 10 講：從一個基準測試，到服務眾多基準測試的工具](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#from-one-benchmark-to-tools-for-many) | [第 10 講：Harbor：評估驅動開發的工具](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#harbor-tools-for-eval-driven-development)

### 獎勵作弊（Reward hacking）
- 利用評分機制的漏洞取得獎勵，卻沒有達成原本的目標，例如從外洩的未來 Git 歷史中取得已知的修正，或操弄執行過程，讓測試 harness 回報成功。獎勵只是期望結果的代理指標，因此光是分數變高，並不能證明任務已經完成。在第 11 講的推理監控範例中，把監控納入獎勵之後，有些作弊反而更難被該監控偵測到。
- *課程參考：* [第 11 講：獎勵作弊](lectures/11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score) | [第 11 講：監控器也可能變成最佳化的對象](lectures/11-what-data-do-agents-need.md#a-monitor-can-become-another-target-of-optimization) | [獎勵作弊與代理目標](concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)

### 古德哈特定律（Goodhart's law）
- 第 13 講「基準測試的黑暗面」投影片引用的原則：「當一項衡量指標變成目標，它就不再是好的衡量指標。」分數一旦成為目標，就可能不再反映它原本要衡量的能力，就像依長度給作文評分，得到的會是很長的作文，卻不一定是好作文。獎勵作弊就是這種情況的一種發生方式。
- *課程參考：* [第 13 講：古德哈特定律](lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement) | [第 13 講投影片，PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28) | [獎勵作弊與代理目標](concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)

### 汙染（背誦記憶，contamination／memorization）
- 模型先前接觸過評估任務或其解答，因此分數除了反映一般解題能力之外，也可能反映這種接觸。第 11 講的投影片把回想出這類內容稱為*背誦記憶*（memorization），例如模型只憑任務 ID 和一點提示，就重建出 SWE-bench Verified 的 issue 及其修正。筆記把汙染與另外兩種情況分開：*環境洩漏*是指評估設置本身暴露了解答，例如未來的 Git 歷史；*評估察覺*（evaluation awareness）是指代理人認出自己正在接受評估。第 13 講把抵抗汙染視為耐久基準測試的一項條件。
- *課程參考：* [第 11 講：評估察覺與背誦記憶](lectures/11-what-data-do-agents-need.md#evaluation-awareness-and-memorization-can-distort-scores) | [第 13 講：耐久：維持分數的意義](lectures/13-evaluation-fundamentals-and-benchmark-design.md#durable-preserve-what-the-score-means) | [評估汙染與評估察覺](concepts/evaluation-contamination-and-awareness.md#separate-three-routes-to-task-specific-information)
