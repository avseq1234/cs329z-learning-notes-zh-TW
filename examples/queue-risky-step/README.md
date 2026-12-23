# 讓有風險的步驟排隊：一條防護規則的小型模型

這是實務筆記[讓有風險的步驟排隊，而不是整次執行](../../field-notes/queue-the-risky-step-not-the-run.md)的可執行示範。它模擬貢獻者為程式開發代理人撰寫的某個外掛中的一條規則。這條規則決定哪個步驟直接執行、哪個步驟要問人、哪個步驟要在佇列中等待。這是為本 wiki 製作的簡化模型，不是該外掛的程式碼。

## 它做什麼

有兩項設定決定每個命令的處理方式。程式碼使用以程式碼字型標示的名稱：

- 由誰回答（`answer`）：`me`（由人回答代理人的問題）或 `llm`（人不在時，由代理人自行決定）。
- 遠端步驟（`remote_update`）：`allow`（可見步驟直接執行）或 `guarded`（扣住可見步驟）。在 `answer: llm` 下，扣住的步驟會在佇列中等待。在 `answer: me` 下，有兩種可見步驟會直接執行：對 `main` 以外的具名分支做單純的 push，以及 `gh pr` 或 `gh issue` 的 create、comment 或 edit（還有 `gh pr review`）。其他每個可見步驟都會先詢問，包括 push 到 `main`、強制 push、刪除分支、合併，以及任何刪除。

如果其他人看得到命令的結果，這個命令就是「可見的」：`git push`，或不在讀取清單中的 `gh` 命令；清單中的讀取例如 `gh pr view`。模型會讀取串接命令列中的每個命令，例如 `pytest -q && git push`。它也能找出前綴之後的 `git` 或 `gh`，例如前面有 `sudo` 或 `GIT_TRACE=1`。如果模型讀不懂某個命令，就把它算成可見的。例子包括 `bash -c '...'`、`$(...)`、`$G`，以及內含兩行的命令列。所以只要有疑慮，規則就會扣住該步驟。

這個模型會詢問的步驟，比實務筆記表格列出的更多，因為它只讓單純的形式執行。真正的防護還涵蓋工單寫入、映像檔推送與部署，這個模型則略去了那些部分。

`run_task` 以 `answer: llm` 與 `remote_update: guarded` 執行一項有七個步驟的任務，分成兩種方式：

- `wait`：第一個可見步驟會讓執行停下來，就像權限提示一樣。
- `queue`：可見步驟進入佇列，執行則繼續。如果某個步驟需要佇列中的另一個步驟，它也會一起在佇列中等待。在示範中，`gh pr checks` 需要 pull request，所以雖然是讀取，仍會等待。

## 動手執行

需要 Python 3.9 或更新版本，只使用標準函式庫。

```sh
python3 queue_rule.py demo      # 設定表與兩次執行
python3 queue_rule.py selftest  # 以 assert 進行的檢查
```

## 輸出

```text
Settings table for three commands:
  answer=me  remote_update=allow   'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> run
  answer=me  remote_update=guarded 'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> ask
  answer=llm remote_update=allow   'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> run
  answer=llm remote_update=guarded 'pytest -q' -> run, 'git push origin feat/retry' -> queue, 'git push origin main' -> queue

One task with answer=llm, remote_update=guarded:
  wait : 2 of 7 steps done, queued for the person: []
  queue: 4 of 7 steps done, queued for the person: ['git push origin feat/retry', 'gh pr create --fill', 'gh pr checks']

With 'queue', the person returns to one question: Ship the queued steps? (Ship or Wait)
```

## 限制

這七個步驟是為示範編造的。計數顯示的是規則對一個序列做了什麼，不是真實任務多常遇到可見步驟。這個模型不會把佇列存到磁碟、不會執行命令、不會記錄步驟或決策，也不會顯示人的回答。

模型的其他限制：

- 不在讀取清單中的 `gh` 命令會算成寫入，例如 `gh auth status`。這會扣住比必要更多的步驟，但不會放行新的寫入。
- 模型只讀命令列。如果由腳本或其他直譯器執行 `git push`，例如 `./deploy.sh` 或 `python3 -c '...'`，模型看不到。
- 字詞中只要有 `$`，整行就會變成無法讀取，例如 `echo $HOME`。這會扣住比必要更多的步驟。
- 不在本機清單中的 `git` 子命令會算成可見，例如 `git send-pack`。這同樣會扣住比必要更多的步驟。
- 不在清單中的前綴會遮住後面的命令，例如 `timeout 5 git push`。清單包含 `sudo`、`env`、`xargs`、`nice`、`time`、`command` 與 `nohup`。
- 只有步驟本身註明時，模型才知道它需要另一個步驟。真正的防護不追蹤這一點：在那裡，即使 pull request 仍在佇列中，`gh pr checks` 也會執行。
