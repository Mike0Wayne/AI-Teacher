# AI-Teacher

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語**

AI コーディングエージェントを毎日の先生に変えるハーネスです。[Claude Code](https://claude.com/claude-code) のスキルとして動きます。学習の進み具合はプレーンな Markdown ノートに残るので、先生は翌日もどこまで進んだかを覚えています。

## できること

```
テーマを調査 → 5 段階の成長マップ → 1 日に 1 セクションをまるごと
   → 図解 HTML ページ → 自分の言葉で説明し直す（ファインマン・ループ）
   → 1 ページのチートシート → レベルごとの試験（1 問ずつ）
   → できなかった部分だけ教え直す → 翌日の計画は得点に合わせて調整
   → 各セクションは 1, 2, 4, 7, 15, 30, 90, 180 日後に復習
```

- **成長マップ**：新しいテーマではまず調査し、学習時間を（出典付きで）見積もり、5 段階を作ります：完全な初心者 → 初級 → 一人で一般的な作業ができる → 上級 → 一人でプロジェクトを進められる。各レベルによくある間違い、演習、合格基準を書きます。
- **前提関係のマップ（DAG）**：セクションは本当の「A を学んでから B」という前提でつながり、無理に一列には並べません。前提が済んだセクションならどれでも選べます。各セクションには、どこまで深く学ぶか（Recognize → Understand → Use → Transfer → DeepMastery）、学んだ後に何ができるか（"Can …" で始まる目標）、それをどう確かめるか（観察できる証拠）を書きます。
- **セクション単位の授業**：1 回の授業で 1 セクションをまるごと扱います：解決する問題、仕組み、例題、限界とよくある間違い。数行教えてすぐ質問、ということはしません。
- **図解ページ**：各セクションに独立した HTML の図解ページを作ります。文字だけでは味気ないからです。
- **範囲外の質問をしない**：すべての質問を、実際に教えた内容と照らし合わせます。教えていない内容を使う質問は取り消し：採点も弱点登録もしません。
- **ファインマン・ループ**：自分の言葉で説明し直します。専門用語を使っても構いません。評価は内容だけです（✅ 正しい / ⚠️ 抜けている要点 / ❌ 間違い）。「5 歳児にもわかるように」は先生の説明に対するルールで、あなたの答え方に対するものではありません。
- **試験官**：各レベルの最後に 6〜10 問、易しい順に 1 問ずつ、10 点満点で採点。できなかった部分だけ教え直します。不合格なら補習を計画し、間違えた問題だけ再試験します。
- **忘却曲線にもとづく復習**：学んだセクションは、最初に学んでから 1, 2, 4, 7, 15, 30, 90, 180 日後に復習します（エビングハウスの忘却曲線）。間隔、回数、オン/オフは設定できます。
- **進捗ダッシュボード**：各テーマの `Progress.md` に進捗バー（全体とレベル別）と週ごとの学習ヒートマップを表示します。
- **適応する毎日の計画**：毎日 = 今日が期限の復習 + 新しい内容。弱点、未完了のステップ、前回の進み具合に合わせて調整します。
- **会話ログではなくノート**：構造化した記録（目標、教えた内容、各質問、回答の要約、得点）だけを保存し、生の会話は保存しません。

## 推奨環境

どんな Markdown ノートのフォルダでも動きますが、次の環境を想定しています。

| | 用途 | 必須？ |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | スキルと毎日の定時セッションを実行します。 | 必須 |
| Python 3.8+ | 復習スケジューラとダッシュボードのスクリプトを実行します（標準ライブラリのみ）。 | 必須 |
| [ELI5+ スキル](https://github.com/qqyumidi/eli5-plus)（`eli5-plus`、MIT） | より良い図解ページを作ります：図、限界を明記した例え、意味のあるアニメーション。ない場合はハーネスが簡単なページを自分で作ります。 | 推奨 |
| [Obsidian](https://obsidian.md) | ノートのフォルダを vault として開くと、リンク、callout、ダッシュボード、図解ページがきれいに表示されます。 | 推奨 |

便利な Obsidian コミュニティプラグイン（どれも必須ではありません）：

- **Obsidian Git**：ノートを git リポジトリに自動でバックアップします。
- **Dataview**：テーマをまたいだ検索。たとえば全弱点、全試験の一覧。
- **Calendar**：カレンダーからその日のセッションノートを開きます。
- **Heatmap Calendar**：`Progress.md` の静的なヒートマップに加えて、操作できるヒートマップが欲しい場合に。
- **Templater**：テンプレートから手でノートを作りたい場合に。

## インストール

1. リポジトリを取得します：

   ```bash
   git clone https://github.com/Mike0Wayne/AI-Teacher.git
   ```

2. スキルを（`scripts/` と `templates/` フォルダごと）Claude Code のスキルフォルダにコピーします：

   ```bash
   cp -r AI-Teacher/skills/learning-harness ~/.claude/skills/
   ```

   1 つのプロジェクトだけで使う場合は `<project>/.claude/skills/` にコピーします。

3. 推奨：[ELI5+](https://github.com/qqyumidi/eli5-plus) スキルも同じ方法で入れ、ノートのフォルダを Obsidian で開きます（上記参照）：

   ```bash
   git clone https://github.com/qqyumidi/eli5-plus.git
   ```

   ```bash
   cp -r eli5-plus/skills/eli5-plus ~/.claude/skills/
   ```

## 使い方

Claude Code で、ノートを置きたいフォルダ（Obsidian の vault が最適）から：

- `/learning-harness`、または「今日の学習」：今日のセッションを始める・続ける。
- 「<テーマ> を学びたい」：新しいテーマを登録します。経歴、1 日の学習時間、目標、締め切りを聞かれます。
- 「<テーマ> を一時停止」：テーマを `paused` にします。

ノートはデフォルトで現在のフォルダの `Learning/` に保存されます。別の場所にするには、エージェントに伝えるか、`SKILL.md` の「Learning root」の部分を編集してください。

先生はあなたが書く言語で教え、ノートを書きます。テンプレートは英語です。見出しは翻訳して構いませんが、すべてのノートで同じ名前にしてください。

## 成長マップと前提関係

`Growth Map.md` の各セクションは次のようなブロックです：

```markdown
### L2-S1 Merge conflicts
- Depth: Use — conflicts happen in every team and must be resolved without help
- Needs: L1-S2, L1-S3
- Minutes: 50
- Key concepts: conflict markers, merge base, resolution
- Objectives:
  - Can resolve a two-way conflict and finish the merge
  - Can explain where each side of the conflict markers comes from
- Evidence:
  - Resolves a prepared conflict; `git log --graph` shows the merge commit
  - Explains the three parts of a conflict block on a real example
```

- **Needs（前提）**は有向非巡回グラフになります。前提にできるのは同じか前のレベルのセクションだけなので、各レベルは引き続き試験で終わります。
- **Objectives（目標）**が授業の内容を、**Evidence（証拠）**が演習・ファインマン評価・試験を決めます。あなた自身の解答が証拠を満たしたときだけ、そのセクションは完了です。AI が作った説明は証明になりません。
- よいマップの書き方：[`references/map-quality.md`](skills/learning-harness/references/map-quality.md)。テーマの調べ方：[`references/research.md`](skills/learning-harness/references/research.md)。
- `- S1 タイトル` の行だけの古いマップもそのまま動きます。セクションは一列として扱われます。

[`scripts/growth_map.py`](skills/learning-harness/scripts/growth_map.py) がマップを検査・利用します：

```bash
python growth_map.py check    <root> <Topic>          # validate: fields, vague verbs, needs, cycles
python growth_map.py ready    <root> <Topic>          # sections whose prerequisites are done
python growth_map.py complete <root> <Topic> L1-S2    # mark done after the evidence is met
python growth_map.py show     <root> <Topic> L1-S2    # one section's fields
python growth_map.py mermaid  <root> <Topic>          # the map as a Mermaid diagram
```

深さの段階、"Can …" の目標の書き方、証拠のルールは [MapFlow](https://github.com/rongyan-123/MapFlow) のスキルツリー生成器（MIT）をもとにしています。

## 進捗ダッシュボード

各セッションの最後に、先生が [`scripts/progress_report.py`](skills/learning-harness/scripts/progress_report.py) を実行し、テーマの `Progress.md` の `<!-- progress:start -->` と `<!-- progress:end -->` の間にブロックを書き込みます。ブロックの外は変更しません。

```
python progress_report.py <root> <Topic>            # Progress.md を更新
python progress_report.py <root> <Topic> --print    # プレビューのみ
```

例：

> **Overall** `████████░░░░░░░░░░░░` **40%** (6/15 sections) · now: L3 S1 · phase `learn`
>
> | Level | Sections | | Status |
> |---|---|---|---|
> | L1 | `██████████` | 3/3 | ✅ passed (exam avg 7.17) |
> | L2 | `██████████` | 3/3 | ✅ passed (exam avg 8.67) |
> | L3 | `░░░░░░░░░░` | 0/3 | 📖 learning |
>
> | | 11/2 | 11/9 | 11/16 |
> |---|:-:|:-:|:-:|
> | Mon | ⬜ | 🟧 | 🟥 |
> | Tue | ⬜ | 🟧 |   |
> | Wed | ⬜ | 🟨 |   |
>
> ⬜ none · 🟨 light · 🟧 medium · 🟥 heavy

- 進捗は完了したセクション（`completed` リスト）から計算し、全セクションに `Minutes:` があれば計画に対する学習時間も表示します。ダッシュボードには今学べるセクションの一覧と、マップ全体の Mermaid 図（完了 / 現在 / 学習可能 / 未解放）も入り、Obsidian と GitHub で表示されます。
- ヒートマップは 1 列が 1 週間（月曜始まり）。各日の値はセッションノートの frontmatter の `minutes:` です。どのノートにも分数がない場合は、その日の記録件数（復習 1 回ごとに +1）を使います。
- プレーンな Markdown（Unicode のバー、絵文字の四角）なので、プラグイン不要で GitHub でも表示されます。

## 復習スケジュール

復習はデフォルトでオンです。設定はノートフォルダの `Learning Config.md` の frontmatter にあります（初回に [`templates/Learning Config.md`](skills/learning-harness/templates/Learning%20Config.md) から作られます）：

```yaml
review_enabled: true                                     # false = 定期復習なし
review_intervals: [1d, 2d, 4d, 7d, 15d, 30d, 90d, 180d]  # 「最初に学んだ時点」からの経過時間
review_max: all                                          # all | 数値 | forever
review_then_every: 180d                                  # リストの最後以降の間隔
```

- **間隔**の単位は `w d h m s` で、自由に組み合わせられます：`30s`、`20m`、`10h`、`1d 10h 20m 30s`。どれも、そのセクションを最初に学んだ時点から数えます（前回の復習からではありません）。
- 日数だけの間隔はその日に期限になります。時間・分・秒を含む間隔はその正確な時刻に期限になります。
- **復習回数**：`all` = 間隔ごとに 1 回。リストより少ない数なら最初の N 個だけ。多い数（または `forever`）なら `review_then_every` ごとに追加し続けます。
- 復習を逃した場合は 1 回だけ復習し、古いものは skipped になります。復習の点が低いと弱点として記録しますが、計画そのものはずらしません。

日付の計算はすべて [`scripts/review_schedule.py`](skills/learning-harness/scripts/review_schedule.py) が行い、計画は `Review Schedule.md` に保存されます：

```bash
python review_schedule.py add  <root> "Topic L1-S2" Topic --learned "2026-01-05 10:00"
python review_schedule.py due  <root>                 # 終了コード 0 = 期限あり、2 = なし
python review_schedule.py done <root> "Topic L1-S2" --score 8
python review_schedule.py next <root>                 # 次の期限
python review_schedule.py list <root>
```

### 自動スケジュール

- [`examples/daily-learning-task.md`](examples/daily-learning-task.md)：1 日 1 回、期限の来た復習を先に、そのあと新しい内容。Claude Code デスクトップの定期タスクとして、または cron や Windows タスク スケジューラから `claude -p` で使います。間隔が日単位だけなら、これで十分です。
- [`examples/review-check-task.md`](examples/review-check-task.md)：1 日より短い間隔がある場合だけ必要です。最短の間隔に合わせて、たとえば 1 時間ごとに実行します。期限がなければ何も言わずに終わります。それより短い間隔（`30s` など）はセッション中に処理します。

## ノートの構成

```
Learning/
  Learning Index.md          全テーマ、現在のテーマ、次のステップ
  Learner Profile.md         長期的な傾向：経歴、効く方法、繰り返す間違い、好み
  Learning Config.md         復習スケジュールの設定
  Review Schedule.md         計画したすべての復習（スクリプトが書き込む）
  Topics/<Topic>/
    Progress.md              frontmatter の状態マシン + 進捗ダッシュボード
    Growth Map.md
    Sessions/YYYY-MM-DD.md
    Explainers/Lx-Sy <Name>.html
    Cheat Sheets/Lx-Sy <Section>.md
    Exams/Lx Exam.md
```

ノートは YAML frontmatter、`[[wikilinks]]`、Obsidian の callout を使います。ほかの Markdown ビューアでも読めます。

## リポジトリ構成

```
skills/learning-harness/
  SKILL.md        ルール全体
  references/     map-quality.md, research.md
  scripts/        growth_map.py, review_schedule.py, progress_report.py
  templates/      スキルがコピーするノートのテンプレート（Learning Config.md を含む）
examples/
  daily-learning-task.md
  review-check-task.md
```

`SKILL.md` は英語ですが、AI はあなたの言語で教えます。この文書と英語の README が食い違う場合は、英語版が正です。

ミラー：[gitcode.com/l1nx/AI_Teacher](https://gitcode.com/l1nx/AI_Teacher)

## ライセンス

[MIT](LICENSE)
