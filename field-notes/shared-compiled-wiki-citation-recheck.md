# 多個代理人共用一份編譯式 wiki：來源改變時，頁面會怎麼樣

**貢獻者：** [@7xuanlu](https://github.com/7xuanlu)

**來源類型：** 個人經驗與開源實作研究。

**證據依據：** 我打造了這份 wiki，並與多個程式開發代理人一起使用。以下機制是透過 commit [`a3e101f`][commit] 的公開程式碼追蹤得出，不是新的執行階段實驗。我沒有衡量引用檢查的準確率、更新延遲，或它對代理人任務成功的影響。

**課程連結：** [第 7 講：代理人記憶架構](../lectures/07-agent-memory-architectures.md)；[檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)；[共用狀態與任務歸屬](../concepts/shared-state-and-task-ownership.md)

## 案例與背景

### 系統

[Wenlan](https://github.com/wenlan-app/wenlan) 是在我的電腦上執行的開源 wiki。它把文件、筆記與 AI 對話編譯成頁面。編號的引用標記把主張連到來源內容；並不是每個句子都有標記。我可以打開、閱讀與編輯這些頁面。

我每天透過 Claude Code、Codex 與 Cursor 使用它。三者都經由 MCP 伺服器取用同樣的頁面。專案還在早期階段，這篇筆記描述的是我自己的工作流程，不是一群使用者的情況。

[個人代理人作業系統筆記](personal-agent-os-memory.md)與[從觀察到規則的筆記](observation-to-rule-promotion.md)描述記憶如何整併與提升。這篇筆記從那之後開始：頁面已經存在，而編譯它所用的其中一個來源改變了。

## 做法與證據

### 一個儲存庫，多個代理人

MCP 伺服器是精簡的用戶端。它的預設端點是 `http://127.0.0.1:7878`，可以用 CLI 指定的 URL 覆寫（[`client.rs` 第 6-24 行][mcp-client]）。指向同一個常駐程式（daemon）的代理人，會共用它的 SQLite 資料庫（[`main.rs` 第 458 行][server-main]）。我工作流程中的各個用戶端就是這樣共用頁面的；單單啟動一個 MCP 用戶端，並不保證儲存空間是共用的。

代理人之間的區隔，靠的是隨每個請求送出的 *space* 標籤，而不是分開的儲存空間。有些工具用來讀取頁面，例如 `read_page`、`list_pages` 與 `get_page_sources`。其他工具則寫入記憶，例如 `capture`；或寫入頁面，例如 `write_page`。接受或駁回建議修訂是一種寫入操作，只能透過本機傳輸使用，遠端 HTTP 不行（[`tools.rs` 中的測試][mcp-http-tests]）。

如果某項更正改變了頁面所依賴的來源，要等更新落地之後，才讀得到新編譯的內文。已經讀過舊頁面的代理人不會自動收到新版本。我沒有測量這段延遲。

### 來源改變時

在這裡追蹤的更新與替換路徑中，寫入來源時會把相依頁面標記為 `stale_reason = 'source_updated'`、遞增它們的來源修訂計數器，並清除已儲存的引用紀錄（[`db.rs` 第 32370-32379 行][mark-stale]）。舊的內文與其中任何行內 `[N]` 標記都會留下。另外還以時間戳記比對作為後備，比較每個來源的最後修改時間與頁面的最後編譯時間（[`enqueue_changed_pages`][enqueue-changes]）。

重新編譯與標記是分開的。背景處理與手動重新編譯使用同一個更新函式。背景掃描會挑選 `source_updated` 的頁面；如果沒有可用的語言模型，就跳過它們（[`refinery/mod.rs` 第 1436-1466 行][redistill]）。刪除來源則會標記另一種狀態 `source_removed`（[`db.rs` 第 32099 行][source-removed]）；我不把它視為同一條掃描路徑。

以課堂的用語來說（[PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=24)），偵測改變是事件驅動的，重新編譯則由背景工作者負責，並以隨需執行作為後備。

### 示意性的追蹤

這是虛構的部署政策範例，不是有紀錄的執行。假設這是一般的編譯頁面、沒有並行寫入，而且更新後的來源已經存入 Wenlan。圖中呈現的是程式路徑；我沒有測量這段用詞會得到哪種引用檢查結果。

```text
來源 v1：每次部署都需要核准。
    |
    v
頁面 P：「部署需要核准。[1]」

來源更新：staging 可以自動部署；
          正式環境仍需要核准。
    |
    v
P 保留舊內文；標記為 source_updated；
已儲存的引用紀錄遭清除。
    |
    +-- 現在 read_page --> 舊內文 + 過時中繼資料
    |
    +-- 更新 --> 根據目前來源產生的候選版本
                       |
                       +-- 通過 --> 有資格取代 P
                       |
                       +-- 捨棄 --> 舊的 P 保留；
                                    記錄受阻原因
```

在更新落地之前，或候選版本遭捨棄之後，讀取都可能回傳舊政策。代理人是否會注意到中繼資料並檢查目前的來源，沒有經過測量。取得頁面這件事本身，並不能確立代理人正確使用了它。

### 檢查重新編譯頁面上的引用

「重新檢查引用」是對實際情況的粗略描述。程式碼的做法更具體，而且差異很重要。

**舊的引用紀錄會失效。** 標記為過時的寫入會把 `citations` 設為 null。這不會移除已儲存內文中的標記，也不會確立舊主張是否仍然為真。

**重新編譯頁面時會檢查新的引用。** 模型以編號標記寫出新版本。接著，每個帶有標記的句子會與它所引用來源的聯集比對並評分（[`citations.rs` 第 192-318 行][citations]）。如果句子的分數低於 0.5，就改用它所在的段落再試一次。每個引用都會儲存為 `verified` 或 `unverified`。

**這項檢查是詞彙層面的。** 支持程度取兩個重疊比例中較大的一個：句子的實詞中有多少比例出現在來源裡，以及來源的實詞中有多少比例出現在句子裡（[`citations.rs` 第 126-145 行][bidirectional]）。這個步驟沒有模型判斷蘊涵關係（entailment）。程式碼註解記錄了為什麼要使用兩個方向：在 2026-07-03 的一次手動測試執行中，明顯有來源支持的主張分數介於 0.11 與 0.44 之間，下一次執行則介於 0.65 與 0.71 之間。唯一的差別在於輸出的詳細程度。

**未通過檢查的重新編譯會被捨棄。** 如果沒有任何引用通過驗證，或未驗證的多於已驗證的，新版本就會丟棄，頁面維持不變（[`distill.rs` 第 1450 行][discard-gate]）。頁面接著會記錄更新受阻的原因。自動掃描會跳過它；真正的來源變更或明確要求重新提煉（re-distill），可以解除阻擋（[`refinery/mod.rs` 第 1468-1484 行][blocked-retry]）。

這道關卡允許部分引用未經驗證：只要至少有一個通過驗證，數量相同時也算通過。沒有標記的句子不在這些引用計數之內。因此，通過並不能確立每項主張都有來源支持。

### 我手動編輯過的頁面

只要設定了 `user_edited`，或建立類型是 `authored`，頁面就歸人所有（[`page_update.rs` 第 114-115 行][human-owned]）。自動重新編譯這類頁面時，會暫存一張修訂卡，而不是覆寫內文（[`page_update.rs` 第 331 行][staged-card]）。我可以接受或駁回這張卡片。

這是針對自動重新編譯的規則，並非禁止所有代理人寫入。帶有相符 `expected_version` 的代理人寫入，可以直接更新歸人所有的頁面。明確強制的重建可以取代使用者編輯過的編譯頁面，但人工撰寫的頁面仍會收到卡片。審查鎖則會管制所有機器寫入者（[所有權關卡][ownership-gate]）。

測試涵蓋了使用者編輯過的路徑（[`re_distill_stale_pages_user_edited_stages_revision_card_not_source_conflict`][test-card]）與捨棄路徑（[`refresh_page_discards_unfaithful_synthesis_leaving_page_unchanged`][test-discard]）。

## 經驗與取捨

更新關卡限制了哪些替換版本可以落地，但留下第二個問題：證據改變之後，舊的內文仍然存在。清除引用紀錄並把頁面標記為過時，都是有用的訊號，但不等於淘汰。`read_page` 會序列化頁面欄位，包括 `stale_reason`、`pending_rebuild` 與 `refresh_blocked_reason`（[處理函式][read-page]、[回應型別][page-response]、[頁面欄位][page-state]）。我沒有測量代理人是否會注意到這些欄位，或據以行動。

**通過檢查沒有確立什麼。** 它顯示的是句子或段落範圍的詞彙重疊，不是蘊涵關係。否定的主張可能與它所牴觸的來源共用大部分字詞；我在這裡沒有測試這種情況。通過檢查也不能顯示代理人取回了頁面、正確使用了它，或完成了任務。

共用一個儲存庫，也不會同步代理人的工作上下文。即使兩個代理人下一次讀取時使用同一個資料庫，仍可能根據不同的頁面版本行動。

## 課程連結

### 對照第 7 講閱讀

**記憶角色。** 對話紀錄保存情節。編譯頁面可以作為衍生的語意知識；來源文件可能本來就含有語意知識。取回並放進模型呼叫後，兩者都可以同時成為工作記憶。這些是角色，並不要求分開儲存（[第 7 講，記憶類型](../lectures/07-agent-memory-architectures.md#part-2-types-of-agent-memory-pdf-pages-14-22)）。來源連結讓讀者能檢視衍生主張的依據，這也是[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)所建議的。

**先維護，再檢查支持。** [PDF 第 61-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=61)的 A-Mem 與 Mem0 圖，描述筆記如何演變，以及如何決定 ADD、UPDATE、DELETE 或 NOOP。這些圖沒有顯示更新後另有一道檢查來源支持的步驟。這個案例探討的是編譯時的詞彙檢查，並不是主張這兩個系統缺少其他驗證。

**把評估階段分開。** 課堂提醒，抽象化可能帶入沒有依據的結論（[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=66)）。這裡的引用關卡針對的是這項風險的一部分。[檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)以及課堂的[診斷順序](../lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)，說明了為什麼來源檢查、檢索、正確使用與任務成功需要各自的證據。

**對照 #76。** [從觀察到規則的筆記](observation-to-rule-promotion.md#what-the-system-cannot-do-retire-a-rule)把重新驗證來源列為公理，並把淘汰列為尚未設計。在 wiki 這一側，從來源改變到相依頁面的觸發機制是以程式碼實作的，沒有交給指示處理。這裡同樣仍缺少淘汰機制。如果替換版本未通過引用關卡，舊頁面仍可使用，並帶有過時與更新受阻的中繼資料。這次失敗並不能確立舊的內文是否仍有來源支持。

[較近儲存庫的實務筆記][nearer-store]測量的是，兩個儲存庫含有同一事實的不同版本時，經確認的頁面讀取情況。這個案例追蹤的是來源更新之後，單一共用儲存庫提供了什麼；代理人選擇讀取什麼、之後如何使用，在這裡仍未測量。

**使用者控制。** [第 7 講第 5 部分](../lectures/07-agent-memory-architectures.md#privacy-and-user-control-knowing-is-different-from-disclosing)說明了檢視與更正的必要。在上述所有權規則之內，修訂卡讓我能控制手動編輯頁面的自動重新編譯。

## 限制與未解問題

### 我會改變什麼

- **在更信任這項檢查之前，先測量它。** 從我自己的頁面建立一個小型標註集，包含有支持、沒有支持與否定的句子，並在成功與遭捨棄的重新編譯中，蒐集已驗證與未驗證的數量。
- **測試代理人是否理會過時狀態欄位。** `read_page` 會提供這些欄位。我會檢查代理人是否注意到它們、要求目前的證據，或照樣沿用舊內文。
- **決定一再失敗的頁面該變成什麼。** 無限期保留舊內文是淘汰的問題，與 #76 留下的未解問題相同。

### 未解問題

- 如果兩個代理人讀取同一個頁面，其中一個觸發了重新編譯，另一個代理人是根據哪個版本行動的？[共用狀態與任務歸屬](../concepts/shared-state-and-task-ownership.md)對任務帳本提出了同樣的問題。
- 以模型為基礎的蘊涵檢查，對處於邊緣的句子有沒有幫助？會帶來哪些額外成本與失敗模式？

### 證據範圍

- 設計細節讀自 commit [`a3e101f`][commit] 的程式碼。行號連結都指向該 commit。
- 0.11-0.44 與 0.65-0.71 的分數來自一則程式碼註解，記錄的是一次手動執行，不是經過測量的分布。
- 關於使用情況的主張，描述的是我自己每天跨 Claude Code、Codex 與 Cursor 的工作流程。專案還在早期階段，本筆記對其他使用者不做任何主張。
- 我沒有測量檢查的精確率或召回率、重新編譯的成本與延遲，或手動編輯的頁面多常收到修訂卡。

[commit]: https://github.com/wenlan-app/wenlan/tree/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8
[mcp-client]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/client.rs#L6-L24
[server-main]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-server/src/main.rs#L458
[mcp-http-tests]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/tools.rs#L5666-L5777
[mark-stale]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/db.rs#L32370-L32379
[source-removed]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/db.rs#L32099
[redistill]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1436-L1466
[blocked-retry]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1468-L1484
[citations]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/citations.rs#L192-L318
[bidirectional]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/citations.rs#L126-L145
[discard-gate]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/synthesis/distill.rs#L1450-L1460
[human-owned]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L114-L115
[staged-card]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L331
[test-card]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L4791
[test-discard]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/synthesis/distill.rs#L2995
[enqueue-changes]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1415-L1429
[ownership-gate]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L118-L150
[read-page]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/tools.rs#L2540-L2571
[page-response]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-types/src/responses.rs#L508-L512
[page-state]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-types/src/pages.rs#L25-L44

[nearer-store]: https://github.com/bohr109/cs329z-learning-notes/blob/eeb5a7e580290a9517614348e2969a161571683c/field-notes/nearer-store-wins.md
