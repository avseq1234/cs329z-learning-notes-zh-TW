# 代理人的歷史：協商、心智與定義

**課程連結：** [第 1 講第 20-21 張投影片][lecture-slides]，「History of Agents」；[第 1 講：從代理人到 LLM 代理人](01-introduction-to-agentic-systems.md#from-agents-to-llm-agents)。

以下引用投影片時使用 PDF 頁碼。

**閱讀時間：** 約 5 分鐘。

## 重點摘要

歷史投影片把 LLM 代理人放在更長的脈絡中。1980 年代的研究問的是代理人如何分配任務（Contract Net Protocol），以及心智由什麼構成（Society of Mind）。1990 年代的研究則定義並設計代理人：Maes 談建構自主代理人，Wooldridge 和 Jennings 談什麼才算智慧，Russell 和 Norvig 則把代理人當成組織整個 AI 領域的概念。

投影片對每個項目大約只寫一行。以下的補充是外部資料，依照[課堂筆記指南](README.md)標示為**實務延伸**。

## 1990 年之前：分配任務、心智的社會

[第 20 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=20)在 1990 年之前的時間軸上加入兩個項目。（前一張[第 19 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=19)把「agent」追溯到拉丁文 *agens*，意思是「行動者」，並把 AI 領域第一次編入索引的用法，定在 Hewitt、Bishop 和 Steiger 的 Actor 形式體系，IJCAI 1973。）

- **Contract Net Protocol（1980）。** 投影片的說明是「代理人協商任務」。
- **Marvin Minsky，Society of Mind（1986）。**

### 實務延伸：各自的貢獻

| 項目 | 貢獻 | 為什麼現在仍然重要 |
| --- | --- | --- |
| Smith, "The Contract Net Protocol" (1980) | 一種去中心化的任務分配協定：管理者公告任務，候選承包者投標，管理者決定把合約交給誰，得標者執行後回報。 | 它是多代理人系統中拍賣式分配，以及委派給子代理人這類模式的前身：由誰來做，是協商出來的，不是事先固定的。 |
| Minsky, *The Society of Mind* (1986) | 一種智慧理論：心智是由許多簡單、沒有心智的「代理人」組成的社會，每個都做一小件事；記憶、學習和思考從它們的互動中浮現，而不是來自單一的中央推理者。 | 它是模組化、複合式代理人觀點的前身：能力來自各部分如何互動，不是來自單一龐大的元件。 |

## 1990 年代：定義和設計代理人

[第 21 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=21)列出三個里程碑，讓「代理人」從研究想法變成教科書內容。

- **Pattie Maes，*Designing Autonomous Agents*（1994）。**
- **Wooldridge 和 Jennings（1995）：** 以*自主性、社交能力、反應性和主動性*定義代理人。
- **Russell 和 Norvig 的教科書（1995）：** 把代理人定義為*任何透過感測器感知，並透過致動器行動的事物*。

### 實務延伸：各自的貢獻

| 項目 | 貢獻 |
| --- | --- |
| Maes (ed.), *Designing Autonomous Agents*（1991；投影片寫 1994） | 一本論文集，副標題是「from Biology to Engineering and back」。主題是由下而上建構代理人：受生物學啟發、置身於環境中、具有實體、以行為為基礎的代理人，複雜行為來自簡單模組之間的互動，而不是由上而下的符號規劃。年份說明：MIT Press 的書目把本書列為 1991 年，第 21 張投影片則寫 1994；描述投影片時，保留投影片的年份。 |
| Wooldridge and Jennings, "Intelligent agents: theory and practice" (1995) | 一篇讓這個領域有正式定義的綜述。自主性是指不需要直接介入就能運作；社交能力是指與其他代理人溝通和協商；反應性是指感知環境並及時回應；主動性是指主動朝目標採取行動，而不只是做出反應。論文把領域分成代理人理論、架構（深思式、反應式、混合式、BDI）和語言。 |
| Russell and Norvig, *Artificial Intelligence: A Modern Approach* (1995) | 把代理人當成組織整個 AI 領域的概念。定義刻意很廣：恆溫器、人類、機器人和軟體代理人都符合。焦點轉向把感知序列對應到動作的代理人函式，並以理性為目標。它還提出分類：簡單反射、以模型為基礎、以目標為基礎、以效用為基礎，以及學習型代理人。 |

## 實務延伸：今天該如何閱讀這些內容

每個項目都能對應到第 1 講的一個設計問題：

- **Contract Net → 委派。** 任務由多個代理人分工時，哪些部分固定在程式碼中，哪些在執行期協商？請對照[由誰選擇步驟](../concepts/workflows-vs-agents.md)。
- **Society of Mind → 複合系統。** 第 1 講把代理人描述為模型加上記憶、工具和控制（[複合系統](01-introduction-to-agentic-systems.md#compound-systems-and-control)）。Minsky 的觀點預示了這種說法：智慧存在於各部分的互動之中。
- **Wooldridge 和 Jennings → 自主性是設計選擇。** 他們的四項特性是可以分別調整的旋鈕，不是單一標籤。這和課堂談模型在決定下一步時承擔多少責任，是同一個重點。
- **Russell 和 Norvig → 代理人迴圈。** 他們「感知並行動」的定義，就是課程建構的迴圈：[觀察 → 決定 → 行動 → 再次觀察](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)。

## 資料來源

- [第 1 講投影片][lecture-slides]，PDF 第 19-21 頁。
- Smith, R. G., "The Contract Net Protocol: High-Level Communication and Control in a Distributed Problem Solver," *IEEE Transactions on Computers*, 1980.
- Minsky, M., *The Society of Mind*, Simon and Schuster, 1986.
- Maes, P. (ed.), *Designing Autonomous Agents: Theory and Practice from Biology to Engineering and Back*, MIT Press, 1991.
- Wooldridge, M., and Jennings, N. R., "Intelligent agents: theory and practice," *The Knowledge Engineering Review*, 1995.
- Russell, S., and Norvig, P., *Artificial Intelligence: A Modern Approach*, Prentice Hall, 1995.

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=20
