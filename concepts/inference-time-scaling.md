# 推論期擴展

**課程來源：** [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | [PDF 第 138-148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=138)

## 核心問題

什麼時候值得為單一答案花更多運算？

## 花用預算的方式

**推論期擴展**（inference-time scaling）是在回答請求時使用額外的運算，而不更新模型權重。課堂介紹了三種相關的選擇：

- **更多中間推理：** 推理模型可以在回答之前，花更多 token 思考問題。[外套的例子（PDF 第 140 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=140)說明，檢查每個百分比的基數，可以避免一個看似合理的錯誤。更多推理時間是抓出錯誤的機會，不是保證。
- **更多候選答案加上驗證器：** 產生數次嘗試，再加以測試。只有在出現好的候選答案，*而且*驗證器能辨識出來時，這麼做才有幫助。單元測試對程式碼可能有用；但薄弱的測試仍可能接受錯誤的解法（[PDF 第 145-146 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=145)）。
- **自我一致性：** 沒有外部驗證器時，取樣數條推理路徑，再彙整它們的最終答案。意見一致是一種訊號，但這些路徑可能犯同樣的錯（[PDF 第 147-148 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=147)）。

這與**推測解碼**（speculative decoding）不同（[PDF 第 136-137 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=136)）；後者的目標是透過草擬和檢查 token，更快產生目標模型的輸出。前一類技術花更多工夫改善答案；後一類則設法縮短產生答案的時間。

關於基準測試評估，[第 13 講](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task)說，評估協定必須指明每項任務有幾次嘗試、每次執行是否以回合數、時間或運算量的上限結束、採用哪些模型設定（例如推理強度），以及如何彙總各次嘗試（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。即使模型相同，這些設定也可能改變系統能達到的成績，所以課堂要求評估者遵循基準測試的預算、模型設定和每項任務的嘗試次數，否則就要說明如何偏離、為何偏離（[PDF 第 65 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=65)）。在[透明度的例子](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#transparent-show-uncertainty-and-resource-use)中，表面上某個模型的 70% 勝過另一個模型的 67%，但這三個百分點的差距落在誤差範圍內，而且分數較高的模型每項任務的成本大約是三倍（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)）；見[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="preparation-before-the-request"></a>

## 在請求之前先做準備

第 7 講補充了[休眠期運算](../lectures/07-agent-memory-architectures.md#sleep-time-compute-prepare-context-before-a-question-arrives)（sleep-time compute）：在後續問題到來之前，先處理可用的上下文，回答時再重複使用準備好的上下文（[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=58)）。這改變了運算發生的時間，而不需要更新權重。

投影片的圖測量的是每個問題平均的測試期 token 數，並不包含所有事先的準備工作。**實務延伸：** 比較總成本時，應把準備、儲存與維護、檢索，以及每次查詢的回答都算進去，並分攤到重複使用該上下文的所有問題。如果能重複使用，前期工作可能就值得；但光是回答較快，並不能證明總成本較低。來源資訊改變時，也可能需要重新準備；見[記憶更新與遺忘](memory-updates-and-forgetting.md)。

<a id="why-it-matters-for-agents"></a>

## 為什麼對代理人重要

代理人可能反覆呼叫模型。在每個步驟都增加推理或多次嘗試，會讓延遲和成本倍增；但在影響重大的決定上多花一些，可能就很值得。選擇時應考量任務出錯的代價，以及可用驗證器的品質，再以有代表性的案例測試。至於執行前檢查動作提議這個另外的問題，見[結構化輸出與驗證](structured-output-and-validation.md)。

<a id="more-agents-and-correlated-answers"></a>

## 更多代理人與相關的答案

[第 8 講](../lectures/08-multi-agent-systems.md#when-should-we-use-one-agent-or-several)補充了團隊層級的成本：溝通、重複的上下文和整合，可能抵銷平行工作的效益（[PDF 第 11-15 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=11)）。它的[從眾例子](../lectures/08-multi-agent-systems.md#reading-slide-78-three-illustrations-of-limited-diversity)說明，為什麼不同的代理人或模型名稱，並不保證會有真正不同的提案。

**實務延伸：** 重複取樣和多代理人協作是不同的設計，但兩者都需要有理由說明，為什麼額外的運算應該會改善結果。數個相同的答案，可能共用同一個沒有依據的假設。請拿完整系統與單一代理人基準線比較，檢視意見一致背後的證據，並計入溝通和驗證的成本。見[多代理人編排](multi-agent-orchestration.md)和[多代理人協調失敗](multi-agent-coordination-failures.md)。

## 與實務的連結

有兩篇實務筆記把本頁關於驗證器品質的觀點，應用到程式代理人：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-3-authority--who-is-allowed-to-say-done)把兩條管線規則對應到本頁：「只有在驗證器能分辨好壞時，第二次嘗試才有幫助」。變異檢查會刻意破壞實作，看看「測試能否區分壞掉的程式碼和能運作的程式碼」；在對抗式的一輪中，則要求第二個代理人「以獨立證據推翻每項結論，而不是加以重述」。對抗式的一輪要花費一次完整的額外派工，而作者問，是否有更便宜的檢查，能抓到這一輪所推翻的大部分結論，「或者，獨立重新推導正是重點所在？」
- [植入缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#course-connections)比較了審查代理人規則的不同版本；該審查代理人負責檢查作者的程式代理人所做的變更。實驗使用一個小型 Python repo，其中有一項待審查的變更，以及七個事先知道答案的植入問題。作者把有已知答案的植入缺陷，解讀為「那種測試用在審查者身上的小型版本」，也就是本頁所要求、以有代表性的案例進行的測試，並說這類缺陷「讓漏掉的問題可以計數」。每個版本都抓到了該變更引入的錯誤，所以這項測試無法顯示新規則是否能抓到更多。由於只有一個 repo、一個模型，每種設定只執行一到四次，作者說這項測試顯示修訂後的規則「在這裡能發揮作用，而不是效果有多大」。Repo 和審查者的原始輸出都沒有公開，結果也未經獨立查證。

這些是貢獻者的系統，不是課程範例。

[模型評分器實務筆記](../field-notes/model-grader-verification.md#1-getting-the-same-result-every-time-doesnt-make-it-right)以評分標準（rubric）說明同樣的問題。三次虛構的評分執行，都因為某個百分比而不給分，但答案其實明確寫出了那個百分比。拿判定與答案比對，就能看出這個共同的錯誤。

## 檢查你的理解

假設代理人可以對一份工具計畫嘗試五次。它的驗證器必須具備什麼條件，這五次嘗試才會比一次更有用？
