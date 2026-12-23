# 可驗證的任務與環境合成

**課程來源：** [第 11 講：合成任務與環境](../lectures/11-what-data-do-agents-need.md#part-6-synthesized-tasks-and-environments-pdf-pages-46-51) | [PDF 第 47-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=47)

**其他課程來源：** [第 10 講：範例任務](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#anatomy-of-an-example-task)與[撰寫任務](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#part-5-writing-tasks-pdf-pages-43-54) | [PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)與[第 43-53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)

**其他課程來源：** [第 12 講：任務有效性](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34) | [PDF 第 15-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)

**其他課程來源：** [第 13 講：任務形式化與評估協定](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification) | [PDF 第 32-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)

## 核心問題

如何建構任務、可執行的環境與檢查器，讓代理人得到有用的練習？

<a id="three-components-make-an-executable-exercise"></a>

## 三個元件構成可執行的練習

| 元件 | 程式設計的例子 | 工具使用的例子 |
| --- | --- | --- |
| **任務指示** | 描述要修復的 bug。 | 描述想要的訂單更新。 |
| **環境** | 具備相依套件與可執行工具的 repo。 | 工具介面背後的資料庫。 |
| **驗證器** | 能偵測 bug 並檢查修復的測試。 | 與預期的最終狀態比較。 |

指示說明目標；環境提供動作與觀察；驗證器評判結果。光是產生一則 issue，既沒有可執行的任務，也沒有結果檢查。設定一旦建構完成，就能產生許多 [rollout](agent-trajectories-and-loss-masking.md)。

第 10 講用一個範例任務呈現同樣的三個部分：指示要求根據 2D 示意圖產生 3D 模型檔案（STEP）；Dockerfile 建立包含該示意圖的容器；測試則檢查產出物件的性質，而不是代理人如何產生它（[PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)）。關於撰寫任務，它的指引要求：指示要完整明確，但簡潔自然；環境要盡可能模擬正式使用情境；驗證器的檢查要與指示中的要求一對一對應（[PDF 第 45-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=45)）。它介紹的任務格式還包含一支解答腳本（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)），後面的投影片則說，解答是用來為驗證器與環境除錯的（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=53)）。

<a id="construct-tasks-from-code-or-tool-state"></a>

## 從程式碼或工具狀態建構任務

第 11 講說明三種做法：

- **SWE-smith：** 引入會破壞既有測試的程式碼改動、撰寫 issue 描述，再把任務與執行環境包裝在一起（[PDF 第 48-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=48)）。
- **R2E-Gym：** 使用 commit、產生的測試，以及從程式碼改動反向翻譯而成的問題描述，建立可執行的任務（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=50)）。
- **AgentScaler：** 以模擬資料庫與涉及相依呼叫的任務，建立有狀態的工具使用環境（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=51)）。真實的 API schema 用來定義介面，並不表示會呼叫正式環境的服務。

在程式設計任務中，**由失敗轉為通過的測試（fail-to-pass tests）** 在有 bug 的版本上會失敗，修復後則會通過。針對既有行為的檢查有助於偵測回歸。在工具使用任務中，即使代理人的最終訊息聽起來正確，比較最終狀態也能揭露寫入失敗。執行紀錄檢查與狀態檢查回答的是不同的問題，請見[評估工具使用](evaluating-tool-use.md)。

## 區分收集指標與代理人表現指標

SWE-smith 的**產出率（yield）** 是指產生的候選中，至少破壞一項測試的比例，不是代理人解決任務的比例。同樣地，每個產生候選的成本，不一定等於每個保留任務的成本。下游基準測試的表現衡量的又是另一個階段。

**實務延伸：** 可重複的驗證器讓收集獎勵成為可能，但只涵蓋它所檢查的條件。在把高獎勵解讀為廣泛的正確性之前，先驗證任務設定與檢查器的涵蓋範圍。請見[獎勵作弊](reward-hacking-and-proxy-objectives.md)與[使用者與環境模擬](user-and-environment-simulation.md)。

<a id="validate-acceptance-criteria-and-execution-controls"></a>

## 驗證驗收標準與執行對照

第 12 講把「產生可執行的任務」與「檢查獎勵是否有意義」分開：

