# 何時決定下一個動作

**課程來源：** [第 6 講：推理與行動模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-3-reasoning-and-acting-patterns-pdf-pages-31-54) | [PDF 第 33-54 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=33)

## 核心問題

模型應該在每次觀察之後選擇動作，還是在執行前先規劃好幾個動作？

<a id="two-decision-schedules"></a>

## 兩種決策時程

在 **ReAct** 中，模型對目前狀態進行推理、選擇動作、看到結果，然後再次決定（[PDF 第 33-34 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=33)）。如果某個觀察可能改變接下來值得做的事，這種方式就有幫助。不過，每次新決策都可能需要再呼叫一次模型，代理人也需要有停止的方法。[第 1 講](../lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)把 ReAct 與從不行動的推理做了比較。

**ReWOO** 先寫出一份為中間結果命名的計畫，再由工作者執行步驟，最後由求解者使用證據（[PDF 第 47-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=47)）。**LLMCompiler** 以圖表示相依關係，讓獨立的步驟平行執行，有相依的步驟則等待；它的設計可以在觀察顯示有必要時重新規劃（[PDF 第 50-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=50)）。規劃可以省去重複的思考，並找出平行工作的機會。但如果第一個結果應該改變後面的步驟，它也可能太早鎖定某條路線。

| 要問的問題 | 優先考慮 |
| --- | --- |
| 下一個觀察會不會讓計畫的其餘部分失效？ | 在該觀察之後重新決定。 |
| 步驟是否已知，相依關係是否清楚？ | 規劃一次，交由程式碼執行。 |
| 有些步驟能不能不靠彼此的結果就執行？ | 平行執行這些步驟，再合併輸出。 |
| 是否有影響重大的副作用？ | 不論採用哪種規劃方式，都在執行邊界驗證並授權。 |

這裡的選擇是*何時*請模型做新的決策。**CodeAct** 則是另一個軸：它把動作表達成程式碼，因此迴圈與計算可以在單一動作內執行（[PDF 第 44-46 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=44)）。至於程式碼能不能改變環境，仍是另外的[執行邊界](tool-interfaces-and-execution-boundaries.md)問題。

## 與實務的連結

[警報調查的實務筆記](../field-notes/alert-investigation.md)讓已知的查詢與參數保持程式化，不需要再請模型逐一選擇規定的檢查。模型對證據的解讀仍是獨立的判斷。這是實務上的比較，並不是主張該系統實作了 ReWOO 或 LLMCompiler。

## 檢查你的理解

有兩次搜尋彼此獨立，但有一項計算需要兩者的結果。哪些可以平行執行？如果第一個結果可能顯示第二次搜尋並不必要，你仍會事先規劃兩次搜尋嗎？
