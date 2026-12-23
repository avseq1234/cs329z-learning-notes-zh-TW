# skill 分層：從單一工作流程檔案，到分開的階段與 skill

**貢獻者：** [Ackerman666](https://github.com/Ackerman666)

**來源類型：** 個人經驗

**證據依據：** 比較我把工作流程 skill 拆成多層之前和之後的 Markdown 檔案。我檢查了階段步驟和 skill 規則存放在哪裡，以及檔案如何互相引用。圖解經過簡化。這項分析只使用文件內容。我沒有為了這次比較而執行任務或量測結果。

**課程連結：** [學習與重用程序](../concepts/learning-and-reusing-procedures.md)；[上下文工程](../concepts/context-engineering.md)。

## 案例與背景

我最初把主要的開發工作流程階段都放在同一個 `SKILL.md` 檔案中，包括釐清需求、設計、規劃和實作。

這個版本已經會引用外部 skill，但入口檔案仍然含有許多階段細節。例如，它選擇了 Grilling skill，接著又指定如何提問和等待回答；它選擇了 Planning skill，接著又列出詳細的計畫要求。

這個檔案有三項責任：**提供階段入口、定義階段步驟，並指定部分 skill 的方法。** 工作流程變大時，入口檔案也可能跟著變大。引用的 skill 改變時，也必須檢查工作流程中的指示。

於是我做了兩項變更。第一，把每個階段移到獨立的檔案。第二，把詳細方法留在被引用的 skill 裡。

## 做法與證據

### 之前：主要階段共用一個檔案

下圖簡化了先前的 SKILL 檔案結構，列出四個階段，方便和後來的版本比較。這些階段已經會引用外部 skill，但主要指示仍留在入口檔案中。

```mermaid
flowchart TB
  subgraph O["單一 SKILL.md"]
    A["需求階段<br/>提問與釐清規則"]
    B["設計階段<br/>設計步驟與文件要求"]
    C["規劃階段<br/>任務拆解與計畫要求"]
    I["實作階段<br/>TDD、程式碼規範與驗證"]
  end
  A -.引用.-> G["Grilling skill"]
  B -.引用.-> D["Design skill"]
  C -.引用.-> P["Planning skill"]
  I -.引用.-> T["TDD skill"]
  I -.引用.-> R["Coding standards skill"]
```

<a id="after-each-layer-has-a-separate-responsibility"></a>

### 之後：每一層各有不同責任

在後來的版本中，入口層用主要的 `SKILL.md` 列出各階段及其檔案。階段層把詳細的階段指示放在各自的 Markdown 檔案。每個階段再引用 skill 層中它需要的 skill。

| 層 | 回答的問題 | 內容 |
| --- | --- | --- |
| 入口層：主要 `SKILL.md` | 有哪些階段？如何選擇？ | 階段入口、檔案位置和共用限制 |
| 階段層：階段檔案 | 這個階段如何執行和結束？ | 輸入、步驟、引用的 skill、輸出，以及進入下一階段的條件 |
| skill 層：skill 檔案 | 適用哪些方法和規則？ | Grilling、TDD、程式碼規範和其他方法的具體指示 |

```mermaid
flowchart TB
  O["入口層：主要 SKILL.md<br/>階段入口與共用限制"]
  O --> A["階段層：survey.md<br/>釐清需求"]
  O --> B["階段層：design.md<br/>設計"]
  O --> C["階段層：plan.md<br/>規劃"]
  O --> I["階段層：implement.md<br/>實作"]
  A -.引用.-> G["skill 層：Grilling skill"]
  B -.引用.-> D["skill 層：Design skill"]
  C -.引用.-> P["skill 層：Planning skill"]
  I -.引用.-> T["skill 層：TDD skill"]
  I -.引用.-> R["skill 層：Coding standards skill"]
```

這張圖顯示的是責任，不是完整的檔案結構。實線箭頭從入口層指向階段檔案。虛線箭頭表示讀取 skill 的指示。

### 從入口找到階段檔案

以下目錄樹展示入口層和階段層的一種可能安排。名稱和路徑是示例，不是原本的完整目錄。

```text
<skill-name>/
├── SKILL.md              # 入口層：階段入口與共用限制
└── references/
    ├── survey.md         # 階段層：釐清需求
    ├── design.md         # 階段層：設計
    ├── plan.md           # 階段層：規劃
    └── implement.md      # 階段層：實作
```

這個目錄樹沒有列出外部 skill。它們不一定要放在工作流程 skill 的目錄中。上面的圖說明了階段檔案如何引用它們。

例如，入口檔案可以這樣定義選擇階段的慣例：

```text
<skill-name> : survey
    → 讀取 references/survey.md
    → 讀取並使用該階段指定的 skill
```

## 經驗與取捨

### 讓新階段有自己的檔案

要新增階段時，在入口層加入它的入口，再把細節放進階段檔案。這樣詳細的階段指示就不會進入入口檔案，維護者也可以在該階段自己的檔案中修改和審查。

指示文字的總量可能不變，甚至增加。但每個檔案的責任更清楚。維護者可以修改設計階段，不必在整個工作流程中尋找它的規則。

### 減少 skill 更新引起的變更

階段檔案應該說明何時使用 TDD，以及要記錄哪些驗證結果。詳細的測試方法則應該放在 TDD skill 中。

階段層可以要求代理人遵守 TDD 和程式碼規範，但不應該重複它們的詳細規則。

如果階段檔案重複 TDD 規則，維護者就必須讓兩份內容保持一致。把這些規則留在 skill 層，可以減少重複更新和互相衝突的指示。

### 在階段內替換 skill

階段層定義要完成的工作，被引用的 skill 提供方法。這樣分開之後，維護者可以選擇符合需求的 skill，不必在階段檔案中加入方法細節。

例如，實作階段可以引用另一個社群提供的 TDD skill。維護者只要更新引用，不必把新的測試方法複製到階段指示中。

如果替代的 skill 符合同樣的階段要求，維護者就可以直接替換，不必改寫階段步驟。

## 課程連結

[第 7 講筆記](../lectures/07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading)展示了引用更詳細指示的 `SKILL.md` 檔案。在我的設計中，主要檔案指向階段檔案，每個階段檔案再引用該階段需要的 skill。

[第 6 講筆記](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)描述了在需要時載入 skill 細節，而不是把所有指示都放進初始提示詞。這種檔案結構讓代理人可以只讀取選定的階段和它需要的 skill。

## 限制與未解問題

本筆記著重於檔案結構和維護責任。未來的比較可以追蹤 skill 更新後有多少檔案需要修改，也可以檢查代理人是否讀取必要檔案、是否遵守階段完成條件。這些結果有助於評估這種設計的實際好處。
