---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250310105251.png
date: 2025-03-10
hatena_path: /entry/2025/03/10/105856
slug: 音声認識サービス比較分析-aws-transcribe-vs-gcp-speech-to-text
summary: 'AWS Transcribeは、音声を高精度でテキストに変換するフルマネージド音声認識（ASR: Automatic Speech Recognition）サービスです。リアルタイムとバッチ処理の両方に対応し、会話の文字起こしを効率的に行います。'
title: 'AWS Transcribe vs GCP Speech-to-Text: 音声認識サービス比較 | OKPy'
description: AWS TranscribeとGCP Speech-to-Textを徹底比較。精度、料金、対応言語の違いを解説。あなたに最適なASRサービスの選び方。
seo_title: 'AWS Transcribe vs GCP Speech-to-Text: 音声認識サービス比較'
seo_description: AWS TranscribeとGCP Speech-to-Textを徹底比較。精度、料金、対応言語の違いを解説。あなたに最適なASRサービスの選び方。
---

AWS Transcribe と Google Cloud の Speech-to-Text は、音声を文字にするサービスです。どちらも日本語、話者の区別、リアルタイムの変換に対応しています。認識の精度は録音の環境や話し方で大きく変わるので、**自分の音声で試して決める**のがいちばん確実です。この記事では、その前に知っておきたい料金、制限、機能の違いをまとめます。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どう選ぶか

- **録音が S3 にある、AWS で処理をつなげる**なら **Transcribe**。
- **録音が Cloud Storage にある、Google Cloud で分析する**なら **Speech-to-Text**。
- **急がない大量の録音を安く変換したい**なら、Speech-to-Text の**動的バッチ**が最も安くなります。
- **コールセンターの通話を分析したい**なら、専用の機能がある **Transcribe Call Analytics** が候補です。

## 基本の違い

| 項目 | AWS Transcribe | Google Speech-to-Text |
| :--- | :--- | :--- |
| 日本語 | バッチとリアルタイムに対応 | 対応（モデルとリージョンで異なる） |
| 主なモデル | 標準モデル | Chirp 3 など、用途に合わせて選ぶ |
| 1 ファイルの長さ | 最長 4 時間 | 最長 8 時間（Chirp 3 のバッチは 1 時間まで） |
| リアルタイム | HTTP/2、WebSocket | gRPC。1 回の接続は約 5 分まで |
| 話者の区別 | 最大 30 人 | 対応（モデルと言語で異なる） |
| 専門用語の登録 | カスタム語彙 | 音声適応（フレーズの登録） |
| 個人情報を隠す | 言語によって対応 | 別のサービスと組み合わせる |
| 音声ファイルの置き場所 | S3 | Cloud Storage など |

## 料金の比較

どちらも、処理した音声の長さで決まります。1 か月に 100 時間（6,000 分）を変換した場合の目安です。

| 方法 | 1 分の単価 | 100 時間の目安 |
| :--- | :--- | :--- |
| Transcribe バッチ | $0.006 | 約 36 ドル |
| Transcribe リアルタイム | $0.010 | 約 60 ドル |
| Speech-to-Text 標準（V2） | $0.016 | 約 96 ドル |
| Speech-to-Text 動的バッチ（V2） | $0.003 | 約 18 ドル |

Transcribe は US East の単価ですが、東京リージョンも同じです。無料枠は、Transcribe が最初の 12 か月間、毎月 60 分です。Speech-to-Text は量が増えると単価が下がり、最も安い段階では 1 分 0.004 ドルになります。

**動的バッチ**は、空いている時間に処理する代わりに安くなる方法です。結果が返るまで時間がかかることがあるので、会議のあとすぐに読みたい用途には向きません。

2 人の声を左右のチャンネルに分けた通話の録音は、数え方がサービスで違います。Speech-to-Text ではチャンネルごとに時間が数えられます。Transcribe は、2 チャンネルの通話でも録音の長さだけで数えます。大量に処理する前に、少ない量で請求を確かめてください。

## 日本語の精度を上げる方法

公式の資料には、日本語での精度を両社で直接比べた数字はありません。ネットで見かける「精度 95%」のような数字は、音声の条件が違うと当てはまりません。サービスを変えるより、次の工夫のほうが効くこともあります。

