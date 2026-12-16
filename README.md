# Femlife Instagram 自動投稿

```
月・水・金 9:23  Claudeが自社の記事・商品から原稿を最大9本作成 → 画像化 → GitHubに「確認依頼」が届く
     あなた    内容を見て「Merge」を押す（＝承認）
毎日 7:37 / 12:17 / 20:07  予定時刻が来た承認済み投稿を1件ずつ、Instagramに自動公開
```

承認していない原稿は投稿されません。投稿が止まったときは、GitHubから失敗メールが届きます。

## 初期設定

### 1. Instagram
1. アカウントをプロアカウント（ビジネス）にする
2. [Meta for Developers](https://developers.facebook.com/) でアプリを作り、ユースケース「Instagramでメッセージとコンテンツを管理」を選ぶ（自社のビジネスポートフォリオにつなぐ）
3. ユースケース → カスタマイズ → 「API setup with Unified login」を開き、`instagram_basic` と `instagram_content_publish` を許可してアカウントを接続する
4. **InstagramアカウントID**と**アクセストークン**を控える（有効期限を選べる場合は「無期限」）

自社アカウントだけに使う場合、Metaのアプリ審査は不要です。画面の名称は変わることがあります。

### 2. Claude API
[Claude Console](https://platform.claude.com/) でAPIキーを発行する。Claudeアプリの月額プランとは別の従量課金です。

写真風の表紙を使う場合は、[OpenAI](https://platform.openai.com/) のAPIキーも発行し、`OPENAI_API_KEY` として登録する（なければイラストの表紙になります）。

### 3. GitHub
1. **公開（Public）リポジトリ**を作り、このフォルダの中身をすべて入れる（`.github` フォルダも忘れずに）
   - Instagramが画像を取りに来るため、画像は外部から見える必要があります。公開リポジトリでは投稿前の原稿も見えます。
   - 非公開にしたい場合は、画像だけを自社サーバーなどに置き、Variables の `PUBLIC_IMAGE_BASE_URL` にその場所を入れます（画像を置く処理は別途必要）。
2. Settings → Secrets and variables → Actions → **Secrets** に登録する
   - `ANTHROPIC_API_KEY` / `IG_USER_ID` / `IG_ACCESS_TOKEN`
   - キーはここ以外（ファイル、チャット、メール）に書かないでください。
3. Settings → Actions → General で「Allow GitHub Actions to create and approve pull requests」をオンにする

### 4. 試してから本番へ
1. Actions → 「1. 原稿を作る」→ Run workflow。確認依頼が届けば成功
2. Actions → 「3. Instagramに投稿する」→ Run workflow。この時点では**確認だけで投稿しません**
3. 問題なければ、Settings → Secrets and variables → Actions → **Variables** に `AUTO_PUBLISH` = `true` を登録する。ここから自動投稿が始まります

**止めたいとき:** `AUTO_PUBLISH` を `false` にする。

## 日々の運用

| やりたいこと | 方法 |
|---|---|
| 優先したいテーマを足す | `topics.json` に `theme` と `source`（自社ページのURL）を追加 |
| 文章を直す | 確認依頼のブランチで `posts/番号.json` を編集 → 「2. 画像を作り直す」をそのブランチで実行 → Merge |
| 投稿日を変える | `posts/番号.json` の `publish_at` を変更 |
| 公開を保留する | `posts/番号.json` を `drafts` に移す（戻すと再開） |
| 取り下げる | `posts/番号.json` を削除 |
| 表紙の写真風画像を作り直す | 原稿の `photo_prompt` を編集 → 「2.」を `ids` に番号、`new_photos` にチェックを入れて実行 |
| デザインを変える | レイアウトは `render.py`、色とイラストは `art.py` |
| 投稿時刻を変える | `.github/workflows/publish.yml` の cron（UTC。日本時間−9時間）と `config.json` の `slots` |
| 今すぐ1本出す | Actions → 「3. Instagramに投稿する」→ Run workflow → `publish_now` にチェック |

## 知っておくこと
- **トークンの有効期限は発行時に確認してください。** 期限がある場合は、切れる前に新しいものを発行し、`IG_ACCESS_TOKEN` を差し替えてください。
- GitHubの定時実行は数分〜数十分遅れることがあります。公開リポジトリは60日間更新がないと定時実行が止まります。
- 表現チェックは代表的な語句だけを見ます。薬機法・景表法への適合を保証するものではありません。
- プロフィールのリンクは `https://www.fem-life.jp/?utm_source=instagram&utm_medium=social&utm_campaign=profile` にすると、流入数を計測できます。

## テスト
`python tests/test_system.py`（InstagramにもClaudeにも接続しません）
