# 用於程式撰寫的代理人與電腦介面

**課程來源：** [第 18 講：程式開發代理人與 harness 設計](../lectures/18-coding-and-software-agents.md#part-4-coding-agents-and-harness-design-pdf-pages-51-73) | [PDF 第 54-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=54)

## 核心問題

介面如何幫助程式開發代理人找到正確的程式碼、完成改動，並在指令失敗時恢復？

## 一起設計動作與回饋

**代理人與電腦介面（agent-computer interface，ACI）** 定義模型如何與電腦互動，包括可用的指令，以及指令所回傳回饋的格式。範圍更廣的[代理人 harness](agent-harness-design.md)（代理人執行框架）還負責管理執行迴圈、停止條件、權限，以及模型能看到哪些歷史。[SWE-agent 論文](https://arxiv.org/abs/2405.15793)

| 問題 | 介面選擇 |
| --- | --- |
| 搜尋找到許多相符結果。 | 放得下時，一起回傳相符的檔案與行。如果結果太廣，就要求模型縮小查詢範圍。 |
| 輸出整個檔案，使相關程式碼淹沒其中。 | 顯示有範圍限制的視窗，附上檔名與行號，並讓模型要求查看相鄰的行。 |
| 編輯可能讓檔案處於無效狀態。 | 檢查提議的編輯是否有語法錯誤；若拒絕，就保留原檔，並連同錯誤回傳受影響的行。 |
| 指令沒有回傳文字。 | 明確說明它沒有輸出。成功的指令也可能沒有輸出，所以要把執行狀態作為獨立證據保持可見。 |

SWE-agent 的例子說明，呼叫之後的輸出設計為什麼重要。語法檢查可以避免損壞的編輯影響下一步，但編輯是否解決 issue，仍要由行為測試判定。同樣的設計問題如何出現在其他工具，請見[工具的可讀性](tool-legibility.md)。[PDF 第 58-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=58)

## 測試介面改動

**消融實驗（ablation）** 會改變或移除一個元件，以估計它的貢獻。在課堂的 SWE-bench Lite 例子中，把摘要式搜尋換成一次顯示一筆結果，在所回報的設定中，解決率從 18% 降到 12%。這項結果只適用於受測的模型、介面與任務。後來 mini-SWE-agent 等例子說明，隨著模型改變，同樣的取捨值得重新檢視。[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=62) · [PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=70)

**實務延伸。** 要測試新的搜尋介面，請固定模型、任務、額度與評分器。比較任務成功率與搜尋回合數，並檢查執行紀錄，看代理人是否更早找到相關檔案。這有助於區分介面真的較好，還是該次執行只是花更多時間搜尋。請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)。

## 檢查你的理解

某個指令成功結束，什麼都沒有印出。harness 可以立即告訴模型什麼？如果代理人需要確認指令做出了預期的改動，應該檢查什麼？
