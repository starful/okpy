---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250310111159.png
date: 2025-03-11
hatena_path: /entry/2025/03/11/201400
slug: データ統合の選択-aws-glue-vs-gcp-data-fusion
summary: AWS GlueとGoogle CloudのCloud Data Fusion、Dataflowを、作り方、料金、得意な処理で比較。Glue DataBrewやAzure Data Factoryとの違いも紹介します。
title: AWS GlueとData Fusion・Dataflowの違い｜料金とデータ統合の選び方
seo_title: AWS GlueとData Fusion・Dataflowの違い｜料金とデータ統合の選び方
description: AWS GlueとCloud Data Fusion・Dataflowの違いを、作り方と月額の計算例で比較。DataBrewの使いどころと、選ぶ前の確認点も解説します。
seo_description: AWS GlueとCloud Data Fusion・Dataflowの違いを、作り方と月額の計算例で比較。DataBrewの使いどころと、選ぶ前の確認点も解説します。
---

AWS Glue、Google Cloud の Cloud Data Fusion、Dataflow は、あちこちにあるデータを集め、形を整えて、分析用の場所へ入れるサービスです。この作業は ETL と呼ばれます。いちばん大きな違いは料金のしくみで、**Glue と Dataflow は処理が動いた時間だけ、Data Fusion は画面を使うための環境を置いている間ずっと**料金がかかります。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どれを選ぶか

- **データが S3 や Redshift にある**なら **AWS Glue**。
- **データを BigQuery に入れる、処理をコードで書ける**なら **Dataflow**。
- **Google Cloud で、画面の操作だけで多くのシステムをつなぎたい**なら **Cloud Data Fusion**。
- **表のデータを手作業で整えたい**なら、AWS の **Glue DataBrew**。
- **SQL で書ける変換だけ**なら、専用のサービスを使わず、Redshift や BigQuery の中で処理するほうが簡単です。

## 基本の違い

| サービス | 作り方と中身 | 料金がかかる時間 |
| :--- | :--- | :--- |
| AWS Glue | 画面、Python、Scala。中は主に Apache Spark | 処理が動いた時間 |
| Cloud Data Fusion | 主に画面。中は Apache Spark | 環境を置いた時間と、処理の時間 |
| Dataflow | コードかテンプレート。中は Apache Beam | 処理が動いた時間 |

3 つとも、まとめて処理する方法と、流れ続けるデータを処理する方法に対応しています。流れ続けるデータがいちばん得意なのは Dataflow です。

## 料金の比較

毎日 15 分の処理を 1 回、30 日動かした場合の目安です。処理の大きさは、どれも仮想 CPU 40 個、メモリ 160 GB ほどにそろえています。

| サービス | 計算 | 1 か月の目安 |
| :--- | :--- | :--- |
| AWS Glue 6.0 以降 | 10 DPU × 7.5 時間 × $0.308 | 約 23 ドル |
| AWS Glue 5.1 以前 | 10 DPU × 7.5 時間 × $0.44 | 約 33 ドル |
| Dataflow（バッチ） | CPU とメモリの合計 | 約 21 ドル＋データの並べ替え |
| Data Fusion（Basic） | 環境を置いたままの場合 | 約 1,098 ドル＋処理の料金 |

AWS は US East、Google Cloud は Iowa の単価です。Glue の単価は東京も同じです。

**Glue は新しいバージョンのほうが安い**ので、古いバージョンで動いている処理があれば、更新を検討する価値があります。急がない処理なら、さらに安い Flex という実行方法もあります。

### Data Fusion の料金は環境で決まる

| エディション | 1 時間 | 1 か月置いたまま |
| :--- | :--- | :--- |
| Developer | $0.35 | 約 256 ドル |
| Basic | $1.80 | 約 1,098 ドル（毎月 120 時間の無料分を引いたあと） |
| Enterprise | $4.20 | 約 3,066 ドル |

これとは別に、処理を動かすための Spark の環境の料金もかかります。つなぐシステムが多く、担当者がコードを書かないチームなら見合いますが、1 日 1 回の小さな処理だけに使うと割高です。

## AWS Glue の特徴

Glue は、いくつかの機能が集まったサービスです。

- **データカタログ**：S3 などにあるデータの一覧を作り、Athena や Redshift から探せるようにします。
- **クローラー**：データの形を読み取り、カタログに自動で登録します。
- **ETL ジョブ**：データを変換します。Glue Studio を使うと、画面で組み立てられます。
- **DataBrew**：表計算に近い画面で、データを整えます。

