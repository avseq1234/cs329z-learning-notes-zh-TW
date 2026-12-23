# Prefill、decode 與 KV cache

**課程來源：** [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | [PDF 第 120-135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=120)

## 核心問題

為什麼長提示詞會延後回應的開始，而長回答則在回應開始之後還要花時間？

<a id="two-phases-of-inference"></a>

## 推論的兩個階段

**prefill** 處理提示詞，並為其中的 token 準備注意力資訊。提示詞的許多位置可以一起處理。接著，**decode** 依序產生輸出 token：每個 token 都取決於已經產生的 token。[課堂的時間軸（PDF 第 123 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)把 prefill 放在反覆的 decode 步驟之前。

這個區分帶來兩項有用的測量（[PDF 第 135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)）：

- **首個 token 時間（time to first token）**：使用者要等多久才看到輸出。提示詞處理會影響它，排隊與第一個 decode 步驟也可能有影響。
- **每個輸出 token 的時間（time per output token）**：模型開始之後，繼續輸出的速度有多快。

對採用完整注意力的模型來說，**KV cache** 會儲存先前算好的 key 與 value，讓 decode 可以重複使用，不必每次重算整段歷史。這節省了運算，但使用的記憶體會隨上下文增長（[PDF 第 133 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)）。課堂也指出，更動已快取的前綴，可能會讓快取無法重複使用；把新資訊加在穩定的前綴之後，通常比插在那些 token 之前便宜（[PDF 第 168-169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。

**要分清楚的名稱：** *decoder-only Transformer*（僅解碼器的 Transformer）是一種架構；*解碼方法*從機率中選出 token；*decode 階段*則是推論中逐一產生 token 的部分。

<a id="why-it-matters-for-agents"></a>

## 為什麼對代理人重要

代理人可能反覆送出不斷增長的歷史，並收到許多簡短的回應。在這種模式下，即使每次回答都很短，prefill 的成本仍可能很重要。先測量兩個階段，再決定要縮短輸入、更換模型或服務配置，還是最佳化輸出生成。[推論期擴展](inference-time-scaling.md)談的是另一個問題：要不要花*更多*運算來改善答案。

## 與實務的連結

有兩篇實務筆記描述了每次呼叫都會送出的輸入：

- [CLI 設定的實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述一個網頁應用程式，它的 Claude Code CLI 呼叫除了應用程式的提示詞，還帶上了作者的個人設定。在開發機上為期一天、執行 10 次的 A/B 比較中，用 `--safe-mode` 略過那些設定，讓每次呼叫的輸入 token 減少約 74,000 個，依提示詞類型不同，降幅為 66% 到 84%；筆記說明這些數字來自一份未經獨立驗證的摘要。作者沒有測量延遲，並把這項減少解讀為「輸入端的節省；模型的生成沒有任何改變」。
- [兩階段路由的實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#1-prefill-latency-penalty-the-kv-cache-tax)描述的第一個版本，每則訊息都送出六個工具 schema，在簡短的行動裝置提示詞中占輸入上下文的 98% 以上。作者回報，在雲端 API 端點上，對這些 schema 做 prefill，使首個 token 時間的中位數從 340 ms 升到 2,180 ms；現在，路由器遇到閒聊類訊息就不送任何工具 schema。該筆記的證據依據說明，各組群與設定並不相同，而且「這些比較不是配對的 A/B 試驗」。

這些是貢獻者的系統，不是課程範例。

## 檢查你的理解

某個代理人等了很久才印出第一個字，之後很快就完成。你會先調查哪個階段？如果它立刻開始，但每個字都印得很慢，又有什麼不同？
