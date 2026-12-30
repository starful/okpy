---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250309104126.png
date: 2025-03-09
hatena_path: /entry/2025/03/09/104150
slug: aws-polly-vs-gcp-text-to-speech-類似点と相違点
summary: AWS Pollyは、テキストを自然な音声に変換するフルマネージドの音声合成（TTS）サービスです。ニューラルTTS（NTTS）技術を活用し、より自然で表現力豊かな音声を提供します。
title: 'AWS Polly vs GCP Text-to-Speech: 類似点と相違点'
---

Amazon Polly と Google Cloud の Text-to-Speech は、文章を音声に変えるサービスです。料金の段階はよく似ていますが、**日本語で選べる声の数と新しさ**に差があります。日本語の音声を作るなら、料金表より先に、使いたい声が日本語に対応しているかを確認してください。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どちらを選ぶか

- **日本語で、自然な声を多くの中から選びたい**なら **Google Cloud Text-to-Speech**。
- **AWS のシステムに、短い案内や読み上げを入れたい**なら **Amazon Polly**。
- **とにかく安く、大量に読み上げたい**なら、どちらも 100 万文字 4 ドルの声があります。Google の WaveNet はこの値段で使えます。
- **自社だけの声を作りたい**なら、Google の Instant custom voice や **Azure Speech** も比べてください。

## 基本の違い

| 項目 | Amazon Polly | Google Cloud Text-to-Speech |
| :--- | :--- | :--- |
| 日本語の声 | 4 人（Mizuki、Takumi、Kazuha、Tomoko） | Chirp 3 HD の 30 種類など |
| 日本語の新しい生成音声 | 一覧に日本語なし | Chirp 3 HD が対応 |
| 1 回に送れる量 | 課金対象 3,000 文字（SSML を除く） | 5,000 バイト |
| 長い文章 | 非同期で 10 万文字まで | 分割して送る、または長い音声用の機能 |
| 読み方の指定 | SSML、発音辞書 | SSML など（声の種類で異なる） |
| 口の動きに合わせる情報 | スピーチマーク | SSML の mark を使う |

Google の上限は**文字ではなくバイト**です。日本語は 1 文字がおよそ 3 バイトなので、1 回に送れるのは 1,600 文字ほどになります。

## 日本語で使える声

**Amazon Polly** の日本語は、Mizuki が標準音声、Takumi が標準とニューラル、Kazuha と Tomoko がニューラルです。より新しい生成音声（Generative）と長文向け（Long-Form）の公式一覧に、日本語の声はありません。

**Google Cloud** の日本語には、次の種類があります。

- **Standard**、**WaveNet**：安い声。短い案内に向いています。
- **Neural2**：中間の声。
- **Chirp 3 HD**：人の話し方に近い声。30 種類から選べます。

声の好みは人によって違います。使いたい文章を 3 つほど用意し、両方で作って、実際に聞く人に選んでもらうのが確実です。

## 料金の比較

どちらも、読み上げた文字の数で決まります。100 万文字は、文庫本にすると 8〜10 冊ほどの量です。

| 声の段階 | Amazon Polly | Google Cloud |
| :--- | :--- | :--- |
| 安い声 | 標準 $4 | Standard、WaveNet $4 |
| 自然な声 | ニューラル $16 | Neural2 $16 |
| 新しい生成音声 | Generative $30 | Chirp 3 HD $30 |
| 特別な声 | Long-Form $100 | Studio $160 |

100 万文字あたりの料金です。Polly の標準とニューラルは、東京リージョンも同じ単価です。Google では、日本語の 1 文字は、バイト数に関係なく 1 文字として数えられます。

### 無料で使える量

- **Google Cloud**：毎月、Standard と WaveNet は 400 万文字、Neural2 と Chirp 3 HD は 100 万文字まで無料です。
- **Amazon Polly**：最初の 12 か月間、ニューラルは毎月 100 万文字、標準は毎月 500 万文字の枠があります。2025 年 7 月 15 日以降に作った AWS アカウントは、無料枠のしくみがクレジットに変わったので、請求の画面で確認してください。

