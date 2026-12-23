# 工作流程與代理人

**課程來源：** [第 1 講：複合系統與控制](../lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)；[第 6 講：工作流程與代理人](../lectures/06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12) | [PDF 第 9-12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)

## 核心問題

下一步由誰選擇？依第 1 講的區分，工作流程（workflow）的順序由程式碼固定，代理人（agent）則讓模型決定步驟。兩者都可以把語言模型與工具、其他元件結合起來。這項區分描述的是**控制權位在哪裡**，而不是系統有沒有使用 LLM。

## 為什麼重要

如果任務有已知的路線和可重複的檢查，程式碼就能一致地執行這些決定。如果下一步取決於如何解讀模糊的證據，模型就很有用。實際系統可以結合兩種做法，並明確定義模型可以做哪些決定。

例如，事件處理系統可以用程式碼把警報分派到操作手冊、執行規定的檢查，再用模型解釋結果。如果模型提議會改變系統的動作，可以由獨立的核准步驟決定是否執行。[警報調查實務筆記](../field-notes/alert-investigation.md)介紹了其中一種實作。

這張圖說明這種混合安排；它是對課程區分的詮釋，不是課程投影片的重製：

![混合式事件處理系統：程式碼選擇 skill 並執行規定的檢查，模型解讀證據，提議的系統變更則送交人工核准。核准的變更會執行；遭拒絕的變更，以及沒有提議變更的案例，最後都會回報發現。](../resources/workflow-agent-hybrid.svg)

[PDF 擷取實務筆記](../field-notes/pdf-document-extraction.md)探討另一個決策邊界：如果擷取的資訊不確定，下一項檢查應該由程式碼規定，還是由模型根據證據選擇？它取材自實作經驗，並用簡化的教學例子說明程式碼與模型如何分擔驗證決定。

## 第 1 講的例子

[PDF 第 56 頁的投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)列出三個系統。**Agentless** 和 **AlphaCode 2** 是工作流程：步驟由程式碼固定。**SWE-agent** 是代理人：由 LLM 決定步驟。Agentless 和 SWE-agent 在同一個基準測試 SWE-bench 上評估，其中每個問題都是一個有待解決的真實 GitHub issue。[第 1 講延伸閱讀：工作流程與代理人的例子](../lectures/01c-workflow-and-agent-examples.md)逐一說明這三個來源及其結果。

## 第 5 講的 LangGraph 例子

[第 5 講的 LangGraph 一節](../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)用同一個程式庫呈現這項區分的兩邊。在它的行事曆工作流程中，有一個路由函式負責決定擷取之後是否繼續，其程式碼註解寫著「plain Python decides where to go next」（由一般 Python 決定接下來去哪裡）（[PDF 第 69-70 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=69)）。它的代理人概要則在 LLM 節點和工具節點之間循環，因此模型的輸出會協助選擇路線（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=58)）。

<a id="lecture-6s-version"></a>

## 第 6 講的版本

第 6 講第 1 部分問「控制流位在哪裡？」，並把模型、工作流程或複合 AI 系統，以及代理人放在同一道光譜上（[PDF 第 9-12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)）。[第 6 講第 1 部分](../lectures/06-agent-design-patterns-and-scaffolds.md#part-1-workflows-versus-agents-pdf-pages-1-12)會逐張說明這些投影片。

## 實務延伸：Anthropic 的定義

第 6 講介紹「Anthropic Workflow Taxonomy」（Anthropic 工作流程分類），並連結到 Anthropic 的 [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)（2024 年 12 月；[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=14)）。[組合工作流程模式](workflow-composition-patterns.md)涵蓋該分類的五種模式。這篇文章也定義了這兩個術語。它把兩者都歸在「代理式系統（agentic systems）」之下，並提出「一項重要的架構區分」：

- 「工作流程是透過預先定義的程式碼路徑來編排 LLM 和工具的系統。」
- 「代理人則是由 LLM 動態主導自身流程和工具使用、掌控如何完成任務的系統。」

文章建議「尋找最簡單可行的解法，只在必要時才增加複雜度」。如果確實需要更高的複雜度，「對於定義明確的任務，工作流程提供可預測性和一致性；如果需要大規模的彈性和由模型驅動的決策，代理人則是較好的選擇。」

## 第 8 講延伸到多個代理人

[第 8 講的開場](../lectures/08-multi-agent-systems.md#what-changes-when-we-add-another-agent)把模型、工作流程或複合 AI 系統，以及代理人，放在從簡單到複雜的尺度上，並在代理人之後加上第四個位置：多代理人系統（[PDF 第 8-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=8)）。在[它的工程群集案例研究](../lectures/08-multi-agent-systems.md#orchestration-persistent-execution-with-decentralized-task-choice)中，控制權分在兩個層級：shell 迴圈不斷啟動代理人工作階段並記錄輸出，代理人則選擇要認領哪些任務（[PDF 第 85 和 87 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=85)）。

## 與實務的連結

其他實務筆記把邊界畫在不同的地方：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#connections-to-the-course)依固定的 PM、SA、PG、QA 順序執行四個程式開發代理人，每個角色只在自己的階段內做決定：「順序放在檔案裡，判斷放在模型裡。」
- [Auditor 實務筆記](../field-notes/auditor-event-extraction.md#what-i-learned)讓模型選擇要讀取哪個欄位，因為如果只用程式碼剖析，就必須事先為每種上游事件格式寫規則。作者說明，這個選擇是因為證據隨案例而異，「而不是因為擷取的每個部分都需要移交給模型」。
- [修 bug 代理人](../field-notes/bug-fixing-agent.md#skill-files-as-bounded-instructions)用 Markdown skill 檔案規定[可重複的程序](learning-and-reusing-procedures.md#from-an-episode-to-a-reusable-method)，由代理人解讀 QA 報告並提議修正：「skill 文字會引導模型，但不會像寫成程式的工作流程那樣控制執行。」
- [hook 與 skill 比較的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#where-control-flow-lives-applied-to-rules)把控制權位在哪裡的問題，套用到程式開發代理人外掛的規則上，作者標明這是自己的延伸：每次事件觸發時，主程式都會執行 hook；skill 則只有在模型決定載入並遵循時才生效。在一次模擬執行中，模型無聲無息地略過了一個適用的 skill。它也略過了一個不適用的 skill，作者認為這是正確的；如果是依使用者字詞觸發的 hook，在那裡就會觸發。
- [Gemini LangGraph 快速入門研究](../field-notes/gemini-langgraph-research-agent.md#what-the-code-does)顯示，由模型判斷研究證據是否充分，路線、扇出和硬性迴圈上限則由程式碼定義。該筆記認為，這樣區分比把整張圖稱為「由模型控制」或「確定性」更精確。[代理人式檢索與停止](agentic-retrieval-and-stopping.md#connection-to-practice)把這個迴圈的離開條件解讀為停止規則：在該筆記的示範軌跡中，到達迴圈上限時證據仍然不足，而程式碼會像證據充分時一樣，轉到產生最終答案的步驟。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#the-two-stage-hybrid-harness-architecture)用確定性規則為部分回合分流，其餘則在有限的逾時時間內由小型模型分類，之後才把縮減後的工具集交給主模型。

這些是貢獻者的系統，不是課程例子。

## 檢查你的理解

針對你熟悉的一個系統，列出它做的三個決定。哪些固定在程式碼裡，哪些取決於模型的判斷？如果把其中一個決定移到邊界的另一邊，會發生什麼事？
