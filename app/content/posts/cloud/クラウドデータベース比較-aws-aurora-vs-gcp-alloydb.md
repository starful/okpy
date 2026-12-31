---
category: cloud
cover: /static/images/covers/aurora-alloydb.png
date: 2025-02-22
hatena_path: /entry/2025/02/22/150815
slug: クラウドデータベース比較-aws-aurora-vs-gcp-alloydb
summary: AWS AuroraとGoogle CloudのAlloyDBを、使えるデータベース、料金の決まり方、止まりにくさで比べます。RDSやCloud SQLで足りる場合も説明します。
title: AWS Aurora vs GCP AlloyDB｜違い・料金の決まり方・選び方を比較
description: AWS AuroraとGCP AlloyDBの違いを、公式資料で比較。MySQLへの対応、SLA、サーバーレス、分析の機能、料金の決まり方、RDSやCloud SQLで足りる場合まで説明します。
seo_description: AWS AuroraとGCP AlloyDBの違いを、公式資料で比較。MySQLへの対応、SLA、サーバーレス、分析の機能、料金の決まり方、RDSやCloud SQLで足りる場合まで説明します。
seo_title: AWS Aurora vs GCP AlloyDB｜違い・料金の決まり方・選び方を比較
---

**MySQLを使うならAurora、PostgreSQLならアプリがあるクラウドのほう**を選ぶのが基本です。AlloyDBはPostgreSQL専用で、MySQLは使えません。

どちらも、普通のデータベースサービスより高い性能を目指したものです。小さなアプリなら、[RDSとCloud SQL](/blog/マネージドデータベースサービスの選択-aws-rds-vs-gcp-cloud-sql)で足りることも多いので、先に比べましょう。

## AuroraとAlloyDBの違い

| 項目 | Aurora | AlloyDB |
| :--- | :--- | :--- |
| PostgreSQL | 使える | 使える |
| MySQL | 使える | 使えない |
| 保存の大きさ | 自動で増える（最大256TiB） | 自動で増える |
| 読む仕事を分ける | Auroraレプリカ | 読み取りプール |
| 使わないとき0まで下げる | サーバーレスでできる | AlloyDB Expressでできる（プレビュー） |
| 重い分析を速くする機能 | 別のサービスと組み合わせる | カラム型エンジン |

「PostgreSQL互換」でも、普通のPostgreSQLとすべて同じではありません。使っている拡張機能とバージョンが対応しているかを、先に調べてください。

## 料金はどう決まる？

### Aurora

1. データベースのマシン、またはサーバーレスの使用量
2. 保存したデータの量
3. 読み書き（I/O）の回数
4. バックアップ、データ転送

保存の設定は2つあります。

- **Aurora Standard**：読み書きの回数に料金がかかる
- **Aurora I/O-Optimized**：読み書きの料金がない代わりに、マシンと保存が高い

AWSは、読み書きの料金がAurora全体の25%を超えるなら、I/O-Optimizedが安くなる可能性があると説明しています。まずStandardで始め、請求書の割合を見て決めると分かりやすいです。

### AlloyDB

1. vCPUの数
2. メモリの大きさ
3. 保存したデータの量
4. バックアップ、データ転送

**普通の構成では、待っている予備のマシンの分もかかります。** 1台だけの構成は安くなりますが、問題が起きたときに自動で切り替わる相手がいません。

AlloyDBには、30日の無料トライアルのクラスタがあります。本物のデータを使う前に試せます。

## 止まりにくさの違い

| 構成 | 月の稼働率の約束（SLA） |
| :--- | :--- |
| Aurora：2つ以上のゾーンに置く | 99.99% |
| Aurora：1つのゾーン | 99.9% |
| AlloyDB：SLAの対象になる構成 | 99.99% |

SLAは、約束を守れなかったときに料金の一部を戻す決まりです。止まらない保証ではありません。

