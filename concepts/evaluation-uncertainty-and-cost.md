# 評估的不確定性與成本

**課程來源：** [第 13 講：透明的報告](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#transparent-show-uncertainty-and-resource-use) | [PDF 第 67-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)

**其他課程來源：** [第 15 講：解讀報告的量測](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#read-the-reported-numbers-as-different-kinds-of-evidence)與[處理非確定性](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-5-handling-nondeterminism-pdf-pages-83-88)

## 核心問題

把重複執行的變異、不確定性與資源用量都納入考慮後，較高的分數能證明系統比較好嗎？

## 不要只看第一個分數欄

課堂的排行榜範例報告了以下數字（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)）：

| 投影片標示的系統 | pass@1 | 報告的 CI | 每項任務成本 | 輸出 token | 步驟 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `claude-fable-5 [max]` | 70% | +/-4% | $21.63 | 119k | 88 |
| `gpt-5.5 [xhigh]` | 67% | +/-6% | $7.23 | 46k | 82 |

這些是課堂在 2026 年 7 月的 DeepSWE 範例數字，每項任務執行四次，使用 mini-SWE-agent harness，並不是目前的排行榜報告。第一個系統的估計值高出三個百分點，每項任務的成本約為三倍。

這些資訊並沒有規定該選哪個系統。它說明了，只看分數會略過在效能與資源之間作決策所需的證據。

<a id="distinguish-the-estimate-from-its-uncertainty"></a>

## 區分估計值與其不確定性

點估計概括量測到的效能。信賴區間則描述在其建構方法下的統計不確定性。投影片把這些區間標為 CI，但在這裡沒有說明信賴水準或計算方式；不要從顯示的寬度推論這些細節。

**實務延伸：** 兩個區間重疊，本身並不是對效能差異的正式檢定，也不能證明兩個系統等效。要評估差異，需要底層的評估設計與適當的比較方式。本頁不會在課堂範圍之外，另外介紹區間估計量或顯著性檢定程序。

<a id="state-what-repeated-runs-estimate"></a>

## 說明重複執行估計的是什麼

重複試驗可以估計單次嘗試的成功率及其變異。只要數次嘗試中有任何一次成功就回報成功，回答的問題與彙整每次嘗試的結果並不相同。只挑出一次幸運的結果，稱它為 `pass@1`，就掩蓋了這項區別。

除了不確定性，也要報告任務數、每項任務的執行次數、彙整方式與排除項目。區間無法修正有偏差的任務選擇，也無法彌補沒有揭露的流程改動。請見[可重現且誠實的評估](reproducible-and-honest-evaluation.md)與[評估長時間執行的代理人](evaluating-long-running-agents.md)。

[重複試驗的成功與一致性](repeated-trial-success-and-consistency.md)列出每項任務的 `pass@k` 與 `pass^k` 估計量，並說明它們回答的不同問題。不要把整個基準測試的平均值取次方來計算一致性：各任務的成功模式可能非常不同。增加試驗，可以估計某個定義明確的量，但不會自動消除任務選擇偏差或評分器錯誤。

## 弄清楚數字量測的是什麼

第 15 講報告了幾種不可互換的量測：

| 量測 | 意義 | 不是什麼 |
| --- | --- | --- |
| 任務成功率 | 依任務評分規則，獲接受的嘗試所占比例。 | 對那些規則的獨立驗證。 |
| 評估者與人類的一致率 | 在參考案例上，判定相符的比例。 | 受評代理人的成功率，或普遍適用的評審準確率。 |
| Spearman 或 Kendall 相關 | 項目排名之間的關聯。 | 評分完全一致，或正確百分比。 |
| Pearson 相關 | 數值分數之間的線性關聯。 | 分數尺度相同，或評判正確的證明。 |

高度相關可以與校準差異並存；相近的整體成功率，也可能掩蓋互相抵銷的偽陽性與偽陰性。[以模型為評審](model-based-judging.md)說明評分機制；[評審偏誤與驗證](judge-biases-and-validation.md)涵蓋參考標籤、系統性影響與保留資料上的檢查。請把統計不確定性與評估者的效度，當成兩個不同的問題。

<a id="treat-resources-as-part-of-the-result"></a>

## 把資源視為結果的一部分

課堂在成功率之外，也報告成本、token 與步驟。它們描述資源用量的不同面向；光是步驟較少，不能證明成本較低；光是成本較低，也不能證明任務表現較好。

**實務延伸：** 依照預期用途的限制來比較系統，不要把每個結果都變成通用排名。增加嘗試與驗證，可以在消耗更多資源的同時改善結果。記錄整個程序的成本，包括選擇過程，並檢查[評估流程](benchmark-tasks-and-evaluation-protocols.md)是否支持所提出的主張。請見[推論期擴展](inference-time-scaling.md)。

## 檢查你的理解

一個系統報告 70% 的成功率，成本是另一個報告 67% 的系統的三倍，兩者區間重疊。根據這些數字，你能得出什麼結論？還有哪些問題沒有解決？你會要求哪些額外的設定與執行資訊？
