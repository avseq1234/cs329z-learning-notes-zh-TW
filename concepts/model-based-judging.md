# 以模型為評審

**課程來源：** [第 15 講：LLM 評審](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-3-lm-as-a-judge-pdf-pages-24-68) | [PDF 第 24-68 頁](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf#page=24)

## 核心問題

模型如何評量答案、偏好或代理人的動作？它給的分數又代表什麼？

<a id="specify-the-judgment-before-choosing-a-model"></a>

## 選擇模型之前，先指明要判斷什麼

模型評審收到標準和證據，然後產生評量。**評分標準**（rubric）寫明各項標準，以及評分如何與之對應。模型能產生流暢的回饋，並不能確立它的評量是正確的。

| 形式 | 問題 | 重要限制 |
| --- | --- | --- |
| 單點式（pointwise） | 一個回應符合評分標準的程度如何？ | 數字評分不會自動等於正確的機率。 |
| 成對式（pairwise） | 兩個回應中哪個較好，還是平手？ | 較好的候選仍可能無法完成任務。 |
| 參考引導式（reference-guided） | 候選與提供的參考答案相比如何？ | 參考答案可能不完整或不合適；這種形式可以搭配單點式或成對式評分。 |
| 斷言式（assertion-based） | 輸出是否滿足指定的陳述？ | 評審需要與該陳述相關的證據。 |

評量回應措辭的模型，並沒有在檢查資料庫狀態，除非它能取得相關的狀態證據。請先從[評分器設計與證據](grader-design-and-evidence.md)開始，選擇評審應該檢視什麼。

## 不同的評分機制不能互換

課堂用 G-Eval 和 GPTScore 區分兩種機制：

- **以評分為基礎的計分：** G-Eval 產生評估步驟、要求給出評分，再用評分 token 的機率細修分數。這個分布是針對評分，而不是針對任務是否真的成功。
- **以候選可能性計分：** GPTScore 給定描述任務和期望品質的指示，計算候選文字在該條件下的機率有多高，以此評分。它不只是產生一個評分 token。

[課堂導讀](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#phase-1-nlp-metrics-pdf-pages-26-35)對兩者都有說明。模型給出有利的機率，仍然只是一種代理訊號，必須與我們原本想測量的品質比對驗證。

## 用提示詞設定評審，和訓練評審不同

有些系統以評分標準提示通用模型。有些則用判斷或人類偏好的範例訓練評估器。**獎勵模型**（reward model）預測一個用來近似偏好的分數；它不一定會產生評語。

這個分數可以扮演兩種角色：

- **評估：** 比較或回報行為。
- **最佳化：** 提供回饋或獎勵，用來改變策略或可重複使用的系統。

訓練獎勵模型，和用它的分數最佳化策略，是兩個分開的步驟。Prometheus 示範了以評分標準為基礎的專用評估器訓練；InstructGPT 則示範了人類示範、獎勵模型訓練和策略最佳化。詳細的研究內容見[第 15 講的偏好一節](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#phase-2-human-preferences-pdf-pages-36-53)。關於訓練訊號，見[獎勵與相對優勢](rewards-and-relative-advantages.md)；關於它的限制，見[獎勵作弊](reward-hacking-and-proxy-objectives.md)。

## 代理人評審可以收集證據

以螢幕截圖為基礎的評審，評量的是記錄下來的觀察。Agent-as-a-Judge 則加上工具，用來尋找檔案、搜尋，以及檢視工作區或軌跡。這改變的是收集證據的過程，最終判定仍然需要驗證。

**實務延伸：** 報告評估器如果只看得到最終訊息，就只能評判那則訊息。讀取儲存的報告，才能檢查成品；存取其來源資料，才能與底層紀錄比對。即使如此，漏看檔案或解讀錯誤，仍可能產生錯誤的判定。能使用工具，本身並不能確立驗證是完整的。

## 解讀結果時，連同驗證方法一起看

Spearman 相關衡量排序的關聯；Pearson 相關衡量分數之間的線性關聯；判定一致率計算相符的標籤數量。它們都不能與代理人的任務成功互換，也不能證明每項判斷都正確。見[評審偏誤與驗證](judge-biases-and-validation.md)和[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

## 檢查你的理解

G-Eval 評分 token 的機率，與 GPTScore 的候選可能性有何不同？評審如果能檢視檔案，會有什麼改變？即使它回傳詳細的理由，又有什麼仍未經驗證？
