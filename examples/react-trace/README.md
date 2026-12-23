# 腳本化的 ReAct 示範

**腳本化示範，不呼叫 LLM。** 段落與決策都是固定的 Python 規則。本頁不會呼叫語言模型，也不是課程實驗。它沿用[第 1 講第 35–37 張投影片](../../lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)中 Apple Remote 範例的結構。簡短的執行紀錄放在該講的那一節；本頁則保留同一組執行的目的、預期、程序與結論。

這個問題沒有出現在 Stanford 的投影片中。

你不需要知道模型如何訓練，也不需要執行推論或呼叫 API。所有選擇都是 `react_trace.py` 中的一般 Python 規則。本頁也不是重播[這本代理人書](https://github.com/bojieli/ai-agent-book)中儲存的執行紀錄。

本頁有兩種使用方式。

- **閱讀。** 先讀目的與預期，再看圖片與記錄下來的輸出，最後讀結論。
- **用程式開發代理人修改。** 把最後的提示詞貼到 Claude Code、Codex 或 Cursor。代理人會改動一個字詞，再重複這個程序。

## 目的

第 1 講說，代理人迴圈與單憑既有信念作答不同。[第 35–36 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)透過 Apple Remote 的執行紀錄展示了一次這種差異：推理可能保留錯誤的信念，而搜尋結果可以決定下一次搜尋。[第 37 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現 ReAct 與思維鏈的結果，以及包括幻覺在內的錯誤分析。投影片給出了整個故事與最終答案「鍵盤功能鍵」（keyboard function keys），但沒有把只憑信念的答案與搜尋得到的答案並列，也沒有顯示同一個問題在以下情況會怎麼樣：段落不相關、段落只是看起來像答案，或缺少轉向的句子。後面這些比較，包括 brightness 與證據不足的對照，都是為本頁撰寫的延伸。

這份筆記讓你不必訓練模型或執行推論，就能讀懂這個迴圈。設計這項實驗，是為了讓讀者看見每個答案的成因。問題與初始信念各只有一個，而且保持固定；會改變的只有段落與閱讀規則。決策以程式碼寫成，因此每一行輸出都能追溯到一條規則，而不是取樣自模型。問題、段落，以及 `volume`、`F14`、`brightness` 這幾個詞，都是為本頁撰寫的，這樣執行就不會依賴投影片原本的用詞。

## 預期

只憑信念的答案，以及會改變下一次查詢的搜尋，這兩項預期都來自課堂的 Apple Remote 問題。在[第 35 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)中，沒有新觀察的推理可能保留錯誤的事實。在[第 36 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)中，ReAct 的執行紀錄會搜尋，其中一個結果決定了下一次搜尋；投影片的答案是**鍵盤功能鍵**。[第 37 張投影片](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現結果與包括幻覺在內的錯誤分析。第 5 與第 6 次執行延伸了這個腳本化範例：以兩條規則閱讀同一個句子。

本頁保留這種結構，並使用為這份筆記撰寫的問題。在看輸出之前，對七次執行的預期如下。

| 執行 | 閱讀輸出之前陳述的預期 |
| --- | --- |
| 1 | 段落可以取用，但沒有搜尋。答案維持初始信念 `volume`。 |
| 2 | 第一個結果說這個遙控器是為某個鍵盤製作的。下一次查詢含有 `keyboard`，這個詞並不在問題中。答案是取自第二個結果的 `F14`。 |
| 3 | 第一個段落已經說明綠色按鈕會送出什麼。執行在一次搜尋後停止，回答 `F14`。 |
| 4 | 打開的段落沒有回答問題。下一次搜尋什麼都沒找到，記錄為 `no matching passage`。答案是 `insufficient evidence`，不會重新採用信念 `volume`。 |
| 5 | 段落說遙控器會調整亮度，而閱讀規則接受第一個看起來像事實的句子。答案是 `brightness`。這條閱讀規則是腳本化範例的延伸。 |
| 6 | 以更嚴格的規則閱讀同一段落：句子必須提到綠色按鈕。再次搜尋什麼都沒找到，記錄為 `no matching passage`。答案是 `insufficient evidence`。 |
| 7 | 缺少會讓搜尋轉向的句子。執行記錄了一次針對原始問題的搜尋，以及觀察 `no matching passage`。它不會自行編造關於鍵盤的查詢，答案是 `insufficient evidence`。 |

每次執行都使用同一個問題與同一個初始信念：「Northwind 桌上型遙控器的綠色按鈕有什麼作用？」（What does the green button on the Northwind desk remote do?）信念是 `volume`。會改變的是段落與閱讀規則。

## 程序

固定不變的是：問題、信念 `volume`，以及 `react_trace.py` 中的三條決策規則。各次執行之間改變的是：有哪些段落可用，以及閱讀規則是嚴格還是急切。

這個程序不呼叫模型。它的做法是：

1. **只憑信念**，用於第 1 次執行。不搜尋，回答 `volume`。已經開始搜尋的執行不會再回到 `volume`。
2. **選擇段落。** 查詢的焦點是去掉「what」與「do」等詞之後的最後一個實詞。這個問題的焦點是 `remote`。只有含有該焦點的段落才能打開。程序會從中挑選與查詢共同字詞最多的段落。
3. **決定是否停止。** 嚴格規則用於第 2、3、4、6、7 次執行，只根據「green button sends X」形式的句子作答。急切規則用於第 5 次執行，也會根據「adjusts X」或「means X」作答。如果都不符合，而句子寫著「originally made for the Y」，下一次查詢就是 Y。如果搜尋沒有打開任何段落，仍會記錄該次查詢，觀察為 `no matching passage`，答案則是 `insufficient evidence`。第 1 次執行永遠不會到達這個步驟，因為它完全不搜尋。

七組段落就是下方紀錄中印出的內容。第 1 與第 2 次執行共用那組兩個段落。第 5 與第 6 次執行共用關於亮度的句子，只有閱讀規則不同。第 7 次執行保留 `F14` 的句子，並移除轉向的句子。

### 執行印出了什麼

這些圖片就是觀察結果，以程式印出的相同字詞繪製。第一張圖是第 1–3 次執行，第二張圖是第 5 與第 6 次執行。

![沒有搜尋時回答 volume。第一次搜尋說遙控器是為鍵盤製作的。第二次搜尋回答 F14。](images/two-hop.png)

![句子說遙控器會調整亮度。一種停止方式回答 brightness，另一種回答 insufficient evidence。](images/trap.png)

下方區塊是 `python3 examples/react-trace/main.py` 的輸出，複製到本頁。測試會把它與新的一次執行比較，因此修改程式時，必須在同一個 commit 中更新這份副本。

<!-- actual-output:start -->
```text
Scripted illustration, no LLM call
Question: What does the green button on the Northwind desk remote do?
Initial belief: volume

--- 1. Answer from the initial belief ---
Passages:
  - The Northwind desk remote was originally made for the Northwind keyboard.
  - On the Northwind keyboard, the green button sends F14.
Searches: none
Answer: volume
Stop: prior

--- 2. Search, then follow the first result ---
Passages:
  - The Northwind desk remote was originally made for the Northwind keyboard.
  - On the Northwind keyboard, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote was originally made for the Northwind keyboard.
Search 2
  query: Northwind keyboard
  saw: On the Northwind keyboard, the green button sends F14.
Answer: F14
Stop: answered

--- 3. The first passage already answers ---
Passages:
  - On the Northwind desk remote, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: On the Northwind desk remote, the green button sends F14.
Answer: F14
Stop: answered

--- 4. No passage answers ---
Passages:
  - The Northwind desk remote ships with a cloth pouch.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote ships with a cloth pouch.
Search 2
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained

--- 5. Trap: stop on the first fact-like sentence ---
Passages:
  - The Northwind desk remote adjusts brightness.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote adjusts brightness.
Answer: brightness
Stop: answered

--- 6. Trap: stop only when the sentence names the green button ---
Passages:
  - The Northwind desk remote adjusts brightness.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote adjusts brightness.
Search 2
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained

--- 7. The redirect passage is missing ---
Passages:
  - On the Northwind keyboard, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained
```
<!-- actual-output:end -->

要再次印出，請在 repo 根目錄執行：

```bash
python3 examples/react-trace/main.py
python3 examples/react-trace/test_react_trace.py
```

第二個命令會檢查七次決策，並確認複製的輸出仍與新的一次執行相符。看到 `Ran 8 tests` 與接著的 `OK`，表示這些檢查通過，並不是另一個答案。圖片只供示意；圖片有變動時，請自行查看，測試不會比較像素。

| 執行 | 程序如何產生印出的內容 |
| --- | --- |
| 1 | 只憑信念。兩個段落有顯示，但被忽略。 |
| 2 | 第一個段落含有 `remote`，並說遙控器是為 Northwind 鍵盤製作的。嚴格規則沒有看到「green button sends」，因此下一次查詢變成 `Northwind keyboard`。該查詢的焦點是 `keyboard`。第二個段落含有這個詞，並說綠色按鈕送出 `F14`。 |
| 3 | 唯一的段落含有 `remote`，而且已經說綠色按鈕送出 `F14`。 |
| 4 | 關於布袋的句子含有 `remote`。它不符合任何一條閱讀規則，也沒有轉向資訊。下一次搜尋沒有打開任何段落，記錄為 `no matching passage`。 |
| 5 | 急切規則符合「adjusts brightness」，於是停止。 |
| 6 | 同一個句子不符合「green button sends」，也沒有轉向資訊。下一次搜尋沒有打開任何段落，記錄為 `no matching passage`。 |
| 7 | `F14` 的句子不含 `remote`。針對原始問題的搜尋記錄為 `no matching passage`。沒有「originally made for」的句子，程序就不會形成關於鍵盤的查詢。 |

## 結論

記錄下來的輸出符合七項預期。

| 執行 | 記錄的答案 | 與預期的一致之處 |
| --- | --- | --- |
| 1 | `volume`，沒有搜尋 | 沒有檢索任何內容時，會保留初始信念，與第 35 張投影片相同。 |
| 2 | 第二次查詢為 `Northwind keyboard`，答案為 `F14` | 一次觀察改變了下一次查詢，與第 36 張投影片相同。投影片自己的答案仍是「鍵盤功能鍵」；`F14` 是為本頁撰寫的替代內容。 |
| 3 | 一次搜尋後回答 `F14` | 第一個觀察已經回答問題時，迴圈就停止。 |
| 4 | `insufficient evidence`，觀察為 `no matching passage` | 關於布袋的段落不會讓信念 `volume` 恢復。可以看到後續搜尋失敗。 |
| 5 | `brightness` | 對急切規則來說，看起來像事實的句子就足夠。這條規則是腳本化範例的延伸。 |
| 6 | `insufficient evidence`，觀察為 `no matching passage` | 對嚴格規則來說，同一個句子並不足夠。第 5 與第 6 次執行是本頁的延伸：兩條閱讀規則，一個句子。 |
| 7 | 一次搜尋，觀察為 `no matching passage`，答案為 `insufficient evidence` | 移除轉向的句子，關於鍵盤的查詢也就消失。這次有嘗試搜尋，與完全不搜尋的第 1 次執行不同。 |

這組執行能支持的結論很有限。固定規則在這些段落上執行了第 35–36 張投影片的迴圈：觀察可以提供下一次查詢。另外，本頁的延伸顯示，閱讀規則改變時，同一個觀察可能得出兩種答案。是否一致，是把輸出與上述預期比較後確認的。

課堂的下一張投影片談自我一致性，它結合數條推理路徑，但沒有新的觀察。這個程序並不這麼做。規則是為這個迴圈撰寫的，因此結果相符並不能顯示語言模型會選擇同樣的搜尋。編輯上下文、為段落排序與檢查工具引數，都是另外的練習。

## 改變一處，重複程序

在 Claude Code、Codex 或 Cursor 中開啟這個 repo，貼上：

> 我正在用這個 repo 學習代理人迴圈。我不需要關於模型訓練或推論的說明。請閱讀 `examples/react-trace/README.md` 與 `examples/react-trace/react_trace.py`。在 repo 根目錄執行 `python3 examples/react-trace/main.py`。把輸出與 README 中的預期及記錄的輸出比較。用日常語言告訴我，第一次搜尋結果中的哪個詞出現在第二次查詢裡，以及為什麼第 5 區塊與第 6 區塊的結果不同。接著在 `react_trace.py` 中把陷阱段落的 `brightness` 改成 `warmth`，再次執行程式，只給我看有變動的行。等我看過結果後還原檔案，除非我說要保留修改。不要加入 API 金鑰、下載模型或開始訓練。

你應該會看到代理人提供：

1. 命令輸出，以及與預期的簡短比較。第 2 次執行的第二次查詢應該含有 `keyboard`。
2. 修改之後，第 5 次執行回答 `warmth`，第 6 次執行仍回答 `insufficient evidence`。
3. 除非你要求保留修改，否則段落會還原為 `brightness`。

代理人會執行這個程序，並與你一起完成這項小修改。上述的預期、紀錄與結論，仍是未修改版練習的紀錄。
