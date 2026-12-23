# LangGraph 編排：可執行的 notebook

第 5 講用 LangGraph 建立了一個小型行事曆工作流程：讀取請求、檢查是否有標題、日期與時間，再加入行事曆。這份 notebook 用可以執行與修改的程式碼，重新建立該工作流程。你不需要模型 API 金鑰。課堂中呼叫模型的兩個步驟，在這裡改用簡單的 Python 替身。

**這是貢獻者的範例，不是課程實作。** 它是為這些筆記撰寫的，依循[第 5 講第 3 部分](../../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)。第 6 節會停下來等人核准寫入行事曆（只是模擬：它只會印出活動），這超出了投影片的範圍。課堂是用 Temporal 而不是 LangGraph 來談這種持久性（[第 5 部分](../../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122)）。

部分程式碼依 MIT License 改編自 [LangChain Academy](https://github.com/langchain-ai/langchain-academy)。細節請見下方的「來源與授權」。

由 [@Chu-c-git](https://github.com/Chu-c-git) 貢獻。

## 目的

這份 notebook 幫助你回答兩個問題：

- 在這個工作流程中，由誰決定接下來發生什麼：Python 程式碼、人，還是模型？
- 執行如何在寫入行事曆之前停下來、等人處理，再從中斷的地方繼續？

<details>
<summary><strong>內容說明</strong></summary>

| Notebook 章節 | 你會學到什麼 | 課堂在哪裡談到 |
| --- | --- | --- |
| 1. 狀態、2. 節點 | 狀態是每個步驟都能讀取的共用資料。每個步驟只回傳自己改變的欄位。 | [第 3 部分](../../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)，[PDF 第 53-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=53) |
| 3. 條件路由、5. 執行兩條路徑 | 由 Python 函式選擇下一步，所以這個圖是工作流程，不是代理人。 | [帶條件的行事曆工作流程](../../lectures/05-frameworks-and-orchestration.md#a-conditional-calendar-workflow)，[PDF 第 66-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=66) |
| 4. 將圖視覺化 | 呈現這個圖允許的所有路徑。 | [帶條件的行事曆工作流程](../../lectures/05-frameworks-and-orchestration.md#a-conditional-calendar-workflow)中的路由圖 |
| 6. 暫停等待人工核准 | 寫入之前，由人核准、編輯或拒絕活動。 | 投影片中沒有。課堂筆記說，工作流程可以「暫停等待核准」（[回顧](../../lectures/05-frameworks-and-orchestration.md#recap-dspy-langgraph-and-langchain)），而且預先建好的代理人範例，並不表示模型可以不經檢查或核准就採取動作（[代理人迴圈](../../lectures/05-frameworks-and-orchestration.md#an-agent-loop-uses-a-different-edge-decision)）。 |

</details>

## 動手執行

你需要：

- [uv](https://docs.astral.sh/uv/)。它會讀取 `.python-version`，必要時替你下載 Python 3.13。
- 網路連線，只在繪製圖片時需要。

這樣就夠了。`uv sync` 會依 `uv.lock` 中的確切版本，安裝 `langgraph` 與 `notebook` 這兩個套件。

在 repo 根目錄執行：

```sh
cd examples/langgraph-orchestration
uv sync                              # create .venv and install the locked versions
uv run jupyter notebook langgraph_orchestration.ipynb
```

沒有 uv？請使用 Python 3.12 以上版本與 `requirements.txt`：

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook langgraph_orchestration.ipynb
```

已於 2026-12-05 使用 Python 3.13.18、langgraph 1.2.25、langchain-core 1.9.1、pydantic 2.14.4 與 notebook 7.6.6 測試。

圖片來自 `draw_mermaid_png()`，它會把圖送到線上服務。如果沒有網路，可以改用 `print(graph.get_graph().draw_mermaid())`，以文字印出圖。

<details>
<summary><strong>在 VS Code 中執行</strong></summary>

如果你在 VS Code 中開啟整個 repo，kernel 選擇器不會顯示這個資料夾的 `.venv`，因為 VS Code 只會在你開啟的資料夾最上層尋找。只要指定一次路徑即可：

1. 在這個資料夾執行 `uv sync`，讓 `.venv` 存在。
2. 開啟命令選擇區，執行 **Python: Select Interpreter**，並選擇 **Enter interpreter path...**。
3. 在 Windows 上輸入 `examples/langgraph-orchestration/.venv/Scripts/python.exe`，在 macOS 與 Linux 上輸入 `examples/langgraph-orchestration/.venv/bin/python`。
4. 在 notebook 中開啟 kernel 選擇器，選擇 **Select Another Kernel** → **Python Environments** → `langgraph-orchestration`。如果清單中沒有，請重新整理。

或者跳過這些步驟：直接把 `examples/langgraph-orchestration` 當作 VS Code 資料夾開啟，VS Code 就會自己找到 `.venv`。

</details>

<details>
<summary><strong>來源與授權</strong></summary>

notebook 的部分內容來自以下 [LangChain Academy](https://github.com/langchain-ai/langchain-academy) notebook，並改寫成符合第 5 講的行事曆工作流程。

| 來源 notebook | 用在哪裡 | 改了什麼 |
| --- | --- | --- |
| [Module 2：`state-schema.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-2/state-schema.ipynb) | 1. 狀態、2. 節點、3. 條件路由 | 第 2 節保留隨機的「心情」圖作為暖身，並把狀態重新命名為 `MoodState`。第 3 節把隨機選擇換成檢查行事曆欄位是否已填。 |
| [Module 3：`dynamic-breakpoints.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/dynamic-breakpoints.ipynb)、[`breakpoints.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/breakpoints.ipynb)、[`edit-state-human-feedback.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/edit-state-human-feedback.ipynb) | 6. 人工核准 | 原版暫停的是正在呼叫工具的模型。這裡則是在寫入行事曆之前暫停，而且不需要模型 API 金鑰。 |

LangChain Academy 使用 MIT License，副本放在 [LICENSE-langchain-academy](LICENSE-langchain-academy)。它涵蓋的是改編自 LangChain Academy 的程式碼，不是整個資料夾。

<details>
<summary>MIT License 全文</summary>

```text
MIT License

Copyright (c) 2026 LangChain, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

</details>

## 相關筆記

- [第 5 講：框架與編排](../../lectures/05-frameworks-and-orchestration.md)
- [工作流程與代理人](../../concepts/workflows-vs-agents.md)
- [持久化執行與重試](../../concepts/durable-execution-and-retries.md)
- [Gemini LangGraph 研究迴圈實務筆記](../../field-notes/gemini-langgraph-research-agent.md)：對一個規模較大的開源 LangGraph 代理人所做的實作研究
