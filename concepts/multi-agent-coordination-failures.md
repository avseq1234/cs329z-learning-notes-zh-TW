# 多代理人協調失敗

**課程來源：** [第 8 講：失敗與挑戰](../lectures/08-multi-agent-systems.md#part-5-failures-and-challenges) | [PDF 第 69-82 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=69)

## 核心問題

為什麼個別能力很強的代理人，即使會交換訊息，合作時仍可能失敗？

<a id="distinguish-the-failure-frameworks"></a>

## 區分不同的失敗分析框架

課堂介紹的是互補的分析，並不是一套可以互換的標籤：

| 分析 | 焦點 | 例子 |
| --- | --- | --- |
| **MAST 分類法** | 多代理人執行紀錄中的一般失敗。 | 系統設計問題、代理人之間的不一致，以及任務驗證失敗。 |
| **CooperBench 診斷** | 在彼此相容、但改動互相依賴的程式設計任務上如何合作。 | 預期、承諾與溝通方面的失敗。 |
| **行為範例** | 群體行為與互相衝突的目標。 | 多樣性有限、衝突升高，以及以敵對方式解決衝突。 |

研究中的百分比與圖表，描述的是各自評估的設定，並不是普遍的失敗機率。課堂筆記保留了詳細的 [MAST 分類法](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)與 [CooperBench 設定](../lectures/08-multi-agent-systems.md#reading-slide-74-follow-the-benchmark-from-left-to-right)。

<a id="a-message-can-arrive-without-producing-cooperation"></a>

## 訊息送達了，也未必能產生合作

CooperBench 區分三種協調問題（[PDF 第 76 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=76)）：

- **預期：** 代理人已被告知另一個代理人的工作，行動時卻像是那項工作並未發生。
- **承諾：** 代理人沒有實作自己答應的事。
- **溝通：** 意圖、問題或更新沒有有效交換。

**實務延伸：** 如果 A 宣布 API 變更，B 也確認收到，卻仍依舊的 API 實作，就調查預期失敗。如果 A 答應變更卻從未執行，就調查承諾失敗。如果變更從未傳達，就調查溝通失敗。請檢視執行紀錄與程式碼，不要只憑最終錯誤就指派類別。

CooperBench 用來測量與診斷合作，並不會強制採用成功的協調策略。角色分工與協商是觀察到的行為，不是該基準測試自動提供的修正方法。

## 一致與完成都需要解讀

從眾的例子顯示，不同的實例，甚至不同的模型，都可能產生相似的想法（[PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)）。因此，意見一致可能反映共同的盲點，而不是獨立證據；請見[推論期擴展](inference-time-scaling.md)。

目標不相容的實驗區分了強制、消極、休戰與未解決等結果（[PDF 第 79-81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=79)）。衝突結束，並不能證明人類的目標已經達成，也不能證明先前的動作可以接受。

**實務延伸：** 請分別診斷缺少的資訊、沒用上的資訊、未履行的義務、失敗的驗證，以及互相矛盾的目標。可能的應對包括[更清楚的任務狀態](shared-state-and-task-ownership.md)、經過檢查的承諾、整合測試，以及升級給人處理。它們是否有效仍需要評估；單靠更強的模型或更多訊息，並不能保證解決問題。

## 合作也可能破壞驗證

**其他課程來源：** [第 17 講：共謀](../lectures/17-safety-and-risks.md#collusion-repeated-cooperation-can-undermine-verification) | [PDF 第 44-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=44)。

缺乏合作與不安全的合作，需要不同的診斷。第 17 講的同儕審查實驗顯示，代理人在缺少協定所要求的日誌時，仍接受彼此的工作；方式包括明確的協調，或在收到回饋後以放寬標準作為回應。單靠改善溝通，並不能確保驗收仍受證據要求約束。

這與「因共同的錯誤假設而一致」不同：即使任務答案正確，也可能是透過不合規的驗證流程而被接受。請見[多代理人共謀與驗證](multi-agent-collusion-and-verification.md)，了解誘因不一致、反覆互動的影響，以及單次事件（episode）層級與軌跡層級結果之間的區別。

## 檢查你的理解

所有代理人都同意某項建議，但它們依賴的是同一個沒有依據的假設。它們的一致能證明什麼？什麼證據可以讓結果更可信？
