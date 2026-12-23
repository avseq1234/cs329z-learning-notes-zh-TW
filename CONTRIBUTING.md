# 貢獻指南

謝謝你幫助其他學習者。你不需要修過 CS 329Z，也不需要做出完整的系統才能貢獻。部分結果、失敗的做法或未解問題，都可能和成功案例一樣有用。

## 貢獻方式

- **修正內容。** 回報或修正事實錯誤、失效連結，或已與課程不符的段落。可以使用 [issue 表單](https://github.com/bohr109/cs329z-learning-notes/issues/new/choose)，或直接開 pull request。
- **分享經驗。** 寫一篇[實務筆記](field-notes/README.md)，談談你建構或研究過的系統中的一個決策、失敗、調查過程或未解問題。
- **把觀念解釋得更清楚。** 改進課堂導讀、補上更清楚的例子，或寫一篇[概念頁](concepts/README.md)，串起不同課堂的觀念。
- **改善閱讀路線。** 為[學習指南](STUDY_GUIDE.md#maintaining-this-guide)中的某條路徑建議更好的順序或更有用的案例。

如果不只是小修正，可以考慮先開 issue，一起確認內容該放在哪裡。

## 內容該放在哪裡

| 你有的內容 | 放在 | 指南 |
| --- | --- | --- |
| 某一講的摘要，或與某一講相關的深入解析 | `lectures/` | [課堂筆記](lectures/README.md) |
| 跨課堂、可重複使用的觀念解說 | `concepts/` | [概念](concepts/README.md) |
| 真實案例：個人經驗、實作研究或實驗 | `field-notes/` | [實務筆記](field-notes/README.md) |
| 圖表 | `resources/` | 見[圖片與圖表](#figures-and-diagrams) |

每個新頁面都要從 [INDEX.md](INDEX.md) 連結。如果索引缺少新筆記，pull request 的檢查就會失敗。

## 寫作規則

- **區分來源。** 把課程說的、論文或文章說的、你觀察到的，以及你提議的分開。在課堂導讀中，自己的例子與課外資料要標示為**實務延伸**。
- **精確引用課程。** 連結投影片時附上 PDF 頁碼，例如 `lecture07.pdf#page=16`；連結錄影時附上時間戳記。
- **限制條件緊跟著主張。** 說明你的證據能顯示什麼、不能顯示什麼。不要為了填滿段落而捏造測量數據。
- **移除敏感細節。** 不要放入私有程式碼、憑證、客戶資料，或任何雇主或客戶不希望公開的內容。必要時請匿名化，並標明虛構的例子。
- **不要提供作業解答。** 不要張貼 CS 329Z 作業或專題的解答或實作。課程的榮譽守則適用於修課學生，這份 wiki 不應協助任何人違反它。

<a id="figures-and-diagrams"></a>

## 圖片與圖表

- **自己繪製的圖表請存成 SVG 檔**，放在 `resources/` 中對應課堂或主題的資料夾。圖表在淺色與深色模式下都要能正常顯示，並包含 `<title>` 與 `<desc>` 供螢幕閱讀器使用。
- **不要複製課程投影片中的圖片。** 請改為連結到投影片，或用自己的圖重新繪製這個觀念，並說明是依據什麼重繪的。
- **來自論文或其他來源的圖片**，只有在授權允許時才能使用，例如 CC BY、CC BY-SA、CC0、MIT 或 Apache 2.0。請到來源本身確認授權，例如論文的 arXiv 頁面。圖說必須註明來源、作者、授權，以及裁切等任何修改。
- 每張圖片都要有替代文字，描述圖中呈現的內容。

## 開 pull request 之前

執行與 CI 相同的檢查：

```bash
node --test scripts/check-index.test.mjs
node scripts/check-index.mjs "$(git merge-base HEAD origin/main)"
node --test scripts/check-field-notes.test.mjs
node scripts/check-field-notes.mjs
python3 examples/react-trace/test_react_trace.py
python3 examples/first-agent/test_agent.py
```

然後填寫 pull request 範本。範本會詢問你改了什麼、內容與哪一講或哪個概念相關，以及有哪些證據和檢查支持這項修改。pull request 需要一位審查者核准才能合併。

[英文原版 repo](https://github.com/bohr109/cs329z-learning-notes) 另有一份 `README.zh-TW.md`。如果你在那裡修改 `README.md`，請同步更新中文版，或在 pull request 中說明翻譯需要更新。

## commit 中的姓名與電子郵件

Git 會在每個 commit 記錄作者姓名與電子郵件，而且會公開留在歷史紀錄中。如果不想公開電子郵件，請在 commit 之前，把 commit 用的電子郵件設為 GitHub 的 `noreply` 地址。請見 [GitHub 的說明](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address)。

## 授權

提交貢獻即表示你同意：文字與圖表採用 [CC BY 4.0](LICENSE) 授權，`scripts/` 與 `examples/` 中的程式碼採用 [MIT 授權](LICENSE-CODE)。來自其他地方的素材保留其原本的授權，以圖說或授權檔案的標示為準。

## 行為準則

參與這個專案的每個人都應遵守[行為準則](CODE_OF_CONDUCT.md)。
