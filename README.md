# 動画編集ブレイン（video-edit-brain）

伸びている動画の編集の型、離脱を防ぐ技術、AIっぽく見える禁止の編集をまとめた、Claude Code / Codex 用のスキルです。YouTubeの本編、Shorts、TikTok、Instagramリール、Xなどの動画を、編集する時、直す時、伸びない原因を見る時に使います。

## 入れ方

Claude Code:

```bash
git clone https://github.com/shinoharakazuki0928/video-edit-brain.git ~/.claude/skills/video-edit-brain
```

Codex:

```bash
git clone https://github.com/shinoharakazuki0928/video-edit-brain.git ~/.codex/skills/video-edit-brain
```

両方で使う時は、1つだけ入れて、もう片方からリンクを張ると、片方だけ古くなりません。

```bash
ln -s ~/.claude/skills/video-edit-brain ~/.codex/skills/video-edit-brain
```

新しくするには、入れたフォルダで `git pull` を実行します。

## 要る物

- `ffmpeg`
- Python 3 と、`numpy`、`Pillow`

動かして確かめたのは macOS だけです。

## 頼み方

- 「この動画を編集して」「ここからショートを作って」
- 「途中で離れられる原因を見て」
- 「冒頭の案を3つ出して」
- 「この動画の編集を覚えて」

動かない時は、「video-edit-brain を使って」と名前を書いてください。

## 中身

| 場所 | 内容 |
|---|---|
| `SKILL.md` | 考え方と、編集の手順 |
| `references/techniques.md` | 離脱を防ぐ技術 |
| `references/banned.md` | 禁止の編集と、代わりのやり方 |
| `references/platforms.md`、`genres.md` | 出す場所と、動画の種類ごとの違い |
| `references/diagnose.md` | 伸びない原因の探し方 |
| `references/observed.md`、`evidence.md` | 測った動画と、根拠の一覧 |
| `scripts/` | 動画を測る、画面の字幕を読む、字幕を作る道具 |

## 自分の帳面

`references/learned.md` は、自分の動画の数字や好みを書き足していく帳面です。このリポジトリには入りません。最初は `references/learned.template.md` を `learned.md` の名前で写して使います。

## 分かっていないこと

「この編集をすると維持率が必ず上がる」と言える資料は見つかっていません。実測した動画も22本だけです。どの技術も、試して、自分の動画の数字で比べてください。
