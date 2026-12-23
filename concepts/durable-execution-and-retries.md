# 持久化執行與重試

**課程來源：** [第 5 講：編排與遙測](../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [PDF 第 95-117 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)

## 核心問題

多步驟的工作流程遇到呼叫失敗、工作者重新啟動或長時間等待時，要如何繼續下去，而不必重做每個已完成的步驟？

<a id="activities-history-and-replay"></a>

## 活動、歷史與重播

課堂的 Temporal 範例把**工作流程**（workflow）和**活動**（activity）分開：前者串接步驟並決定順序，後者執行可能失敗的工作，例如模型呼叫和寫入行事曆（[PDF 第 95-98 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=95)）。工作者執行任務，伺服器則保存佇列和執行歷史。如果某個工作者停止，另一個工作者可以從那份歷史重建進度。

這種重建稱為**重播**（replay），並不是要重新執行每個外部動作。工作流程程式碼在重播時，必須做出相同的排程決定；已完成活動的結果則從歷史讀取。非確定性的工作，例如 LLM 呼叫和外部 I/O，應該放在活動中（[PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)；[Temporal 的工作流程文件](https://docs.temporal.io/workflow-definition)）。

**重試**（retry）解決的是另一個問題：活動本身失敗或逾時。示範中，一個不穩定的表情符號選擇活動持續重試，直到第三次嘗試成功（[PDF 第 107-111 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=107)）。重試不會讓不好的模型答案變好。對於會改變系統的活動，呼叫者可能不知道逾時的那次嘗試是否已經生效。請使用冪等（idempotent）的操作或穩定的去重鍵，讓重試不會造成重複的影響（[Temporal 的冪等性指引](https://docs.temporal.io/glossary#idempotency)）。

穩定的去重鍵，讓執行寫入的服務能辨認出每次重試都是同一個請求：服務把鍵與它建立的活動行程一起記錄，相同的鍵再次出現時，就回傳那筆行程。在呼叫端保存「已完成」旗標則做不到這一點，因為如果行事曆已接受行程之後嘗試才逾時，旗標就永遠不會寫入。投影片在沒有鍵的情況下重試 `add_to_calendar`（[PDF 第 101-102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=101)）。這一段和以下範例，描述的是從 Temporal 文件得出的工程意涵，不是課堂的主張。

<details>
<summary>範例：在課堂的行事曆活動中，鍵該放在哪裡</summary>

[Temporal 的 Activity 文件](https://docs.temporal.io/activity-definition#idempotency)指出，冪等鍵「是由你從 Activity 呼叫的服務來落實，而不是由 Activity 本身」，並建議結合 Workflow Run ID 和 Activity ID；它們在各次重試之間保持不變，但在不同的工作流程執行之間會不同。活動不必改變函式簽章，就能建立這個鍵：

```python
@activity.defn
def add_to_calendar(details: dict, emoji: str) -> str:  # PDF 第 101 頁
    info = activity.info()
    key = f"{info.workflow_run_id}-{info.activity_id}"
    # idempotency_key 是假設的參數：投影片沒有展示 tinycal 的 API
    tinycal.add_event(**details, emoji=emoji, idempotency_key=key)
    return "added to calendar"
```

[PDF 第 102 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=102)上工作流程對 `add_to_calendar` 的呼叫不變。在服務端，由行事曆或負責寫入的包裝層使用這個鍵。它必須在同一個步驟中檢查並記錄鍵，因為重試開始時，逾時的那次嘗試可能還在執行：

```text
鍵已記錄   -> 不再寫入；回傳現有的行程
鍵尚未記錄 -> 寫入行程並記錄鍵
```

投影片沒有顯示示範用的行事曆本身是否會去重。

</details>

[提醒範例（PDF 第 113-117 頁）](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=113)展示了**持久計時器**（durable timer）：工作者在等待期間停止，工作流程仍維持執行中的狀態，之後由工作者恢復它，不必為了還原狀態而重複已完成的模型呼叫。

## 與實務的連結

[警示調查工作流程](../field-notes/alert-investigation.md)在執行會改變系統的動作之前，會暫停等待人類核准。這帶來兩個不同的設計問題：如何在重新啟動後保留待處理的核准，以及如果失敗之前已經開始執行，如何避免重複動作。該實務筆記並沒有說這個系統使用 Temporal；課堂的持久化執行模型有助於釐清這些問題。執行紀錄和結果檢查，見[評估工具使用](evaluating-tool-use.md)；如何測量重試和復原是否有效，見[評估長時間執行的代理人任務](evaluating-long-running-agents.md)。

[狀態不明的派工逾時實務筆記](../field-notes/ambiguous-agent-dispatch-timeout.md#lessons-and-trade-offs)從呼叫端的角度，讓重複執行的疑慮變得具體：呼叫者回報逾時，而同一段任務提示詞在兩個重疊的代理人工作階段中執行。作者無法查證第二個工作階段是由什麼啟動的；它與逾時後重送之間的關聯「仍是假設」。作者把逾時視為「關於**等待邊界**的觀察，不一定說明了邊界之外的工作狀態」，並提議使用穩定的操作識別，搭配可單獨查詢的受理收據。筆記把這標示為設計意涵，不是事件中的系統已實作的功能；並指出，如果只用提示詞文字去重，會擋下刻意的重新執行。

[測試非確定性代理人的實務筆記](../field-notes/testing-non-deterministic-agents.md#observability-two-telemetry-stacks-and-the-layer-i-never-wired-up)描述了一個模型包裝層：如果呼叫回傳空白或格式錯誤的回合，最多重試三次；作者把這兩種情況都視為伺服器端的隨機不穩定。空白回合「在每一層看起來都像成功」，所以只有檢查回傳的內容，才能觸發那次重試。空白回合是單純重試的例外：作者追查出它們源自前一個函式呼叫回合，並回報原封不動地重新發出同一次呼叫，約有 76% 的機率還是空白，因此改由包裝層重新產生那個函式呼叫回合，使空白率降到約 4%。該筆記沒有描述持久化執行引擎，但這個設計針對失敗的模型呼叫回答了本頁的問題：只重新產生模型輸出，而「工具不會重新執行」，並重複使用其快取的回應。

## 檢查你的理解

一個寫入行事曆的活動，在行事曆接受行程之後、工作者收到確認之前逾時。造成重複風險的會是工作流程重播，還是活動重試？你會在寫入行事曆的邊界上改變什麼？
