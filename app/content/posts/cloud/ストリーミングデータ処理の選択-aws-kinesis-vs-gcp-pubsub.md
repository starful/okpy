---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320144454.png
date: 2025-03-27
hatena_path: /entry/2025/03/27/092516
slug: ストリーミングデータ処理の選択-aws-kinesis-vs-gcp-pubsub
summary: AWS Kinesisは、リアルタイムデータストリーミングを管理するためのフルマネージドサービスです。
title: 'ストリーミングデータ処理の選択: AWS Kinesis vs GCP Pub/Sub'
---

Amazon Kinesis Data Streams と Google Cloud の Pub/Sub は、アプリの記録やセンサーの値など、次々に届くデータを受け取り、後ろの処理へ渡すサービスです。似ていますが、考え方が違います。**Kinesis は順番に並んだ記録を何度でも読み返すしくみ**、**Pub/Sub はメッセージを相手に届けるしくみ**です。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どちらを選ぶか

- **AWS の Lambda、Firehose、S3 とつなげる**なら **Kinesis Data Streams**。
- **BigQuery や Dataflow へ流す、アプリどうしをつなぐ**なら **Pub/Sub**。
- **データの量が読めない**なら、容量を決めなくてよい Pub/Sub か、Kinesis のオンデマンドモード。
- **AWS で、順番も読み返しも必要ない**なら、Kinesis より SQS や SNS のほうが簡単です。

## 基本の違い

| 項目 | Kinesis Data Streams | Pub/Sub |
| :--- | :--- | :--- |
| 考え方 | 記録を並べて、読み手が順に読む | 購読している相手に届ける |
| 容量の決め方 | オンデマンド、またはシャード数を指定 | 決めなくてよい |
| 順番 | シャードの中で守られる | 順序指定キーを使うと守られる |
| データの保存 | 24 時間〜365 日 | 未処理は初期設定で 7 日、トピックは最長 31 日 |
| 1 件の大きさ | 最大 10 MiB | 最大 10 MB |
| 場所 | リージョンごと | どのリージョンからも送受信できる |
| 重複を防ぐ | 読み手の側で対策する | プル型で「1 回だけ配信」を選べる |
| そのまま保存できる先 | S3、S3 Tables（オンデマンド） | BigQuery、Cloud Storage |

## 料金の比較

1 か月に 1 TB を書き込み、1 つの処理で読む場合の目安です。

| 方法 | 1 か月の目安 |
| :--- | :--- |
| Kinesis オンデマンド（US East） | 約 152 ドル |
| Kinesis プロビジョンド、シャード 1 本（US East） | 約 11 ドル＋書き込み回数の料金 |
| Pub/Sub | 約 80 ドル |

- **Kinesis オンデマンド**は、書き込み 1 GB あたり 0.08 ドル、読み取り 0.04 ドルに、ストリーム 1 本につき 1 時間 0.04 ドルが加わります。東京は 0.104 ドル、0.052 ドル、0.052 ドルです。
- **Kinesis プロビジョンド**は、シャード 1 本が 1 時間 0.015 ドル（東京は 0.0195 ドル）です。1 本で書き込めるのは毎秒 1 MB、1,000 件までなので、量が時間によって大きく変わると足りなくなります。
- **Pub/Sub** は、書き込みと読み取りの合計で 1 TiB あたり 40 ドルです。毎月 10 GiB まで無料です。

量が安定しているなら、Kinesis のプロビジョンドが最も安くなります。ただし、シャードの数を見張って増減させる手間がかかります。

### 小さなデータは、まとめて送る

どちらも、とても小さいデータは 1 KB として数えます。100 バイトの記録を 1 件ずつ送ると、実際の 10 倍ほどの料金になります。

Pub/Sub は 1 回の送信ごとに数えるので、複数の記録を**まとめて送る**だけで安くなります。Kinesis のオンデマンドは記録ごとに切り上げるので、複数の値を 1 件の記録に入れる工夫が必要です。

### 読み手が増えると料金も増える

同じデータを 3 つの処理で使うと、Pub/Sub と Kinesis オンデマンドでは、読み取りの料金が 3 倍になります。Pub/Sub で不要なメッセージが多いなら、条件で絞り込むフィルタが使えますが、絞り込んだ分にも料金はかかります。