### Google の Gemini TTS は数え方が違う

Google には、文章で話し方を指示できる **Gemini TTS** もあります。料金は文字数ではなく、入力した文章と作った音声のトークン数で決まります。プレビューの種類もあるので、仕事で使う前に、提供の段階と料金を確認してください。

## 費用を抑える方法

**同じ文章を何度も作らない**のがいちばん効きます。「お電話ありがとうございます」のような決まった案内は、一度作って S3 や Cloud Storage に保存し、それを再生します。Polly は、作った音声を保存して繰り返し再生しても、追加の料金はかからないと公式に説明しています。

毎回変わるのが名前や金額だけなら、変わる部分だけを作る方法もあります。ただし、つなぎ目が不自然になることがあるので、聞いて確かめてください。

## 日本語の読み間違いを直す

日本語の読み上げで最も多い問題は、漢字の読み方です。「今日（きょう／こんにち）」、人名、地名、商品名は、特に間違えやすいところです。

1. 本番で使う文章を実際に読ませ、間違いを書き出す。
2. SSML で、その言葉だけ読み方を指定する。
3. 何度も出る言葉は、Polly なら発音辞書（レキシコン）に登録する。
4. 声を変えたら、もう一度全部聞く。指定できる内容は、声の種類によって違います。

数字も確認が必要です。電話番号、日付、金額は、読ませたい形のひらがなで書いてしまうのが早いこともあります。

## 使い方別の選び方

| 使い方 | おすすめ |
| :--- | :--- |
| 電話の自動案内（AWS） | Polly のニューラル。Amazon Connect とつなげやすい |
| 記事の読み上げ | Chirp 3 HD。長いので分割して作る |
| 社内研修の動画 | Neural2 か Chirp 3 HD。声を 1 つに決める |
| 駅や店の短いお知らせ | 標準音声か WaveNet |
| 会話する AI の返事 | 文章の途中から再生できる方法を試す |

会話で使う場合は、音のよさより**話し始めるまでの速さ**が大切です。Google はストリーミングの合成に対応しています。使う地域から実際に測って比べてください。

## 公開する前の注意

- 作った音声を商用で使えるか、各社の利用規約で確認します。
- 実在する人の声をまねる場合は、本人の同意が必要です。
- 聞く人が誤解しそうな場面では、合成した音声だと伝えます。

## Azure も候補に入るなら

**Azure Speech** は、100 以上の言語と地域の声をそろえています。自社の声を作る**カスタム音声**が用意されているので、ブランドの声を決めて長く使いたい場合は、比べる価値があります。

## よくある質問

### どちらのほうが自然ですか

公式に比べた数字はありません。日本語に限ると、Google の Chirp 3 HD のような新しい生成音声が Polly にはまだないので、自然さを優先するなら Google から試すのが近道です。

### 作った音声はどんな形式で受け取れますか

どちらも、MP3 と Ogg の形式に対応しています。Web で再生するだけなら、MP3 で十分です。

## まとめ

料金はほとんど同じなので、**日本語の声で選ぶ**のが正解です。自然さなら Google Cloud、AWS のシステムに短い案内を入れるなら Polly から試してください。

## 参考にした公式資料

- [Amazon Polly の料金](https://aws.amazon.com/polly/pricing/)
- [Amazon Polly の声の一覧](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html)
- [Amazon Polly の上限](https://docs.aws.amazon.com/polly/latest/dg/limits.html)
- [Text-to-Speech の料金](https://cloud.google.com/text-to-speech/pricing)
- [Text-to-Speech の声の一覧](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types)
- [Text-to-Speech の上限](https://docs.cloud.google.com/text-to-speech/quotas)
- [Azure の音声合成](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/text-to-speech)
