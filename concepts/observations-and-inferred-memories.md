# 觀察與推論出的記憶

**課程來源：** [第 7 講：反思式記憶整合](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56) | [PDF 第 50-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=50)

## 核心問題

我們如何區分代理人觀察到的內容與推論出的內容，並避免推論變成無人質疑的事實？

## 經驗與詮釋扮演不同角色

Reflexion 把經過評估的嘗試轉成教訓，供之後的嘗試使用。Generative Agents 則在同樣包含觀察的記憶流中，加入更高層次的反思與計畫（[PDF 第 51-55 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=51)）。反思可以讓經驗更容易重複使用，但也加入了詮釋。

| 記憶類型 | 代表什麼 |
| --- | --- |
| **觀察或情節** | 記錄發生了什麼，或有人回報了什麼 |
| **摘要** | 對素材的濃縮敘述 |
| **反思或推論** | 從素材推導出的教訓、關係或更廣的結論 |

這些類別可能重疊：摘要可以含有推論，觀察也可能錯誤或不完整。區分它們，有助於找出一項說法依據的是什麼證據。本講的架構回顧明確警告，反思式的抽象化可能引入沒有依據的結論（[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=66)）。

## 使用者模型中帶有信心權重的命題

第 19 講的 **General User Model（GUM）** 把推論出的知識或偏好，表示為帶有信心估計的命題。一則要求提供投影片的訊息是觀察。說當事人一直拖著沒有準備投影片，就加入了推論，用來解釋投影片為什麼還沒完成。新證據到來時，GUM 會檢索相關命題，並可合併或修訂它們，包括其信心。之後若有訊息說明截止日期改了，就可能改變原本的詮釋。[第 19 講：GUM 如何更新模型](../lectures/19-proactive-agents.md#how-gum-updates-its-model) · [PDF 第 24–25 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=24)

信心描述的是推論正確的可能性。根據它提出的建議是否有幫助，則需要另外判斷時機和使用者的需求。[混合主導互動與打斷時機](mixed-initiative-interaction-and-interruption-timing.md)

## 實務延伸：保留結論的依據

三次預訂早上的班機是情節。「使用者偏好早班機」則是推導出來的說法。這些選擇也可能是票價或會議時間造成的。「使用者永遠偏好早班機」是更強的主張，那些情節並不能證明它。

要讓這類推論可以審查，請保留支持它的情節、適用範圍，以及使用者是否確認過。之後的證據若與它矛盾，就加以修訂。這些是從本講的取捨推導出來的設計建議，並不是本講介紹的所有架構都實作了的出處系統。**出處**（provenance）是指資訊從哪裡來、如何推導而得。

保留來源紀錄並不保證正確，但能讓結論有辦法查核。[記憶更新與遺忘](memory-updates-and-forgetting.md)涵蓋修訂；[以回饋為依據的修訂](feedback-grounded-revision.md)涵蓋有用的教訓需要哪些證據。反思經驗不一定要改變模型權重：產生的文字可以透過上下文提供。

## 與實務的連結

三篇實務筆記描述了設計上會保留結論依據的系統：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-2-meaning--is-the-conclusion-grounded-and-was-the-verification-actually-run)描述一條程式開發管線，其中的實體分析 skill 要求決策日誌「把 API 規格寫明的內容，與為了讓 schema 可行而推論的內容分開」，並為每個遭否決的候選實體記錄理由。作者把這條規則對應到本頁：「保留結論的依據」。
- [個人代理人 OS 實務筆記](../field-notes/personal-agent-os-memory.md#reading-this-against-lecture-7)描述一條記憶整合管線，其日記範本把「我學到什麼」與「洞見與想法」分開，洞見卡片則帶有 `source:` 路徑。作者認為這個路徑就是本頁建議保留的出處。
- [從觀察到規則實務筆記](../field-notes/observation-to-rule-promotion.md#from-observation-to-rule)描述一項每週工作：有日期的觀察一旦達到門檻，就升級為保存更久的規則；門檻包括「驗證超過一次」，升級後的條目也會保留證據。作者把升級解讀為保留本頁建議的出處，但該工作的清理步驟，隨後會從觀察檔中刪除已升級的觀察，這「從工作檔案中移除了那份出處」。原始觀察仍留在封存檔中，而該工作沒有步驟會重新檢查它們，或淘汰已失去支持的規則。

[推論歸因實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#approach-and-evidence)追蹤了失去這種依據後發生什麼事：摘要「用姓名取代了指涉不明的代名詞」，專案頁面沿用了這些敘述，之後的答案就採用了那些具名的行為者。作者的撰寫規則現在要求，把筆記濃縮成專案頁面時，必須保留「推論歸因」標記；作者說明這是對紀錄寫法的要求，而不是對遵守情況的量測。

這些是貢獻者的系統，不是課程例子。

## 檢查你的理解

助理觀察到使用者多次預訂早班機，並推論這是永久的偏好。哪些證據支持這項說法？還有什麼其他解釋？如果使用者後來選了晚班機，應該改變什麼？
