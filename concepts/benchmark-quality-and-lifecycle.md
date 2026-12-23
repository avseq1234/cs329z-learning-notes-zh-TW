# 基準測試品質與生命週期

**課程來源：** [第 13 講：什麼是好的基準測試？](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-4-what-makes-a-benchmark-good-pdf-pages-51-62) | [PDF 第 51-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=51)

## 核心問題

什麼樣的基準測試（benchmark）才有用？它又在什麼時候不再能區分我們關心的系統？

## 難度只是眾多品質之一

第 13 講列出七項品質，它們之間有取捨，並沒有單一的通用排名（[PDF 第 52-53 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=52)）：

| 品質 | 審查問題 |
| --- | --- |
| **有挑戰性** | 對受測系統來說，是否有值得進步的空間？ |
| **自然** | 任務是否反映人們想完成的工作？ |
| **有鑑別力** | 是否能顯現那些系統之間的差異？ |
| **容易執行** | 其他人能否在實務上設定並執行這項評估？ |
| **容易驗證** | 能否以實際可行又有意義的方式為結果評分？ |
| **可解讀** | 執行紀錄和證據是否有助於診斷成功與失敗？ |
| **耐久** | 這項測量是否能長期抵抗汙染和評分捷徑？ |

任務可能很難，卻不自然。如果每個系統在某個基準測試上的得分都接近零，它可以暴露共同的缺口，卻顯現不出系統之間有用的差異。如果每個系統的得分都接近滿分，則可能有相反的問題。這些判斷取決於預定的系統和使用情境（[PDF 第 54-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=54)）。

## 操作方便不代表有效

「容易執行」指的是設定和執行，不是任務簡單。「容易驗證」除了需要實用的評分軟體，也需要[有用的評分訊號](verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)。

課堂的電視劇本例子，比較了模型評審、即時觀眾指標，以及獎項或影評分數等啟發式指標（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=58)）。它們各有限制：模型判斷對提示詞敏感、行銷會影響收視，而獎項稀少又主觀。把代理訊號自動化，並不能確立它測量的就是想要的品質。見[獎勵作弊與代理目標](reward-hacking-and-proxy-objectives.md)。

可解讀性又加上一項要求：測試失敗給出的是結果，軌跡則有助於找出更早的錯誤或遭到忽略的回饋（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=59)）。見[評估工具使用](evaluating-tool-use.md)。

## 基準測試有生命週期

課堂描述了基準測試的提出、調整、飽和和替換（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=61)）。飽和的基準測試可能失去區分前沿系統的能力，但對較弱的系統或回歸檢查仍然有用。

後繼的基準測試可能改變任務領域、介面或評分問題。課堂列舉的序列，並不全是直接的版本升級。把兩個分數當成進步的證據之前，先確認它們的[任務與協定](benchmark-tasks-and-evaluation-protocols.md)是否仍支持這樣的比較。

私有測試集、更新任務和更強的評分器，分別處理不同的耐久性風險（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=60)）。它們並不能證明基準測試沒有汙染，或不可能遭人鑽漏洞。見[評估汙染與評估察覺](evaluation-contamination-and-awareness.md)。

**實務延伸：** 基準測試品質和[訓練任務難度](task-difficulty-and-adaptive-curricula.md)的目的不同。課程式學習（curriculum）尋求對目前策略有資訊量的學習訊號；基準測試則尋求關於受評估系統的有用證據。中等的訓練成功率，並不是設計基準測試的通用目標。

## 檢查你的理解

在一個由不切實際的謎題組成的困難基準測試上，每個系統都只得到 1%。哪些品質仍未確立？如果某個基準測試後來對前沿模型飽和，團隊為什麼仍可能把它留在回歸測試套件中？
