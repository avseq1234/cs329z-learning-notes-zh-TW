# 工具介面與執行邊界

**課程來源：** [第 4 講：標準介面](../lectures/04-tool-use.md#part-4-standard-interfaces-pdf-pages-47-56) | [PDF 第 47-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=47)

## 核心問題

模型提議一次工具呼叫時，由什麼描述這個工具、由誰執行，又由誰決定是否允許？

<a id="separate-the-layers"></a>

## 把各層分開

| 層 | 作用 | 範例 |
| --- | --- | --- |
| **後端 API** | 在服務上執行操作。 | 天氣 REST 端點回傳目前的天氣狀況。 |
| **給模型看的工具定義** | 描述一項可呼叫的操作及其引數。 | `get_weather` 接受 `city` 字串。 |
| **主機應用程式** | 公開選定的工具、檢查提議的呼叫、加以執行，並把結果回傳給模型。 | 主機檢查引數之後，呼叫 `get_weather`。 |
| **MCP 用戶端與伺服器** | 在主機與公開工具的伺服器之間，提供標準的探索與呼叫途徑。 | `tools/list` 描述工具；`tools/call` 呼叫工具。 |

這些層可以並存：MCP 伺服器可能透過呼叫 REST API 來實作 `get_weather`。模型產生的函式呼叫是**請求**，不是操作已經執行的證據。主機決定模型可以請求什麼；執行路徑和服務則決定實際發生什麼。工具的名稱、描述和 schema 有助於模型選擇並填寫呼叫，但 schema 有效，並不能證明這次呼叫是恰當的或經過授權的。形狀、意義和權限是三項分開的檢查，見[結構化輸出與驗證](structured-output-and-validation.md)。關於描述和結果如何讓工具好用，有一篇外部文章的觀點，見[讓工具易於理解、便於操作](tool-legibility.md)。

<a id="where-agent-skills-fit"></a>

## 代理人的 skill 屬於哪一層

以下是與[警示調查實務筆記](../field-notes/alert-investigation.md)相關的**實務延伸**，不是第 4 講投影片的主張。代理人的 skill 提供針對任務的指示：要執行哪些檢查、收集什麼證據，以及如何解讀結果。MCP 則提供探索和呼叫能力的介面。Skill 可以引用透過 MCP、應用程式直接整合或其他介面公開的工具。Skill 不必是 MCP 伺服器，而使用 MCP 也不會自動驗證指示或授予權限。

在警示調查系統中，程式碼為已知的警示選擇 skill，並處理確定性的步驟。模型則解讀回傳的證據。由哪個工具介面承載檢查，和由誰選擇該檢查，是兩個分開的選擇；見[工作流程與代理人](workflows-vs-agents.md)。

## 與實務的連結

[Hook 與 skill 對照的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-the-hook-sits-relative-to-a-tool-call)描述了一個程式代理人外掛，它加上由主機執行的檢查：`PreToolUse` hook 會在「模型提議與執行之間」檢視提議的 shell 命令或檔案寫入。它可以允許呼叫、擋下呼叫並把原因回傳給模型，或者詢問使用者（僅限 Claude Code）。這類 hook 為主機的權限層增加規則，而[代理人 harness 設計](agent-harness-design.md#what-the-harness-decides)把權限列為 harness 的設計選擇之一。相較之下，skill 是由模型決定是否載入並遵循的指示；作者稱之為「一種上下文機制，而不是強制機制」。這是貢獻者的系統，不是第 4 講投影片的主張。

## 存取、授權與揭露是分開的

**其他課程來源：** [第 17 講：GitHub MCP 漏洞利用](../lectures/17-safety-and-risks.md#github-mcp-exploit-repository-content-crosses-into-authority) | [PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=4)和[架構層面的防禦，第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=53)。

工具的憑證可以讓一項操作在技術上可行，但不代表它適合使用者的任務。在 GitHub 的例子中，攻擊者控制的 issue 文字，把私有資料的讀取和一次公開寫入都導向攻擊者要的方向。工具結果通道承載了這次攻擊；它並不會授權給 issue 的作者。

要區分三件事：憑證是否允許存取、請求的操作是否經過授權，以及得到的資訊是否可以揭露給目的地。參數有效或讀取成功，都不能確立後兩者。關於對執行和資訊流動的限制，見[控制流與資料流防禦](control-flow-and-data-flow-defenses.md)；關於回傳的內容如何試圖取得權限，見[提示詞注入與信任邊界](prompt-injection-and-trust-boundaries.md)。

## 檢查你的理解

某個 MCP 伺服器公開了 `post_grade` 工具，其引數符合 schema。哪個元件可以決定是否呼叫它？哪個系統執行成績更新？執行之前還有哪些檢查要做？