Auroraは、データを複数のゾーンに保存します。しかし、**データベースを動かすマシンが1台だけなら、すぐに代わるマシンがありません**。大切なサービスでは、別のゾーンにもう1台置きましょう。

## 性能はどちらが上？

AWSは、Auroraが普通のMySQLやPostgreSQLの最大6倍の処理量になると説明しています。これはAWSが決めた条件での値で、AlloyDBとの比較でもありません。**自分のアプリが6倍速くなるという意味ではない**ので、注意しましょう。

次の順で、自分で比べます。

1. 本物に近い量のデータを入れる
2. よく使うSQLと、遅いSQLを選ぶ
3. 同じ月額になる大きさにそろえる
4. 同時に使う人数を少しずつ増やす
5. 真ん中の時間、遅い5%の時間、料金を記録する

## サーバーレスが合う場合

Auroraのサーバーレスは、忙しさに合わせて大きさが変わります。新しいバージョンでは、使わないときに0まで下がります。

ただし、0から動き始めるときは、最初の接続が待たされます。夜だけ使わない開発用には便利ですが、いつでもすぐに返事が必要なサービスでは、最低の大きさを0より上にします。

ずっと忙しいデータベースでは、普通のマシンのほうが安いこともあります。

AlloyDB Expressも、使わないときに0まで下がります。まだプレビューなので、試作や開発で使い、大切なサービスには普通のAlloyDBを選びましょう。

## どちらを選ぶ？

### Auroraが合う場合

- MySQLを使っている
- アプリがAWSにある
- 使う量が時間で大きく変わる

### AlloyDBが合う場合

- PostgreSQLを使い、アプリがGoogle Cloudにある
- 注文などの普通の処理と、集計を同じデータベースで行いたい
- PostgreSQLの中で、意味の近い文章や商品を探すAIの機能を使いたい

### RDSやCloud SQLで足りる場合

- 利用者がまだ少ない
- 今の速さに困っていない
- 毎月の料金をできるだけ小さくしたい

## 移す前のチェックリスト

- データベースのバージョンが対応している
- 使っている拡張機能が対応している
- コピーで、すべての大切な画面を試した
- 止められる時間を決めた
- 元に戻す方法を試した
- 移した後の1か月の料金を計算した

## よくある質問

### AuroraはRDSの一部ですか？

AuroraはAmazon RDSの中で管理できます。しかし、データの保存の仕組みと料金は、RDS for MySQLやRDS for PostgreSQLと違います。

### AlloyDBでMySQLは使えますか？

使えません。Google CloudでMySQLを使うなら、Cloud SQLを考えます。

### AuroraからAlloyDBへ移せますか？

Aurora PostgreSQLなら方法があります。ただし、Auroraだけの機能や拡張は、そのまま動かない可能性があります。Aurora MySQLからは、データベースの種類も変えることになり、もっと大変です。

### Aurora DSQLとの違いは？

Aurora DSQLは、別の仕組みを持つサーバーレスのデータベースです。この記事で比べたAurora MySQLとAurora PostgreSQLとは、使える機能が違います。

## まとめ

**MySQLならAurora、PostgreSQLならアプリと同じクラウド。** まだ小さなアプリなら、RDSやCloud SQLから始め、困ったときに移す方法もあります。

最初に、使っている拡張機能の一覧を作りましょう。それだけで、使えない候補が分かることがあります。

## 参考にした資料

- [Amazon Auroraの説明（英語）](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/CHAP_AuroraOverview.html)
- [Auroraの料金（英語）](https://aws.amazon.com/rds/aurora/pricing/)
- [AuroraのSLA（英語）](https://aws.amazon.com/rds/aurora/sla/)
- [Auroraを0まで下げる設定（英語）](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html)
- [AlloyDBの説明（英語）](https://docs.cloud.google.com/alloydb/docs/overview)
- [AlloyDBの料金（英語）](https://cloud.google.com/alloydb/pricing)
- [AlloyDBのSLA（英語）](https://cloud.google.com/alloydb/sla)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