## 順番の考え方

「順番が大事」と言うとき、全体の順番が必要なことはあまりありません。たいていは、**同じ注文や同じ機器の中での順番**です。

- **Kinesis**：注文番号などをパーティションキーにすると、同じキーの記録は同じシャードに入ります。
- **Pub/Sub**：順序指定キーをつけ、購読の側でも順序の設定を有効にします。1 つのキーで送れる量は毎秒 1 MB までです。

どちらも、1 つのキーにデータが集まりすぎると詰まります。全部を同じキーにするのは避けてください。

## 読み返せる期間の違い

集計のプログラムに間違いが見つかったとき、昨日のデータからやり直したいことがあります。

- **Kinesis**：最長 365 日まで残せます。24 時間を超えた分は追加の料金です。
- **Pub/Sub**：トピックの保存を有効にすると、最長 31 日分をさかのぼって届け直せます。

それより長く残すなら、どちらの場合も、S3 や Cloud Storage に写しておくほうが安くて確実です。

## 重複に備える

通信の失敗があると、同じデータが 2 回届くことがあります。Pub/Sub には「1 回だけ配信」の設定がありますが、プル型の購読で、同じリージョンの中という条件があります。

どちらを使っても、**同じデータが 2 回届いても結果が変わらない作り**にしておくのが基本です。たとえば、注文番号ごとに 1 回だけ登録する、という形にします。

## 使い方別の選び方

| やりたいこと | おすすめ |
| :--- | :--- |
| 画面の操作の記録を S3 にためる | Kinesis、または Data Firehose だけ |
| 注文が入ったら複数のシステムに知らせる | Pub/Sub、AWS なら SNS や EventBridge |
| 記録をすぐに BigQuery で見る | Pub/Sub の BigQuery サブスクリプション |
| 機器の値を順番どおりに処理する | どちらも可（機器の番号をキーにする） |
| すでに Kafka のプログラムがある | Amazon MSK、Google の Managed Service for Apache Kafka |

ためるだけなら、間に処理を作らずに済む方法が増えています。先に「直接保存」で足りるかを確認してください。

## Azure も候補に入るなら

**Azure Event Hubs** は、Kinesis に近い考え方のサービスです。Kafka のプログラムからそのままつなげるのが特徴なので、Kafka を使っていて Azure に移りたい場合に向いています。アプリどうしの確実な受け渡しには、Service Bus という別のサービスがあります。

## よくある質問

### Kinesis と SQS は何が違いますか

SQS は、1 件ずつ処理したら消える「待ち行列」です。Kinesis は、読んでも消えない「記録」です。複数の処理で同じデータを使う、あとから読み返す、という場合に Kinesis を選びます。なお、Kinesis にも、1 件ずつ処理の状態を管理するキューの機能が加わっています。

### どれくらい速く届きますか

Pub/Sub の公式資料では、届くまでの時間は 100 ミリ秒ほどが目安とされています。Kinesis も、読み手の作り方によりますが、1 秒以内の処理に使えます。どちらも、画面の操作にすぐ返事をするような用途ではなく、後ろの処理に渡すためのものです。

## まとめ

**記録を並べて読み返したいなら Kinesis、相手に届けたいなら Pub/Sub** と考えると分かりやすくなります。費用は、データの量だけでなく、読み手の数と 1 件の大きさで変わります。

## 参考にした公式資料

- [Kinesis Data Streams の料金](https://aws.amazon.com/kinesis/data-streams/pricing/)
- [Kinesis Data Streams の上限](https://docs.aws.amazon.com/streams/latest/dev/service-sizes-and-limits.html)
- [Kinesis Data Streams の容量モード](https://docs.aws.amazon.com/streams/latest/dev/how-do-i-size-a-stream.html)
- [Pub/Sub の概要](https://docs.cloud.google.com/pubsub/docs/overview)
- [Pub/Sub の料金](https://cloud.google.com/pubsub/pricing)
- [Pub/Sub の順序指定](https://docs.cloud.google.com/pubsub/docs/ordering)
- [Pub/Sub の 1 回だけの配信](https://docs.cloud.google.com/pubsub/docs/exactly-once-delivery)
- [Azure Event Hubs の概要](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-about)
