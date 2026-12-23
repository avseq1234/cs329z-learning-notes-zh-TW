# 你的第一個代理人迴圈

**實務延伸，不是課程實作。** 這是為這些筆記撰寫的小程式。本機的語言模型提出工具呼叫，由程式檢查並執行。它把[第 1 講：代理人迴圈](../../lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：工具呼叫時發生了什麼？](../../lectures/04-tool-use.md#what-happens-in-a-tool-call)中的迴圈，變成可以執行的程式。

與[腳本化的 ReAct 示範](../react-trace/README.md)不同，這裡的決策來自真正的模型，所以執行結果可能出乎你意料。

## 程式做什麼

模型會收到一個問題與兩個工具：

- **`lookup_term`** 從本 wiki 的[詞彙表](../../GLOSSARY.md)讀取定義。
- **`calculator`** 計算 `0.9 ** 3` 之類的算式。它只接受數字與 `+ - * / **`，因此模型提出的呼叫無法執行其他程式碼。

每個回合，程式都會把對話送給模型。如果回覆中提出工具呼叫，程式會逐一檢查（工具是否存在？引數是不是字串？）、執行，再把結果附加到對話。不合格的呼叫不會執行，而是把錯誤當作結果回傳給模型。如果模型的回覆沒有工具呼叫，該回覆就是答案。如果六個回合後仍沒有答案，程式也會停止。

預設問題需要用到兩個工具：一個查詢 `pass^k` 的意思，另一個負責計算。

> Look up pass^k in the glossary. If an agent succeeds on a task 90% of the time and its trials are independent, what is its pass^3?
>
> （在詞彙表中查詢 pass^k。如果代理人在某項任務上有 90% 的機率成功，而且各次試驗互相獨立，它的 pass^3 是多少？）

![代理人迴圈：由模型決定、工具執行動作，程式再把每個結果送回去。](../../resources/agent-loop.svg)

## 動手執行

你需要 Python 3.9 以上版本，不需要任何 Python 套件。

1. 安裝 [Ollama](https://ollama.com)，它可以在你自己的電腦上執行模型。
2. 下載模型，約 2 GB：

   ```sh
   ollama pull qwen2.5:3b
   ```

3. 在 repo 根目錄執行代理人：

   ```sh
   python3 examples/first-agent/agent.py
   python3 examples/first-agent/agent.py "What does ReAct stand for?"
   ```

沒有 Ollama？可以改為印出下方的執行紀錄：

```sh
python3 examples/first-agent/agent.py --replay
```

## 一次執行紀錄

<!-- recorded-run:start -->
```text
Question: Look up pass^k in the glossary. If an agent succeeds on a task 90% of the time and its trials are independent, what is its pass^3?
Model:    qwen2.5:3b (Ollama, temperature 0)

Turn 1  model proposes  lookup_term({"term": "pass^k"})
        program runs    lookup_term -> pass^k: A repeated-trial metric that asks whether all k trials of the same task succeeded, rewa…
Turn 1  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 2  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 3  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 4  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 5  model proposes  calculator({"expression": "0.9 ** 3"})
        program runs    calculator -> 0.729
Turn 6  model answers   The calculation of 0.9 raised to the power of 3, which is the value of pass^3, results in 0.729. This represents the probability of success in three out of three trials.
Stopped: the model answered instead of proposing another tool call.
```
<!-- recorded-run:end -->

逐回合說明發生了什麼：

- **第 1 回合。** 模型同時提出兩個呼叫：查詢詞彙表，以及一次計算。它在讀到定義之前就寫好了計算，所以是用猜的，認為 pass^3 就是 0.9 × 0.9 × 0.9。猜測是對的，但並不是根據查詢結果得出。
- **錯誤的算式沒有執行。** 模型把算式包在程式碼 `calculator.Evaluate('0.9 ** 3')` 裡。計算機只接受數字與運算子，所以呼叫失敗，錯誤回傳給模型。
- **第 2 到第 4 回合。** 模型又送出三次同樣的錯誤呼叫。錯誤訊息說明了允許什麼，但沒有指出哪裡錯了，模型也沒有改變做法。
- **第 5 回合。** 模型送出單純的算式 `0.9 ** 3`，得到 0.729。
- **第 6 回合。** 模型作答。這是上限允許的最後一個回合；如果再失敗一次，執行就會在沒有答案的情況下結束。

最終答案是正確的：各次試驗互相獨立時，pass^3 = 0.9³ = 0.729。過程則說明了，為什麼程式要檢查呼叫，而不是直接信任；也說明了回饋沒有幫助時，小模型可能如何重複犯錯。

這次執行在 M2 Pro Mac 上大約花了 15 秒。在同一台機器上執行三次，輸出都相同。

## 可以試試看

- **問一個不需要工具的問題**，例如 "What is 2 + 2?"（2 + 2 是多少？）或 "Say hello."（打個招呼。）模型還會呼叫工具嗎？
- **查詢詞彙表中沒有的詞。** 模型如何處理 `No glossary entry`？
- **降低回合上限**，使用 `--max-turns 5`。如果你的執行與上方紀錄相同，上限會讓它在得出答案的前一個回合結束。發生這種情況時，代理人應該回報什麼？
- **改進錯誤訊息。** 在 `calculator()` 中，讓錯誤訊息引用被拒絕的算式並給出範例，例如 `0.9 ** 3`。模型會更快恢復嗎？寫給模型看的回饋，也是工具設計的一部分。
- **試試更小的模型**，例如用 `--model` 指定 `qwen2.5:0.5b`。留意是否出現呼叫不存在的工具、缺少引數，或什麼都沒查就作答的情況。

## 程式碼如何對應到迴圈

全部都在 [`agent.py`](agent.py) 裡，大約 230 行。

| 迴圈步驟 | 程式碼 |
| --- | --- |
| 模型決定 | `run()` 把對話送給 `chat()`，後者以 `TOOLS` 中的工具定義呼叫 Ollama 的 `/api/chat`。 |
| 程式檢查呼叫 | `run_tool()` 在執行任何東西之前，拒絕未知的工具與不合格的引數。 |
| 工具執行動作 | `lookup_term()` 與 `calculator()`。 |
| 結果回傳 | 結果以 `tool` 訊息附加，讓模型在下一個回合看到。 |
| 迴圈停止 | 回覆中沒有工具呼叫，或達到 `MAX_TURNS` 之後。 |

`test_agent.py` 用替身模型檢查工具、各項檢查與迴圈，所以不需要 Ollama 就能執行：

```sh
python3 examples/first-agent/test_agent.py
```

## 限制

- 3B 模型很小。它可能呼叫錯誤的工具、傳入不合格的引數，或沒有查證就作答。程式會攔下不合格的呼叫，但無法判斷最終答案是否正確。
- 執行時使用溫度 0 與固定種子，但在不同機器與 Ollama 版本上，輸出仍可能不同。
- 執行紀錄只是在一台機器上的一次執行，不是在測量模型多常成功。
