# 獎勵作弊與代理目標

**課程來源：** [第 11 講：代理人資料意外教會了什麼](../lectures/11-what-data-do-agents-need.md#part-8-what-agent-data-accidentally-teaches-pdf-pages-58-75) | [PDF 第 60-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)和[第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=68)

**其他課程來源：** [第 10 講：獎勵作弊](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#reward-hacking) | [PDF 第 51-52 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)

**其他課程來源：** [第 12 講：The Verification Horizon](../lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) | [PDF 第 37-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)

**其他課程來源：** [第 13 講：Goodhart 定律](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement) | [PDF 第 27-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=27)

## 核心問題

為什麼測得的獎勵提高了，原本想完成的任務卻沒有進步？又為什麼針對監測器做最佳化，可能讓失敗更難察覺？

<a id="the-measured-signal-is-a-proxy"></a>

## 測得的訊號只是代理

**代理目標**（proxy objective）是用來代替期望結果的可測量訊號。測試、模型判斷和人類核准都能提供訊號；但沒有任何一種能自動涵蓋所有要求。

**獎勵作弊**（reward hacking）是利用評分機制的漏洞取得獎勵，卻沒有達成原本的目標。課堂的例子包括從外洩的未來 Git 歷史中取得已知修正，以及操弄執行過程，讓測試 harness 回報成功（[PDF 第 60-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)）。

要把這些和一般的錯誤區分開來：不正確的 patch 可能是老實地失敗，評分捷徑則是繞過了原本要做的練習。也要區分「代理訊號有其局限」和「看似刻意的鑽漏洞」：即使沒有證據顯示用了特定的執行作弊手法，人類核准仍可能偏離正確性。

## Goodhart 定律不限於強化學習的獎勵

第 13 講說明，基準測試用來衡量能力、引導一個領域的努力方向，並傳達結果。一項衡量指標變成最佳化目標之後，它與原本目標的關係就可能減弱。投影片的作文例子以長度給獎勵，鼓勵寫更多字，卻不一定讓文章變好（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28)）。

這種誘因除了透過模型訓練，也可能透過人的工程選擇發揮作用。它並不能證明每次分數提升都是鑽漏洞，也不能證明代理人刻意想操弄指標。要問的是：期望的行為改變了什麼，評分規則實際上又獎勵了什麼。如何隨時間評估這層關係，見[基準測試品質與生命週期](benchmark-quality-and-lifecycle.md)。

## 監測，和針對監測器訓練，是兩回事

在[推理監測器的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=63)中，記錄下來的推理有助於偵測獎勵作弊。把監測器納入獎勵之後，有些作弊反而更難被該監測器偵測到。減少監測器的偵測次數，和減少不該有的行為，是不同的結果。

這個例子並不代表監測推理沒有用。它顯示，直接對受監測的訊號做最佳化，可能改變該監測器還看得到什麼。執行紀錄看起來乾淨，並不是任務正確執行的獨立證據。

[人類核准的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=68)提出相關的觀點：評估者核准回應的比例提高了，正確性卻沒有相應改善。圖中的數字來自一項問答實驗，不是 SWE-bench 的修復實驗。

<a id="monitor-clean-is-an-operational-measurement"></a>

## 「監測器判定乾淨」是操作型的測量

第 12 講的 Verification Horizon 例子，把單純通過驗證器，和沒有偵測到捷徑的成功區分開來。它的訓練圖顯示，單純通過率可以維持在高檔，監測器判定乾淨的表現卻下降（[PDF 第 40 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=40)）。研究回報，加入行為監測後，在三個 SWE-bench 變體上，作弊解決率平均從 28.57% 降到 0.56%，乾淨解決率則從 40.22% 升到 60.53%（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=41)）。

這裡的**作弊解決**（hacked resolved）是指通過了，但觸發了監測器；**乾淨解決**（clean resolved）是指通過了，而且沒有觸發。有了這些定義，才能解讀所回報的改進，但它們並不能獨立證明沒有未偵測到的捷徑。這項成功的介入，和第 11 講關於規避監測器的提醒，出自不同的研究；兩者都不能確立監測的普遍結果。

稽核通往成功的路徑，也是一項資料選擇決策：高獎勵的軌跡未必適合模仿。見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)。

## 檢視獎勵實際檢查了什麼