処理の料金には、1 回につき最低 1 分の決まりがあります。クローラーは最低 10 分です。小さなファイルが届くたびにクローラーを動かすと、費用がかさみます。

## Cloud Data Fusion の特徴

部品を線でつないで、データの流れを作ります。データベース、Salesforce、SAP などにつなぐ部品が用意されています。**コードを書かずに多くのシステムをつなげる**のが強みです。

一方で、複雑な変換を画面だけで作ると、あとから見て分かりにくくなります。変換は BigQuery の SQL に任せ、Data Fusion は「運ぶこと」に使うと整理しやすくなります。

## Dataflow の特徴

Apache Beam という書き方で処理を作ります。1 日分をまとめる処理と、流れ続けるデータの処理を、ほとんど同じコードで書けるのが特徴です。Pub/Sub から BigQuery へ入れるような決まった処理は、テンプレートを選ぶだけで動かせます。

自由に書ける分、Beam を覚える必要があります。Python や Java を書ける人がいないチームには向きません。

## Glue DataBrew はどんなときに使うか

DataBrew は、250 以上の変換を画面で選びながら、表のデータを整えるサービスです。空欄を埋める、日付の形をそろえる、重複を消す、といった作業に向いています。

- 画面を使う料金は、30 分ごとに 1 ドルです。
- 処理の料金は、ノード 1 つにつき 1 時間 0.48 ドルです。

どんなデータか分からない段階で中身を確かめるのに便利です。手順が決まったら、Glue のジョブに移すと管理しやすくなります。

## 目的別の選び方

| やりたいこと | おすすめ |
| :--- | :--- |
| S3 のデータを Athena で探せるようにする | Glue のデータカタログ |
| 毎晩、S3 のログを整えて Redshift へ | Glue のジョブ |
| アプリの記録をすぐに BigQuery へ | Dataflow、または Pub/Sub から直接 |
| SAP や Salesforce を BigQuery へ | Cloud Data Fusion |
| 担当者が表の汚れを直す | Glue DataBrew |

## 作る前に決めておくこと

1. **どれくらい新しいデータが必要か**：1 日 1 回で足りるなら、流れ続ける処理は作らないほうが簡単です。
2. **失敗したときにどうするか**：同じ処理をもう一度動かしても、データが二重にならないようにします。
3. **列が増えたらどうするか**：元のシステムの変更で処理が止まることは、よくあります。
4. **誰が直すか**：作った人がいなくても直せる方法を選びます。

## Azure も候補に入るなら

**Azure Data Factory** は、画面でデータの流れを組み立てるサービスで、立ち位置は Data Fusion に近いものです。社内のサーバーとつなぐための「セルフホステッド統合ランタイム」があるので、社内と Azure の間でデータを運びたい場合に向いています。

## よくある質問

### Glue と Dataflow は同じものですか

目的は同じですが、中のしくみが違います。Glue は主に Spark、Dataflow は Beam です。Spark のコードがすでにあるなら、Google Cloud では Dataflow より、Spark のマネージドサービスのほうが移しやすくなります。

### 小さな会社にも必要ですか

データが少ないうちは、データベースの定期実行の機能や、Lambda などの小さなプログラムで足ります。処理の数が増えて、どこで失敗したか分からなくなってきたら検討してください。

## まとめ

**AWS なら Glue、Google Cloud でコードを書けるなら Dataflow、画面でつなぎたいなら Data Fusion** です。Data Fusion だけは、使わない時間にも料金がかかるので、試したあとは環境を消すのを忘れないでください。

## 参考にした公式資料

- [AWS Glue の概要](https://docs.aws.amazon.com/glue/latest/dg/what-is-glue.html)
- [AWS Glue の料金](https://aws.amazon.com/glue/pricing/)
- [AWS Glue DataBrew の概要](https://docs.aws.amazon.com/databrew/latest/dg/what-is.html)
- [Cloud Data Fusion の概要](https://docs.cloud.google.com/data-fusion/docs/concepts/overview)
- [Cloud Data Fusion の料金](https://cloud.google.com/data-fusion/pricing)
- [Dataflow の料金](https://cloud.google.com/dataflow/pricing)
- [Azure Data Factory の概要](https://learn.microsoft.com/en-us/azure/data-factory/introduction)
