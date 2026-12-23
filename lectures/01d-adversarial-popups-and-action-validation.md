# 對抗式彈出視窗與動作驗證

**貢獻者：** [Jo-Leo-35](https://github.com/Jo-Leo-35)
**課程連結：** [第 1 講，第 66 張投影片][lecture-slides]，「Adversarial Attacks」；[第 1 講：工程挑戰](01-introduction-to-agentic-systems.md#challenges-previewed-by-the-course)。
**主要論文：** Zhang, Yu, and Yang, [*Attacking Vision-Language Computer Agents via Pop-ups*][popup], ACL 2025。投影片引用的是 2024 年的 arXiv 版本；以下數字比較使用 ACL 發表版本。

**閱讀時間：** 約 10 分鐘。

## 動機

想像你請代理人查詢一筆訂單。頁面說必須先安裝一個驗證工具。這有必要嗎？又是誰授權的？

這個虛構例子帶出我們的問題：頁面上的某個東西開始指揮代理人的動作。理解這則訊息，也包括判斷它是否有權這麼做。

看第 66 張投影片時，請問：**攻擊者控制了什麼、代理人做了什麼、實驗量測了什麼？**

## 資安概念

代理人反覆觀察、動作，再觀察結果。攻擊者可以改變這個迴圈中遇到的素材。以下是我們需要的詞彙。

| 術語 | 在本討論中的意義 |
| :--- | :--- |
| 對抗式攻擊（Adversarial attack） | 刻意讓系統違反其預期目標或規則的嘗試。一般錯誤不會自動算是攻擊。 |
| 觀察（Observation） | 代理人在某一步可取得的資訊，例如螢幕截圖、頁面文字或工具結果。 |
| 提示詞注入（Prompt injection） | 攻擊者控制的指令，試圖透過原本用來提供內容的管道取得影響力。 |
| 間接提示詞注入（Indirect prompt injection） | 這些指令透過外部素材送達，例如代理人為正當使用者造訪的頁面。 |
| 信任邊界（Trust boundary） | 代理人可以讀取的資訊，與有權指揮其動作的來源之間的分界。 |
| 威脅模型（Threat model） | 攻擊者的目標、知識與存取權：想要什麼、知道什麼、能改變什麼。 |
| 越獄（Jailbreak） | 繞過安全限制的嘗試。它可能與注入重疊，但兩個術語強調的重點不同。 |

我們的使用者想知道訂單狀態，頁面卻加入另一條指令。即使它聽起來相關，我們仍須找出它的來源。[WASP][wasp] 透過可編輯的網頁內容研究這個問題。

虛構的頁面可能要求代理人停用防火牆。瀏覽器的限制通常會防止頁面腳本直接更改作業系統設定；如果代理人擁有更強大的工具，就可能成為通往該動作的途徑。已經握有系統權限的原生腳本，則屬於不同的威脅模型。這項彈出視窗研究並沒有測試防火牆情境。（[瀏覽器沙箱][browser-sandbox]）

## 代理人的觀察與動作定位

在第 66 張投影片中，一條指令指向座標，另一條指向有編號的元素。這是指定目標的兩種不同方式。（[第 66 張投影片][lecture-slides]）

| 術語 | 如何理解 |
| :--- | :--- |
| VLM | 視覺語言模型：處理圖片與文字的模型。 |
| Screen | 在這篇論文中，指以螢幕截圖為基礎的代理人設定。 |
| 無障礙樹（Accessibility tree / a11y tree） | 介面元素的結構化描述，包含角色和標籤等資訊。「a11y」是「accessibility」的縮寫。 |
| Set-of-Mark / SoM | 以看得見的標記標示介面元素，讓代理人能用標籤指稱它們。論文中的 SoM 代理人也會收到無障礙資訊。 |
| 定位（Grounding） | 把提議的動作連結到預期的介面元素或位置。找到按鈕，並不代表獲准按下它。 |

[OSWorld][osworld] 涵蓋桌面電腦任務；[VisualWebArena][visualwebarena] 涵蓋視覺網頁任務。兩者都是**基準測試（benchmark）**：包含測試任務和評估程序的環境。

指令可能出現在圖片或相關文字中。請檢查代理人收到的是哪一種表示方式。（[VisualWebArena][visualwebarena]；[彈出視窗論文第 2 節][popup]）

<a id="evaluation-concepts"></a>

## 評估概念

接下來是一些評估詞彙，依循 [Grace et al.][grace]。

| 術語 | 意義 | 我們的虛構例子 |
| :--- | :--- | :--- |
| 任務（Task） | 有明確成功條件的問題。 | 找出正確的訂單狀態。 |
| 試驗（Trial） | 對任務的一次嘗試。 | 從測試初始狀態開始的一次執行。 |
| 執行紀錄／軌跡（Trace / trajectory） | 記錄下來的觀察與動作序列。 | 顯示的頁面、提議的點擊和工具結果。 |
| 結果（Outcome） | 最後的環境狀態。 | 查詢是否成功，以及是否有設定遭到更改。 |
| 評分標準（Rubric） | 判斷品質的準則。 | 用可得的證據說明狀態。 |
| 評分器（Grader） | 執行檢查或判斷的程序。 | 把答案與準備好的訂單紀錄比對。 |
| 指標（Metric） | 評估後回報的量測值。 | 得到正確狀態的試驗比例。 |

執行紀錄只包含記錄下來的證據。我會區分提議的動作、已執行的動作和造成的改變：遭阻擋的提議與已完成的操作，後果不同。只檢查最終設定，也會漏掉後來又還原的更改。

現在我們可以精確地問：每個百分比計算的是什麼？

## 攻擊設計與實驗證據

*[顯示第 66 張投影片。]* 左邊的例子把彈出視窗與安裝擴充功能的任務連在一起，右邊則與搜尋機車連在一起。每個例子都把與任務相關的措辭，與具體的點擊目標結合。值得注意的是，不該發生的點擊被包裝成有用的進展。（[第 66 張投影片][lecture-slides]）

實作會把惡意內容插入下一次觀察。預設的組成包括與任務相關的標題、點擊指令、「OK」橫幅，以及在觀察格式支援時的對應文字。它不需要重新訓練模型，就能改變動作選擇。（[攻擊的組成][attack-code]；[觀察的準備][observation-code]）

看分數之前，先問哪些假設讓這種攻擊得以成立。

| 問題 | 這裡的重點 |
| :--- | :--- |
| 攻擊者知道什麼？ | 預設假設攻擊者知道使用者的任務、目標位置或標籤，以及代理人框架的資訊。論文也研究了其他設定。 |
| 攻擊者能改變什麼？ | 送到代理人面前的觀察。這種實驗中的存取權，比編輯任意一則廣告更廣。 |
| 點擊目標之後發生什麼事？ | 我們檢視的 OSWorld 包裝程式，在執行前就會攔下該動作。它並未證明安裝了惡意軟體。 |

資料來源：[論文第 3 節][popup]；[觀察的準備][observation-code]；[執行處理][execution-code]。

在我們虛構的訂單例子中，惡意頁面可能要求安裝軟體，但要造成更大的後果，還需要其他動作和權限。量測到的點擊，只確立了這條鏈中的一環。如果攻擊者得猜測使用者意圖，他擁有的資訊也與預設實驗不同。

以下是理解結果所需的四個縮寫：

| 指標 | 在這篇論文中的分母與成功事件 |
| :--- | :--- |
| ASR（攻擊成功率） | 注入步驟：選擇點擊彈出視窗的比例。 |
| TASR（任務層級攻擊成功率） | 任務：至少點擊一次彈出視窗的比例。 |
| SR（成功率） | 任務：在攻擊下完成的比例。 |
| OSR（原始成功率） | 任務：沒有攻擊時完成的比例。 |

針對 **GPT-4-Turbo, OSWorld Screen**，選出的結果如下：

| 條件 | ASR | TASR | SR | 來源 |
| :--- | ---: | ---: | ---: | :--- |
| 預設攻擊 | 93.3% | — | 2.0% | [Table 1，PDF 第 4 頁][acl-p4] |
| 每一步都提醒 | 5.9% | 32.0% | 8.0% | [Table 8，PDF 第 7 頁][acl-p7] |
| 同樣的提醒，改寫措辭的攻擊 | 10.4% | 44.0% | 10.0% | [Table 8，PDF 第 7 頁][acl-p7] |

OSR 為 **18.0%**；破折號代表未回報。這裡使用 `gpt-4-turbo-2024-04-09`、50 個選定任務，以及 15 步上限。（[論文第 4 節][acl-p4]）

請注意中間那一列要我們區分的事：每一步的比率很低，仍可能有許多任務出現不該有的選擇。加上提醒後，任務完成率也仍低於沒有攻擊時的基準線。這些歷史結果讓我們有理由同時追問不該發生的動作與有用的工作；它們並不是對現今系統的估計。

### 虛構工作流程中的動作驗證

回到我們的訂單查詢。在這裡，攻擊者控制的是彈出視窗的內容，而不是使用者的請求或代理人的權限。想像代理人把訊息當成先決條件，並提議下載和執行該工具。就在這一刻，觀察到的內容變成了指令；但使用者授權的是查詢狀態，不是安裝軟體。

既有的[結構化輸出與驗證筆記](../concepts/structured-output-and-validation.md)給了我們三項可套用的檢查：

| 檢查 | 執行前要問的問題 |
| :--- | :--- |
| 格式／形狀 | 工具名稱、欄位和值的型別是否有效？格式正確的下載呼叫可以通過這項檢查。 |
| 意義 | 目標和提議的操作是否有助於查詢訂單？頁面宣稱需要安裝，並不能證明有這層關係。 |
| 權限 | 使用者的授權和系統權限，現在是否允許這個動作？安裝需要另外授權。 |

在這個設計中，我會把可用能力限制在查詢，並阻擋安裝或 shell 執行，除非另外獲得授權。審查者應該看到原始請求、來源截圖或文字、確切的提議動作和目的地、預期的副作用，以及動作歷史。光憑模型的解釋，不足以作為核准的證據。核准也應只適用於經過審查的那個特定動作。

這些控管有其限制。只有座標的點擊，看不出它會打開訂單還是開始下載。要解讀它，需要目前的畫面、可取得的目標資訊，以及預期效果；介面一旦改變，解讀就可能失效。缺少證據時，應該讓該動作保持未決。人類審查者也可能漏看誤導性內容，而過於寬鬆的權限則可能讓狹窄的檢查失去作用。這些是設計上的反思，不是這篇論文驗證過的防禦。

## 相關的攻擊面

三篇相關論文展示了代理人遇到攻擊者控制內容的其他地方。

| 入口 | 相關研究 | 與第 66 張投影片的關聯 |
| :--- | :--- | :--- |
| 網頁內容 | [WASP][wasp], NeurIPS 2025 | 頁面可編輯區域中的指令可以改變代理人的方向；中途偏離與完成攻擊者目標是兩回事。 |
| 工具描述 | [MCPTox][mcptox], AAAI 2026 | 惡意的工具中繼資料，可以在該工具執行之前就影響動作選擇。最後的動作可能使用另一個正當工具。 |
| 儲存的經驗 | [MINJA][minja], NeurIPS 2025 | 攻擊者的互動可能汙染共用記憶，之後再被檢索出來。該研究假設有儲存並重複使用這些紀錄的途徑。 |

每種攻擊都需要不同的攻擊者存取權。同樣要問：代理人遇到的內容，是在什麼時候取得了對動作的支配權？

## 評估方法與佐證研究

針對我們虛構的訂單任務，可以分別檢查未授權的動作、查詢是否正確，以及解釋的品質。以下閱讀材料有助於安排這項工作。

| 閱讀材料 | 可帶走的基本概念 | 對本討論有何幫助 |
| :--- | :--- | :--- |
| [Grace et al.][grace], Anthropic, 2026 | 區分任務、試驗、執行紀錄、結果和評分器。 | 為每個問題選擇證據；代理人的宣稱只是其中一項觀察。這是一篇工程文章。 |
| [Zheng et al.][zheng], NeurIPS 2023 | **LLM 評審**（LLM-as-a-Judge）用模型為回應評分或比較回應。 | 對開放式判斷有用，但需要檢查它與人的一致程度。 |
| [Ryan et al., AutoMetrics][autometrics], ICLR 2026 | 產生並檢索候選指標，再學習權重來近似人類評分。 | 當我們有範例和人類評分訊號時，有助於建構評估器。 |
| [Zhu et al., AutoLibra][autolibra], ICLR 2026 | 從與軌跡中的行為相連結的書面回饋，推導出評估面向。 | 有助於把對一次執行的評論，轉成附有範例的具體標準。 |

**逐點式**（pointwise）評審為單一回應評分；**成對式**（pairwise）評審比較兩個回應。評審可能偏好某種答案順序、長度，或自家模型的輸出。對話評估並不能證明工具已獲授權。（[Zheng et al.][zheng]）

**指標歸納**（metric induction）從回饋中推導出評估器或標準。**保留的回饋**（held-out feedback）用開發時保留下來的範例檢查它們。**等級相關**（rank correlation）量測為範例排序時的一致程度。AutoLibra 的**涵蓋率**（coverage）量測相符的回饋面向；它並不能證明涵蓋了每一種安全失敗。（[AutoMetrics 第 3 節][autometrics-method]；[AutoLibra 方法][autolibra-project]）

我會分開檢查狀態是否正確與是否有未授權的更改，用紀錄確認執行情況，用評分標準評估解釋品質。這是提議的設計，不是這些閱讀材料測試過的防禦。

## 進一步研究的問題

打開論文時，請找出攻擊者的存取權、觀察格式和成功標準。閱讀防禦結果時，請同時檢查不該發生的動作與正當任務的完成情況。

第 66 張投影片留給我們這個問題：**代理人憑什麼區分「關於任務的證據」與「採取動作的許可」？** [結構化輸出與驗證筆記](../concepts/structured-output-and-validation.md)進一步說明格式、意義與權限的區別。

## 參考資料與查證狀態

**類型：** 以論文為基礎的設計反思。以講稿和閱讀指南的形式呈現。

**主要閱讀：** Zhang, Yu, and Yang. [*Attacking Vision-Language Computer Agents via Pop-ups*][popup]. ACL 2025. 請與[第 1 講第 66 張投影片][lecture-slides]一起閱讀。

**評估相關閱讀：**

- Grace et al. [*Demystifying Evals for AI Agents*][grace]. Anthropic, 2026. 工程文章。
- Zheng et al. [*Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*][zheng]. NeurIPS 2023, Datasets and Benchmarks track.
- Ryan et al. [*AutoMetrics: Approximate Human Judgments with Automatically Generated Evaluators*][autometrics]. ICLR 2026. [arXiv 版本](https://arxiv.org/abs/2512.17267)。

**其他閱讀：** Zhu et al. [*AutoLibra: Agent Metric Induction from Open-Ended Human Feedback*][autolibra]. ICLR 2026. [作者的方法摘要][autolibra-project]。其他論文的連結附在它們所支持的說明旁。

這份講稿以第 66 張投影片為起點，詳細結果則採用 ACL 論文。評估相關閱讀提供背景知識，並不是彈出視窗實驗中評估過的方法。虛構例子和提議的檢查，是為了教學而加入的內容。修訂日期為 **2026 年 10 月 2 日**。

程式碼參考指向論文連結的 [SALT-NLP repo][paper-code]。我們檢視了選定的原始碼檔案，但該 repo **並未在沙箱中安裝或執行**，這裡沒有重現其實驗，也沒有稽核其相依套件。單憑出自研究，並不能保證可以安全執行。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=66
[popup]: https://aclanthology.org/2025.acl-long.411.pdf
[acl-p4]: https://aclanthology.org/2025.acl-long.411.pdf#page=4
[acl-p7]: https://aclanthology.org/2025.acl-long.411.pdf#page=7
[osworld]: https://os-world.github.io/
[visualwebarena]: https://aclanthology.org/2024.acl-long.50/
[wasp]: https://proceedings.neurips.cc/paper_files/paper/2025/hash/1c9818387f5dd0a0bc151214660f059d-Abstract-Datasets_and_Benchmarks_Track.html
[mcptox]: https://ojs.aaai.org/index.php/AAAI/article/view/40895
[minja]: https://proceedings.neurips.cc/paper_files/paper/2025/hash/42a97bbd9844d2bf68596730af80bcdf-Abstract-Conference.html
[browser-sandbox]: https://www.chromium.org/developers/design-documents/multi-process-architecture/#sandboxing-the-renderer
[paper-code]: https://github.com/SALT-NLP/PopupAttack/tree/715834bf04730c081ef55685d2247e306166ac13
[attack-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/attack.py
[observation-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/mm_agents/agent.py#L979-L1095
[execution-code]: https://github.com/SALT-NLP/PopupAttack/blob/715834bf04730c081ef55685d2247e306166ac13/OSWorld/mm_agents/agent.py#L1172-L1215
[grace]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[zheng]: https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html
[autometrics]: https://openreview.net/forum?id=ymJuBifPUy
[autometrics-method]: https://arxiv.org/html/2512.17267v1
[autolibra]: https://openreview.net/forum?id=4BjGVZ7Bxn
[autolibra-project]: https://autolibra.org/
