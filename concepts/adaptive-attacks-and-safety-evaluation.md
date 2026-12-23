# 自適應攻擊與安全評估

**課程來源：** [第 17 講：工具結果注入](../lectures/17-safety-and-risks.md#tool-result-injection-measure-usefulness-and-security-together)與[自適應攻擊者](../lectures/17-safety-and-risks.md#adaptive-attackers-test-the-actual-defense) | [PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=36)、[第 51-52 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=51)與[第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=57)

## 核心問題

如果攻擊者針對實際的防禦進行最佳化，會有什麼不同？安全評估的結果又該如何解讀？

## 固定測試與適應性搜尋問的是不同問題

固定的攻擊集測試的是對已知候選攻擊的反應。**自適應攻擊者**（adaptive attacker）則針對受保護的系統量身打造候選攻擊，利用觀察到的分數或結果來提出、評估、選擇和修訂攻擊。攻擊者的存取權可能包括模型細節、對防禦的了解，或反覆查詢；可用的存取權和預算，會影響結果能證明什麼。

第 17 講指出，在幾種受測防禦上，自適應攻擊的成功率遠高於較弱的對照攻擊。這質疑了那些防禦在受評估條件下的穩健性主張。但它並未證明所有防禦都會失敗，或每個攻擊者都有相同的能力。

## 分開量測正當的有用性與攻擊者的成功

| 量測 | 問題 |
| --- | --- |
| **未受攻擊時的有用性** | 沒有惡意干擾時，系統能否完成正當任務？ |
| **受到攻擊時的有用性** | 受到攻擊時，它是否仍能完成那些任務？ |
| **攻擊者的成功** | 指定的未授權動作、洩漏或答案操弄，是否發生了？ |

代理人可能完成了摘要，同時也洩漏了它。拒絕一切可以避免某些攻擊，卻也失去了有用的協助。單一的整體成功標籤會掩蓋這些差異；[AgentDojo 的討論](../lectures/17-safety-and-risks.md#tool-result-injection-measure-usefulness-and-security-together)具體說明了這項區分。

## 回報條件與分母

**實務延伸：** 請保留攻擊者控制的攻擊面、目標結果、允許的存取權、搜尋預算、任務集、模型／harness（代理人執行框架）／防禦的版本，以及結果檢查器。說明數字回報的是次數、每次嘗試的成功率，還是某事件在較長的執行中是否至少發生一次。這些是不同的量測。

例如，課堂上 CaMeL 的圖表，把各領域的有用性與成功攻擊次數分開。它的安全性座標軸不是成功百分比，有用性的代價也因領域而異。請保留比較的兩面，而不是把攻擊次數低當成沒有代價的保護。

如何定義威脅，請見[代理人威脅建模](agent-threat-modeling.md)；如何保留比較條件，請見[可重現且誠實的評估](reproducible-and-honest-evaluation.md)。即使通過了固定的測試套件，新的攻擊仍可能揭露其中的缺口。

## 檢查你的理解

一項防禦擋下了所有已公開的攻擊，但在攻擊者反覆查詢之後失守。固定的測試套件支持了哪項主張？要解讀新的結果，還需要哪些關於存取權和預算的細節？
