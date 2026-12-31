---
category: cloud
cover: /static/images/covers/serverless-analytics.png
date: 2026-01-27
hatena_path: /entry/2026/01/27/090000_1
slug: aws-redshift-serverless-vs-bigquery-on-demand-vs-azure
summary: 現代のビジネスにおいて、データは単なる資産ではなく、市場を勝ち抜くための「羅針盤」そのものです。そして、この羅針盤を迅速かつ効率的に読み解くための戦場が、クラウド上のデータウェアハウス（DWH）領域です。
title: 'AWS Redshift Serverless vs BigQuery On-Demand vs Azure Synapse Serverless
  SQL Pools: 次世代データ分析基盤の最適解を見極める'
---

この3つは、サーバーを用意しなくても、SQLで大きなデータを調べられるサービスです。

一番大切な違いは、**料金の数え方**です。

- **Redshift Serverless**：動いた時間
- **BigQuery オンデマンド**：読んだデータの量
- **Synapse サーバーレスSQL**：読んだデータの量

## どれを選ぶ？

| 場合 | 合うもの |
| :--- | :--- |
| データがAWSにあり、同じ時間に多くのSQLを動かす | Redshift Serverless |
| たまに調べる。準備を少なくしたい | BigQuery |
| Azureに置いたファイルを、すぐ調べたい | Synapse サーバーレスSQL |
| Azureで、これから大きな分析の場所を作る | Microsoft Fabricも比べる |

まずは、**データが今ある場所**で選びましょう。別のクラウドに運ぶと、時間と通信の料金がかかります。

Microsoftは、データウェアハウスを新しく始める人に、Fabric Data Warehouseから始めるように案内しています。今のSynapseをすぐに止める必要はありませんが、新しい計画では両方を見てください。

## 料金の違い

アメリカのリージョンの料金です。

| サービス | 計算の料金 | 1回の最低 |
| :--- | :--- | :--- |
| Redshift Serverless | 1RPUを1時間で0.375ドル | 60秒 |
| BigQuery | 1TiBで6.25ドル。毎月1TiB無料 | 10MB |
| Synapse | 1TBで5ドル | 10MB |

RPUは、Redshiftの計算する力の単位です。一番小さい4RPUなら、1時間1.5ドルです。東京のRedshiftは、1RPUを1時間で0.494ドルです。

データを保存する料金は、どれも別です。

### 1か月の計算例

全部で3TB（BigQueryは3TiB）を読み、Redshiftは4RPUで毎日20分動くとします。

| サービス | 計算 | 合計 |
| :--- | :--- | :--- |
| Redshift Serverless | 1.5ドル × 10時間 | 15ドル |
| BigQuery | （3 − 1）× 6.25ドル | 12.5ドル |
| Synapse | 3 × 5ドル | 15ドル |

この数字だけで、一番安いものは決められません。Redshiftは、SQLが終わるまでの時間で変わります。**同じデータと同じSQLで試し、実際の料金を見ましょう。**

## 料金が増えやすい使い方

### Redshift Serverless

画面が5分ごとに小さなSQLを送ると、何度も60秒分の料金がかかります。更新をまとめ、使う時間の上限を設定します。

開いたままの処理があると、RPUを使い続けることもあります。`BEGIN` で始めたら、必ず終わらせてください。

### BigQueryとSynapse

`SELECT *` は、使わない列まで読みます。必要な列だけを書きましょう。

BigQueryでは、`LIMIT 10` を付けても、読む量は減らないことがあります。日付で分けたテーブルを作り、日付の条件を付けます。

```sql
SELECT order_id, amount
FROM `my_project.shop.orders`
WHERE order_date = DATE '2026-12-01';
```

## 使いすぎを止める設定

| サービス | 設定 |
| :--- | :--- |
| Redshift Serverless | RPU時間の上限、最大RPU |
| BigQuery | 1回に読む量の上限、1日の割り当て |
| Synapse | 1日・1週・1か月に読む量の上限 |

BigQueryは、動かす前に読む量を調べられます。

```sh
bq query --use_legacy_sql=false --dry_run \
  'SELECT order_id FROM `my_project.shop.orders`'

bq query --use_legacy_sql=false --maximum_bytes_billed=10000000000 \
  'SELECT order_id FROM `my_project.shop.orders`'
```

1つ目は量を調べるだけです。2つ目は、約10GBより多く読むなら止まります。

Synapseでは、次のように決めます。

```sql
EXEC sp_set_data_processed_limit
  @type = N'daily',
  @limit_tb = 1;
```

メールの知らせだけでは、SQLは止まりません。上限の設定も使ってください。

## ファイルの形で速さと料金が変わる

CSVより、Parquetのように列ごとに保存する形がおすすめです。必要な列だけを読めるので、速くなり、読む量も減ります。

- 小さすぎるファイルを何万個も作らない
- 日付などでフォルダを分ける
- 圧縮する
- 使わない古いデータは、安い保存場所へ移す

## 試す手順

1. よく使うSQLを5つ選ぶ
2. 個人の情報を消した、同じデータを用意する
3. 1回目と2回目の時間を分けて記録する
4. 5人が同時に使う場面も試す
5. 計算、保存、通信の料金を足す

2回目は、前の結果を使って速くなることがあります。1回目だけ、2回目だけで比べないでください。

## よくある質問

### 使わないときは無料ですか？

計算の料金は、使わなければ基本的にかかりません。保存しているデータの料金は続きます。

### 毎日たくさん使うなら？

Redshiftの予約や、BigQueryの容量の料金も比べます。いつも動かすなら、読んだ量で払うより安くなることがあります。

### アプリの普通のデータベースとして使えますか？

向いていません。1人の注文を何度も書きかえるような使い方は、PostgreSQLなどを使います。この3つは、多くのデータをまとめて調べるためのものです。

## まとめ

- Redshiftは時間、BigQueryとSynapseは読んだ量で払う
- データがある場所の近くで選ぶ
- 必要な列だけを読み、使いすぎの上限を決める
- Azureで新しく作るなら、Fabricも比べる

## 参考にした資料

- [AWS公式：Redshiftの料金](https://aws.amazon.com/redshift/pricing/)
- [AWS公式：Redshift Serverlessの請求](https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-billing.html)
- [Google Cloud公式：BigQueryの料金](https://cloud.google.com/bigquery/pricing)
- [Google Cloud公式：BigQueryの料金を減らす](https://docs.cloud.google.com/bigquery/docs/best-practices-costs)
- [Microsoft公式：サーバーレスSQLプール](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/on-demand-workspace-overview)
- [Microsoft公式：読んだ量の数え方と上限](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/data-processed)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
