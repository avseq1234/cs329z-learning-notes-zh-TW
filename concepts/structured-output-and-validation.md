# 結構化輸出與驗證

**課程來源：** [第 2 講：用於代理人的 LLM](../lectures/02-llms-for-builders.md#part-5-llms-for-agents-slides-149-173) | [PDF 第 151-159 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=151)

## 核心問題

如果模型回傳有效的工具呼叫或 JSON 物件，就可以放心使用嗎？

<a id="three-distinct-checks"></a>

## 三種不同的檢查

複合系統的元件之間需要**契約**：有哪些欄位、型別是什麼，以及每個欄位代表什麼。課堂說明了幾種產生或選擇結構化輸出的方式：[有型別的簽章](lm-programs-and-optimization.md#separate-the-contract-execution-and-objective)、受約束解碼與分類器（[PDF 第 153-158 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=153)）。它們提供的保證不能互換。有型別的簽章描述想要的欄位；受約束解碼可以在生成時強制格式；分類器則從定義好的標籤或候選中選擇。

對輸出採取行動之前，要分開問這些問題：

1. **形式：** 程式能否解析？是否符合 schema？
2. **意義：** 在這個情境中，選擇的動作與值是否合理？數值欄位可能型別正確，值卻錯誤。
3. **權限：** 即使值有效，現在允許執行這個動作嗎？有些動作需要人工核准的邊界。

[工具呼叫例子（PDF 第 159 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=159)說明了前兩種檢查為何必要。第三種則是依動作風險所做的系統設計選擇，JSON schema 無法自行決定。[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md#separate-the-layers)把模型的工具呼叫請求，與檢查並執行它的宿主應用程式分開。

![退款示意例子：$1,000 的退款工具呼叫通過形式與意義檢查，但停在權限檢查，因為超過 $500 的退款需要人工核准。](../resources/concepts-visualization/structured-output-and-validation.gif)

[第 4 講的 AST 檢查](../lectures/04-tool-use.md#check-the-calls-structure-not-just-its-appearance)說明，光能解析還不夠：把呼叫的抽象語法樹與 API 目錄比對，可以檢查它是否使用真實介面與必要引數，所以呼叫可能是有效的 Python，卻仍然失敗（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=43)）。第 4 講用這種比對在評估中衡量幻覺；它不是在執行階段授權動作的檢查。


## 與實務的連結

在[警報調查系統](../field-notes/alert-investigation.md)中，調查節點會回傳工作流程專屬的結構化輸出。由程式實作的驗證器檢查提出的值，工作流程再把計畫呈現給人並等待核准，最後才由程式實作的執行節點改變系統。這是個人經驗，與課程例子分開。

[OCR 到 ERP 實務筆記](../field-notes/ocr-to-erp-validation-gates.md)描述一個擷取器，它會回傳格式良好的欄位，但沒有逐欄位信心分數。服務端程式碼為部分金額推導第二個值，例如把支票上的大寫金額轉成數字；用戶端程式碼再把其中一些與模型的值比較。機器人讀取的排除標記決定權限，但有些占位的替代值通過了該標記，警告卻只寫進日誌。這是貢獻者對單一交付專案的經驗，不是課程例子。

其他實務筆記也使用同樣的三種檢查：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#connections-to-the-course)事後把寫程式管線的規則對應到形式、意義與權限。測試必須先證明會失敗（形式）；整套綠燈只視為需要驗證的主張（意義）；主執行緒會重新驗證並提交，不接受子代理人自行回報的數字（權限）。
- [修正錯誤的代理人](../field-notes/bug-fixing-agent.md#tiered-confidence-and-handoff)只有在即時部署檢查通過時，才會不經人工就提交修正。即使修正的形式與意義看起來都正確，仍由證據強度決定代理人能否自行行動。同一篇筆記描述了一次意義層次的失敗：「代理人的輸出形式正確，卻指向錯誤的元件。」
- [Auditor 實務筆記](../field-notes/auditor-event-extraction.md#what-i-learned)檢查形式，也檢查部分意義，例如 `fileid-123` 是否為檔案 ID，而不是看起來相似的主機識別碼。它目前還沒有以程式實作的意義檢查：「欄位有填，並不能證明記錄的活動正確。」
- [非確定性代理人測試筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)有執行階段的形式檢查與人工確認關卡，「卻沒有真正的意義關卡」。錯誤的帳號 ID 在執行階段仍可能通過，因為依據檢查只會對照敘述與工具回應。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#2-heuristic-tool-exposure-vs-mutation-authorization)區分開放工具與授權改動。即使是筆記中的反例「我不想記帳」（拒絕記錄支出），關鍵字規則也可能開放記帳工具，所以會改變狀態的動作必須等使用者確認預覽卡片。
- [失效關閉的記憶批評者實務筆記](../field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)以批評者把關記憶寫入，並問道，如果批評者沒有回傳可用的判定，應該允許什麼：「批評者是意義檢查；我的解讀是，檢查失敗是第四種狀態，而決定它允許什麼，是權限問題。」
- [hook 與 skill 的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-the-hook-sits-relative-to-a-tool-call)把程式開發代理人外掛中的兩條 hook 規則，對應到意義與權限，並註明這個對應是作者的看法，不是課程內容。外掛的機密掃描是以程式碼執行的意義檢查，因為「寫入內容可能格式良好，卻仍包含不該寫入的東西」；它範圍狹窄，只認得已知金鑰格式，但具有確定性。執行 `DROP TABLE` 前先詢問使用者的 hook 則是權限檢查，它「把決定權從模型移給人」。
- [模型評分器實務筆記](../field-notes/model-grader-verification.md)把這些檢查套用到評分器的回覆。評分程式即使能讀取每個欄位，仍可能為評分標準的某個項目給錯分。由人決定哪些錯誤需要審查。

## 檢查你的理解

某個工具呼叫的欄位與型別都正確，卻使用了錯誤的服務識別碼。哪一種檢查失敗了？光有人工核准，能取代以程式檢查該識別碼嗎？