- **公平的要求：** SWE-bench Verified 找出一些測試，它們要求的細節並未出現在可見的請求中。正確的替代實作，不應該只因為與某個沒有明說的參考細節不同就失敗（[PDF 第 15-18 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)）。
- **分層驗證：** APIGen 檢查格式、執行，以及語意上是否符合請求。單憑可以執行，並不能證明呼叫完成了要求的任務（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=19)）。
- **執行對照：** CodeMidas 要求在全新的容器中，尚未解決的起始設定必須失敗兩次，參考解答必須通過四次；接著在 rollout 之後檢查洩漏與驗證器的判定（[PDF 第 20-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=20)）。這些對照能排除特定缺陷，但不能證明驗證器是完整的。

有效性與[難度](task-difficulty-and-adaptive-curricula.md)是兩回事：值得信任的任務，對目前的訓練方法來說，仍可能產生沒有資訊量的結果。

## 可執行的任務仍需要評估條件

第 13 講把請求、環境與驗證規則稱為**任務形式化（task formulation）**。可執行的練習本身並未指定代理人能嘗試幾次、停止上限、模型設定、允許的存取權，或如何彙整各次執行。這些屬於**評估協定（evaluation protocol）**（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。

同一個建構出來的任務，視用途而定，可以用於訓練練習，也可以用於保留評估。有了驗證器，就能算出分數；但這不會自動讓分數成為公平的比較，也不能確立[基準測試品質](benchmark-quality-and-lifecycle.md)。兩者的區別請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)。

## 與實務的連結

在模型訓練之外，有七篇實務筆記應用了本頁「任務、環境與驗證器」的組合，以及「驗證器只涵蓋它所檢查的條件」這個觀點：

- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#example-a-missing-rental-property-field)解讀一個已公開的迴圈，它把經審查的從業人員更正，轉化成給程式開發代理人的有界線任務；每項任務都附上「有代表性的輸入、預期輸出、執行紀錄、程式碼與驗證指令」，並放在與唯讀正式環境證據分開的 worktree 中。作者補充，預期輸出與評分規則本身也必須經過驗證，而作者並未檢視過該未公開的實作。
- [植入缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#the-fixture)在一個退款功能的小型 Python repo 上測試審查者規則，其中植入「事先已知答案的問題」，並讓每個審查者使用相同的模型與提示詞及唯讀權限，以便計算每次漏掉的問題。每個版本的規則都抓到了新引入的 bug，因此這組測試素材無法顯示新規則是否能找到更多。
- [影片產物實務筆記](../field-notes/agent-video-artifact-validation.md#proposed-regression-tests-not-yet-established-as-a-benchmark)提議一組測試素材，為原本有效的雙軌剪輯加入整體偏移，並由評分器解析序列化後的輸出專案；「即使代理人的規劃紀錄聲稱剪輯正確」，也要判為失敗。這些測試只是提議；作者尚未在不同代理人、剪輯軟體或影片上測量。
- [非確定性代理人測試實務筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)檢查正式環境維運代理人的工具呼叫、答案相關性，以及是否以工具回應為依據，但「沒有人檢查最終系統狀態是否正確」。以 0.5 為門檻的離線部分給分評分，仍可能讓單一錯誤的帳號 ID 通過；最終狀態比較則在規劃中。
- 在[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-1-shape--did-the-test-really-fail-first)中，作者同事設計的管線要求負責實作的代理人在寫程式前，先重跑 QA 的新測試，而且測試必須因斷言失敗或缺少符號的匯入錯誤而失敗：「環境錯誤不算紅燈。」變異檢查會破壞正式程式碼，以確認測試能分辨壞掉與正常的程式碼；不過作者指出，隨機破壞的那一行，可能位於新測試根本到不了的路徑上。
- [警報調查實務筆記](../field-notes/alert-investigation.md#current-review-and-next-step)計畫從人工標記的失敗建立評估案例，分別檢查證據與參數、分析，以及建議動作的依據。如果順序不影響正確性，任何有效的工具呼叫順序都會被接受；而且「如果現有證據無法確定，案例就不應要求完美的修正」。目前還沒有建立任何案例。
- [參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#course-connections)檢視一份文件擷取的參考表，其中預期的結束日期來自來源文件沒有說明的商業規則。作者把它與第 12 講的 SWE-bench Verified 測試比較，該測試要求的措辭是「在代理人沒有收到的 PR 討論中決定的」；作者的結論是，任務必須先說明是否包含這條填補規則，以及擷取器可以使用哪些來源，才能為輸出評分。

這些是貢獻者的實務筆記，不是課程範例。

## 檢查你的理解

語言模型產生了令人信服的 issue 描述，但相依套件無法安裝，測試也從未執行。缺少了什麼？如果代理人聲稱資料庫更新成功，哪一項獨立的狀態檢查可以驗證這個說法？