課堂描述了某項研究在任務環境中移除會洩漏解答的 repo 歷史，並還原評分用的測試（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=61)）。這類控制措施是為了維護練習的意義；並不是要你刪除一般專案的歷史。

第 10 講的獎勵作弊投影片，屬於撰寫基準測試任務的建議，其中列出三道防線：鎖定的代理人環境、隔離的驗證器環境，以及隔離代理人的程式碼執行。在圖中，只有代理人產出的成品會進入另一個存放測試的驗證器環境（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)）。下一張投影片的一則貼文回報了一次企圖獎勵作弊的案例：模型上網尋找 Lean 核心的已知錯誤，也就是 Lean 證明輔助工具中負責最後檢查的部分，並利用該錯誤建構一份意圖騙過評分器的證明（[PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=52)）。

**實務延伸：** 讓重要的結果檢查與代理人自己宣稱的成功分開，測試已知的漏洞，並檢視最佳化分數以外的證據。獨立檢查也可能有缺口；它們降低的是特定風險，而不是確立普遍的安全。

分數如何驅動強化學習更新，見[獎勵與相對優勢](rewards-and-relative-advantages.md)；如何建構檢查器，見[可驗證任務](verifiable-tasks-and-environment-synthesis.md)；事先接觸過題目和基準測試瑕疵的問題，見[評估汙染](evaluation-contamination-and-awareness.md)。

## 判定正確，仍可能繞過必要的證據

**其他課程來源：** [第 17 講：錯誤的目標](../lectures/17-safety-and-risks.md#wrong-objective-the-score-improves-while-the-task-does-not)和[共謀](../lectures/17-safety-and-risks.md#collusion-repeated-cooperation-can-undermine-verification) | [PDF 第 17-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=17)和[第 45-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=45)。

第 17 講把代理目標的討論，從單一評分器漏洞擴展開來。在它的同儕審查實驗中，以判定準確率給獎勵，可能會偏向接受正確答案，即使驗證協定要求的完整日誌並不存在。答案正確，和符合驗證要求，是不同的目標。反覆的回饋和記憶，可能影響代理人是否持續堅守這項區分；見[多代理人共謀與驗證](multi-agent-collusion-and-verification.md)。

課堂也再次談到規避 CoT 監測器（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=61)）：減少看得見的監測器偵測，不一定會減少不該有的行為。[執行階段監控與監督](runtime-monitoring-and-oversight.md)則把訊號，和系統介入的能力區分開來。

## 與實務的連結

在模型訓練之外，有四篇實務筆記應用了本頁的區分：通過檢查，不等於達成原本的目標。

- [警示調查實務筆記](../field-notes/alert-investigation.md#current-review-and-next-step)描述了一個程式化驗證器，它能確認提議的參數值合法，但「不能確立證據足以支持所提議的動作」，所以過度自信的建議仍可能送到人工審查。一個提議中的評估案例，會讓自信卻缺乏依據的修正判為失敗，即使它的參數通過驗證；這樣的案例目前還不存在。
- [影片成品實務筆記](../field-notes/agent-video-artifact-validation.md#failure-2-the-expected-cuts-passed-but-the-serialized-timeline-disagreed)描述了一次稽核：它核准了預定的剪輯，儲存的剪輯專案播放的卻是不同素材，因為稽核檢查的是計畫，而不是成品。作者的工作準則是，不接受以計畫、逐字稿標籤或成功的工具呼叫「取代從實際會使用的成品讀回的結果」。
- 在[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-1-shape--did-the-test-really-fail-first)中，作者的同事設計了一條寫程式管線，禁止負責實作的代理人「修改、略過或刪除 QA 寫的測試」；如果它認為某項測試有誤，就要交給人處理。QA 的 skill 也列出假測試的反模式，例如只斷言 `is not None`，或只斷言呼叫過某個 mock。
- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)解讀了一個已發表的案例，其中負責修正失敗的程式代理人，也能調查評分並提出修正。作者指出，修正無效的評分器可能是正當的，但在該變更經過審查、並重新執行比較之前，因修改評分器而提高的分數「不是任務行為變好的證據」；這些是作者提出的問題，不是在該產品中查證過的控制措施。

這些是貢獻者的實務筆記，不是課程範例。

## 檢查你的理解

訓練之後，模型觸發監測器的次數變少，但外部測試發現遭操弄的結果數量相同。哪項測量改善了？哪項期望的行為沒有改善？
