# 合成示範與資料出處

**課程來源：** [第 11 講：人類示範](../lectures/11-what-data-do-agents-need.md#part-3-human-demonstrations-pdf-pages-19-28)、[探勘資料](../lectures/11-what-data-do-agents-need.md#part-4-mined-from-the-web-and-world-pdf-pages-29-37)與[合成軌跡](../lectures/11-what-data-do-agents-need.md#part-5-synthesized-trajectories-pdf-pages-38-45) | [PDF 第 22-45 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=22)

## 核心問題

一份示範中，哪些部分是觀察到的、實際執行的、推論出的，或事後產生的？為什麼來源很重要？

<a id="track-the-origin-of-each-field"></a>

## 追蹤每個欄位的來源

**出處**（provenance）是指資訊從哪裡來、如何產生。一份示範可以混合好幾種來源：

| 來源 | 例子 | 能證明什麼 |
| --- | --- | --- |
| 直接記錄 | 人類示範期間擷取的螢幕狀態和鍵盤事件。 | 記錄下來的互動確實發生過。 |
| 執行期間產生 | 代理人在瀏覽器中依教學操作，並記錄動作和實際回應。 | 那些動作在該環境中執行過，並產生了那些回應。 |
| 從觀察推論 | 逆向動力學模型從螢幕變化重建動作標籤。 | 模型對動作的估計，不是直接擷取的輸入事件。 |
| 離線合成 | 語言模型寫下步驟或解釋，但沒有執行。 | 一份產生出來的候選示範，不能證明實際執行會成功。 |

這些區別是從本講的例子歸納而來，並不是認定某種來源在任何情況下都最好的排名。即使是忠實記錄的互動，也可能沒有完成任務。

## 先有指令與先有互動

[軌跡合成概覽](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=39)比較了兩種順序：

- **先有指令：** Synatra 從任務或教學開始，離線寫出步驟。AgentTrek 也使用教學指引，但會實際執行新的瀏覽器操作；兩者在執行方式上做了不同選擇。
- **先有互動：** OS-Genesis 和 NNetNav 從探索開始，之後再產生描述已完成行為的指令。這稱為逆向任務合成，或事後標注（hindsight labeling）。

推論出的任務標籤，可能錯誤描述一次真實的執行。同樣地，後來補上的解釋，並沒有記錄人類示範者內心的想法。[Mind2Web／OpenCUA 比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=28)區分了原始動作與後來加上的合成推理。

## 逆向動力學還原缺少的動作

正向動力學根據狀態和動作預測下一個狀態。**逆向動力學**（inverse dynamics）則從觀察到的狀態變化估計動作。VideoAgentTrek 運用這個概念，從螢幕錄影還原點擊和按鍵（[PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=36)）。結果是推論出的標籤，可能有歧義；它與輸入記錄器提供的證據並不相同。

**實務延伸：** 打包資料時，請保留欄位來源、來源版本、執行狀態和驗證結果。過濾器接受一個範例，只能證明它檢查過的項目，不能證明完全正確。示範如何成為訓練目標，請見[代理人軌跡](agent-trajectories-and-loss-masking.md)和[蒸餾](distillation-and-on-policy-learning.md)。

## 與實務的連結

有一篇實務筆記把本頁「追蹤每個欄位的來源」的觀點，用在從商業文件擷取的紀錄上，而不是示範上。[OCR 到 ERP 實務筆記](../field-notes/ocr-to-erp-validation-gates.md#what-the-batch-files-show)描述一個信用狀流程，由機器人把擷取的資料列輸入 ERP：如果程式碼無法對應銀行或客戶，或找不到交貨日期，就填入替代值、讓該列通過，而且只在執行日誌中記錄這次替代。在貢獻者的批次中（大多是測試執行），「65 個合格資料列中有 47 個帶有程式填入的值」；在貢獻者表示對正式環境 ERP 執行的一個批次中，有一列被機器人標為完成，其中帶有兩個預留值，而它在活頁簿中的那一列，對兩者都沒有任何標示。這是貢獻者的經驗，不是課程例子。

[參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs)追溯了用來為文件擷取評分的參考表中，各預期值的來源。文件中看得到的日期、由業務規則提供的結束日期，以及後台紀錄有但文件沒有的地址，各自需要不同的修正方式；作者提議在「每個有爭議的值旁邊記錄證據或業務規則，以及它的確認狀態」。作者把它標為提議的審查格式，而不是已完成、經共同確認的參考集。這同樣是貢獻者的經驗，不是課程例子。

## 檢查你的理解

一段真實的螢幕錄影，搭配模型產生的動作標籤和推理。哪些部分是觀察到的？哪些是推論或合成的？還需要什麼證據，才能證明任務成功完成？