1. **話す人の近くで録る**：部屋の真ん中に 1 台置くより、話す人ごとにマイクを用意します。
2. **圧縮しすぎない**：FLAC や WAV などの劣化しない形式を使います。
3. **固有名詞を登録する**：製品名、人名、社内の略語を、カスタム語彙や音声適応に入れます。
4. **言語を指定する**：日本語と分かっているなら、自動判定に任せず `ja-JP` を指定します。

## 自分の音声で比べる手順

1. 実際の録音から、条件の違うものを 5〜10 本選ぶ（静かな会議、雑音のある場所、電話など）。
2. それぞれ 3 分ほどを、人が正しく書き起こす。
3. 両方のサービスで変換する。
4. 間違いを数え、特に**数字、人名、製品名**の間違いを分けて見る。
5. 直すのにかかった時間を比べる。

全体の正解率が高くても、金額や名前を間違えると直す手間が増えます。最後の「直す時間」がいちばん実務に近い数字です。

## 使い方別の選び方

### 会議の議事録

話者の区別が必要です。両方で試し、発言者が入れ替わる場面を確認してください。すでに Microsoft Teams や Zoom を使っているなら、付属の文字起こしで足りることもあります。

### 動画の字幕

単語ごとの時刻が必要です。Transcribe は字幕の形式（WebVTT、SRT）でも出力できます。Speech-to-Text で Chirp 3 を使う場合、単語の時刻を有効にすると、バッチで扱える長さが 20 分までになります。

### コールセンター

Transcribe Call Analytics は、通話の要約や話し方の分析まで行います。1 分 0.03 ドルからで、文字にするだけのときより高くなります。日本語で使える機能は、導入の前に対応言語の表で確認してください。

### リアルタイムの字幕

Speech-to-Text のリアルタイムは、1 回の接続が約 5 分までです。長い会議では、つなぎ直す処理を作る必要があります。

## 個人情報の扱い

音声には、名前や電話番号が入っていることが多くあります。導入の前に、次の 3 点を決めてください。

- **サービスの改善に使われるか**：Transcribe は、初期設定で音声をサービスの改善に使うことがあります。AWS Organizations の設定で断れます。Google 側も、データのログ記録の設定を確認してください。
- **どのリージョンで処理するか**：国内での処理が必要なら、使いたいモデルが国内のリージョンにあるかを確認します。
- **いつ消すか**：元の音声と文字にしたデータの両方に、消す日を決めます。

## Azure も候補に入るなら

**Azure Speech** も、リアルタイム、すぐに結果が返る高速変換、バッチの 3 つに対応しています。自社の音声や文章で学習させる **Custom Speech** があるので、専門用語が多い現場では比べる価値があります。

## よくある質問

### 無料で試せますか

Transcribe には 12 か月の無料枠があります。Speech-to-Text は、以前からの V1 の料金表に毎月 60 分の無料枠があります。始める前に、使う API の料金表を確認してください。

### 自分のサーバーで動かす方法はありますか

公開されている音声認識モデルの Whisper などがあります。音声を外に出せない場合の候補になりますが、GPU の用意と運用は自分で行います。

## まとめ

料金だけなら、急がない録音は Speech-to-Text の動的バッチ、それ以外は Transcribe が安くなります。ただし、直す手間のほうが料金より大きくなることが多いので、**自分の録音で 5 本試してから**決めてください。

## 参考にした公式資料

- [Amazon Transcribe の料金](https://aws.amazon.com/transcribe/pricing/)
- [Amazon Transcribe の対応言語](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html)
- [Amazon Transcribe のデータ利用を断る方法](https://docs.aws.amazon.com/transcribe/latest/dg/opt-out.html)
- [Speech-to-Text の料金](https://cloud.google.com/speech-to-text/pricing)
- [Speech-to-Text の割り当てと上限](https://docs.cloud.google.com/speech-to-text/docs/quotas)
- [Chirp 3 の機能](https://docs.cloud.google.com/speech-to-text/docs/models/chirp-3)
- [Azure の音声テキスト変換](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-to-text)
