# 代理人的上下文工程

**課程來源：** [第 2 講：用於代理人的 LLM](../lectures/02-llms-for-builders.md#part-5-llms-for-agents-slides-149-173) | [PDF 第 160-173 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=160)

**其他課程來源：** [第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [PDF 第 56-75 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)

## 核心問題

代理人在每個步驟中，應該把什麼放進模型的上下文？又該省略什麼，或留到之後再檢索？

<a id="the-idea"></a>

## 核心概念

代理人的上下文可以包含指示、對話歷史、記憶、工具結果與檔案（[PDF 第 162 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=162)）。上下文工程（context engineering）就是為目前的決策，選擇並安排這些材料。它不只是寫好系統提示詞：每次工具呼叫之後，有用的資訊都可能改變。

課堂的[上下文腐化（context rot）例子（PDF 第 163-164 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)說明，為什麼只把資訊塞進視窗還不夠。歷史很長時，相關事實可能更難使用，處理成本也更高。模型為什麼能接受很長的輸入，卻仍漏掉其中的細節，請見[注意力與可用的上下文](attention-and-usable-context.md)。實務上的選擇包括：

- **選擇：** 納入目前需要的指示與證據；檢索相關記憶或檔案，而不是全部載入（[PDF 第 166-167 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=166)）。
- **順序：** 可行時，把新材料附加在穩定的前綴之後，讓快取的計算能重複使用。不要為了快取效率犧牲正確性（[PDF 第 168-169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。
- **壓縮：** 如果必須縮短歷史，就要保留下一個動作所需的事實與限制。摘要如果漏掉關鍵需求，可能會改變行為（[PDF 第 171 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=171)）。
- **評估：** 在具代表性的任務上比較不同的上下文選擇，不要假設上下文越多越好，或越少越好（[PDF 第 170 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=170)）。

課堂也介紹了**遞迴語言模型（recursive language models）**，它會檢視單一模型上下文以外的材料，並委派處理（[PDF 第 172-173 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=172)）。這是另一種設計選項，不是預設做法。

第 6 講提出上下文管理的兩項指導原則：讓上下文聚焦在目前任務所需的內容，並保持連續性，讓需求、限制、進度與有用發現能跨越多次呼叫而保留下來（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)）。它把設計選擇歸納為五種可以組合的模式：持久化事件日誌、記憶卸載、壓縮、觀察遮罩與上下文隔離（[PDF 第 61-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)）。這些模式如何改變送達模型的內容，同時仍可保留原始紀錄，請見[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)描述了一種做法：由程式碼選擇已知的 skill，並把已知參數值往後傳遞，而不是讓模型從不斷增長的歷史中重新拼湊。這是減少依賴模型記住每個細節的一種方式；它是實務上的觀察，不是課堂的主張。

[CLI 設定實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述一個網頁應用程式：在本機開發時，送達模型的內容「有兩個作者：應用程式撰寫提示詞，CLI 則加入我的個人設定」。應用程式自己的日誌只記錄它送出的提示詞，加入的設定則出現在 CLI 的工作階段對話紀錄中：「是檢查組合完成的上下文，而不是程式碼送出的提示詞，才找到了這個缺口。」

在[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md#a-loading-budget)中，設計固定了哪些檔案永遠在上下文中，哪些按需載入；但它預期每次新對話都會有的精簡記憶檔，其實從未自動載入。作者的結論是，「假設會發生的注入，應該對照 harness 來驗證」。作者改用每個專案的交接檔案，供下一個工作階段閱讀；其中一個檔案後來拆開，原因是「舊的進度快照開始讓新的工作階段混淆」，而作者為它們寫下的第一條明確規則，就是不要納入逐項進度與逐檔改動等細節。

[OpenWrt 目錄選擇實務筆記](../field-notes/openwrt-directory-selection.md#approach-and-evidence)描述作者如何事先準備寫程式助理的上下文：指示檔說明，在以 OpenWrt 為基礎的 SDK 中，哪些目錄要讀、哪些要跳過；有些目錄則以簡短摘要取代完整內容，只有當助理處理那裡的檔案時才附上摘要。作者對每個問題都使用同一份讀取與跳過清單，並思考它是否應依問題類型而變：「對某類問題來說是雜訊的目錄，可能藏有另一類問題所需的證據。」

[程式碼庫規格實務筆記](../field-notes/code-specs-for-agent-assisted-development.md#case-2-add-firmware-locks-without-specifications)回報一個沒有規格的案例：代理人在加入韌體鎖時，沒有重複使用既有的 mutex 介面，而是建立了第二套鎖服務。作者現在讓代理人維護模組規格，供人與代理人在閱讀程式碼之前先看；他認為規格也許能讓代理人先讀到既有介面，但筆記標明這個替代方案尚未測試。筆記也補充，規格可能遺漏條件，而本頁同樣指出，壓縮摘要也有這項風險。作者提醒：「過時或未經檢查的規格，可能比完全沒有規格，更讓人與代理人產生錯誤的信心。」

[使用者故事邊界實務筆記](../field-notes/user-story-and-engineering-change-boundaries.md#lessons-and-trade-offs)問道，AI 輔助開發工具在提議工單或 pull request 之前，應該收到什麼上下文。在某個故事中，工具似乎依三個可見的產品區域來劃分工作，但這些區域共用部分計算與業務規則。作者會提供多個區域共用的規則、讀取或顯示同一狀態的畫面，以及必須一起變更的實作部分，並由人確認改動邊界。這項提議尚未測試，而且筆記只是一位工具使用者的事後記述，不是由工具開發者撰寫。

## 延伸閱讀

[Route Context Just in Time](https://github.com/lopopolo/harness-engineering/blob/trunk/docs/just-in-time-context/README.md) 是外部實務工作者的觀點，不是 Stanford 課程教材。它談到把 `AGENTS.md` 當成地圖、分階段提供上下文，以及讓工作者自行發現下一層，說明小型起始上下文如何在需要時，把代理人引導到相關文件。文章後段的上下文策展 sidecar 與發布控管，屬於超出第 2 講的進階設計提議。

## 檢查你的理解

代理人有很長的工具結果歷史，但只有一項結果與下一個決策有關。你會把什麼留在即時上下文中？又有什麼可以保留為可檢索的內容？無論如何壓縮，哪些需求都必須保留？
