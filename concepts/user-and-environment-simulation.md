# 使用者與環境模擬

**課程來源：** [第 11 講：模擬使用者與環境](../lectures/11-what-data-do-agents-need.md#part-7-simulated-users-and-environments-pdf-pages-52-57) | [PDF 第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=53)

## 核心問題

模型模擬的是人，還是代理人動作的後果，會帶來什麼不同？

## 辨識模擬的角色

| 角色 | 模擬器提供什麼 | 單靠這一點無法確立什麼 |
| --- | --- | --- |
| **使用者** | 請求、對問題的回答、偏好與反應。 | 工具是否執行了，或是否正確改變了狀態。 |
| **環境回應** | 動作之後，預測的下一個狀態或觀察，以及獎勵。 | 在預期的真實系統中，這些後果是否真的會發生。 |

這些選擇可以組合。模擬客戶可以與代理人對話，而代理人的工具呼叫則在程式化的資料庫上執行。另一種設定可以用 LM 預測資料庫的回應。兩者都稱為「模擬」，但不應因此模糊了它們在執行證據上的差異。

<a id="three-examples-different-uses"></a>

## 三個例子，三種用途

**tau-bench** 使用由 LM 扮演的客戶、領域政策與資料庫 API 工具。這個基準測試（benchmark）會對照目標檢查最終的資料庫狀態（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=54)）。模擬使用者支援可重複的評估，但不會自動讓這些執行成為訓練資料。

**APIGen-MT** 先建立並檢查任務藍圖，其中包含參考動作與輸出。接著，由模擬使用者與代理人及可執行的 API 互動，產生多回合的執行紀錄，再與參考比較（[PDF 第 55-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=55)）。檢查藍圖與檢查某次執行，是兩個不同的步驟。

**DreamGym** 用經驗模型預測文字形式的狀態轉移與獎勵，供 RL 練習使用，減少對昂貴的真實環境 rollout 的依賴（[PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=57)）。代理人選擇動作，經驗模型預測後果。圖中還包含儲存的經驗，以及由課程產生的任務變化。

## 安全測試可以模擬後果，而不真的執行

**其他課程來源：** [第 17 講：模擬工具使用](../lectures/17-safety-and-risks.md#discover-risks-before-deployment-emulate-tool-use) | [PDF 第 58-59 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=58)。

**ToolEmu** 由代理人選擇動作，並用 LM 模擬工具的回應與環境狀態。評估器再檢視產生的軌跡，找出風險。模擬的刪除或付款後果，可以揭露可能的失敗，但並不表示真的刪除了檔案或轉移了金錢。

接下來的隱私搜尋例子，結合了各種設定、模擬互動與最佳化器，用來探索攻擊與候選防禦。在這裡，模擬提供的是搜尋所需的評估回饋，而不是自動產生 RL 訓練資料。發現的失敗或防禦能不能轉移，取決於模擬器多忠實地呈現工具的行為與狀態；在把結果當成部署證據之前，請先在預期的環境中驗證。至於只針對目前候選攻擊得到的結果有哪些侷限，請見[自適應攻擊與安全評估](adaptive-attacks-and-safety-evaluation.md)。

<a id="scalable-practice-can-teach-simulator-errors"></a>

## 可擴展的練習，也可能教會模擬器的錯誤

課堂明確提醒，代理人可能學到模擬器的錯誤。預測出來的獎勵屬於訓練設定的一部分，不是真實世界成功的獨立證明。

**實務延伸：** 在可行的情況下，用獨立的證據測試學到的行為能否轉移到預期的環境。例如，過度配合的使用者模擬器可能略過困難的釐清，環境模型則可能把不受支援的操作預測為成功。這些是用來說明的風險，不是針對所引系統另外測得的發現。

相關的區分請見[資料來歷](synthetic-demonstrations-and-data-provenance.md)、[可驗證任務的建構](verifiable-tasks-and-environment-synthesis.md)與[獎勵作弊](reward-hacking-and-proxy-objectives.md)。

## 與實務的連結

有一篇實務筆記讓模型扮演本頁所說的使用者角色，來測試一個程式開發代理人外掛，並指出本頁描述的風險：模擬使用者的行為可能與真人不同。[hook 與 skill 比較的實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#evidence-boundary)執行了一個十一階段的情境，由另一個程式開發代理人工作階段扮演外掛的新手使用者；沒有真人參與，外掛請使用者確認危險命令的對話框，也從未真正呈現給任何人看。作者提醒，扮演新手的代理人「提出的請求，可能比真正的新手更清楚」，這會美化「外掛的 skill 在該適用時有沒有載入」的結果。這是貢獻者的經驗，不是課程範例。

## 檢查你的理解

客戶模型同意退款已經完成，但工具資料庫沒有變化。模型模擬的是哪個角色？又該用什麼證據判斷退款任務是否成功？
