---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250218142918.png
date: 2025-02-18
hatena_path: /entry/2025/02/18/143000
slug: マネージドデータベースサービスの選択-aws-rds-vs-gcp-cloud-sql
summary: AWS RDSとGoogle Cloud SQLを、使えるデータベース、料金の決まり方、止まりにくさで比べます。SQL Serverを使う場合のAzure SQL Databaseとの違いも説明します。
title: AWS RDS vs GCP Cloud SQL徹底比較:料金・性能・可用性で選ぶ | OKPy
description: AWS RDSとGCP Cloud SQLの違いを、公式資料で比較。使えるデータベース、料金の見積もり方、SLA、性能の測り方、SQL ServerでのAzure SQL Databaseとの選び方まで説明します。
seo_title: AWS RDS vs GCP Cloud SQL徹底比較:料金・性能・可用性で選ぶ | OKPy
seo_description: AWS RDSとGCP Cloud SQLの違いを、公式資料で比較。使えるデータベース、料金の見積もり方、SLA、性能の測り方、SQL ServerでのAzure SQL Databaseとの選び方まで説明します。
---

**アプリがAWSにあるならRDS、Google CloudにあるならCloud SQL**を先に考えましょう。アプリとデータベースを同じクラウドの同じ地域に置くと、通信が速く、管理も簡単です。

Oracle、MariaDB、Db2を使うなら、Cloud SQLでは使えないのでRDSが候補です。SQL Serverを使うなら、Azure SQL Databaseも一緒に比べます。

## RDSとCloud SQLの違い

どちらも、バックアップや更新などの管理を手伝ってくれるデータベースです。

| 項目 | AWS RDS | Cloud SQL |
| :--- | :--- | :--- |
| MySQL、PostgreSQL | 使える | 使える |
| SQL Server | 使える | 使える |
| MariaDB、Oracle、Db2 | 使える | 使えない |
| 止まりにくくする設定 | マルチAZ | 高可用性（HA） |
| 読むためのコピー | リードレプリカ | リードレプリカ |
| 主なプラン | マシンの種類で選ぶ | EnterpriseとEnterprise Plus |

もっと高い性能が必要な場合は、[AuroraとAlloyDBの比較](/blog/クラウドデータベース比較-aws-aurora-vs-gcp-alloydb)も見てください。

## 料金はどう決まる？

同じ「4 vCPU」でも、CPUの種類やメモリが違うので、1つの数字だけでは比べられません。次の合計で見積もります。

1. データベースのマシン（vCPUとメモリ）
2. 保存するデータの大きさと速さ
3. 予備のデータベース
4. バックアップ
5. 外へ送るデータ
6. SQL ServerやOracleのライセンス

### 見積もるときの条件をそろえる

[AWSの計算ツール](https://calculator.aws/)と[Google Cloudの計算ツール](https://cloud.google.com/products/calculator)に、同じ条件を入れます。

| 入れる内容 | 例 |
| :--- | :--- |
| 場所 | 東京 |
| データベース | PostgreSQL |
| マシン | 2 vCPU、メモリ8GB前後 |
| 保存 | SSD 100GB |
| 止まりにくくする設定 | あり、なしの両方 |
| 使う時間 | 1か月ずっと |

### 料金で見落としやすいこと

- **止めても無料にはなりません。** どちらも、保存したデータなどの料金が続きます
- **RDSは、止めても7日たつと自動で動き始めます**
- **自動で増えた保存の大きさは、自動では戻りません。** 上限を決めておきましょう
- 長く使うと決まっていれば、1年や3年の約束で安くなる場合があります

## 止まりにくさの違い

予備を別の場所（ゾーン）に置くと、1か所で問題が起きても、予備に切り替わります。

| 構成 | 月の稼働率の約束（SLA） |
| :--- | :--- |
| RDS：1台だけ | 99.5% |
| RDS：マルチAZ | 99.95% |
| Cloud SQL Enterprise：HA | 99.95%（メンテナンスを除く） |
| Cloud SQL Enterprise Plus：HA | 99.99%（メンテナンスを含む） |

SLAは「絶対に止まらない」という意味ではありません。約束より長く止まったときに、料金の一部が戻る決まりです。

RDSの予備が1台の構成と、Cloud SQLのHAでは、**普段は予備から読むことができません**。読む仕事を分けたいときは、リードレプリカを別に作ります。RDSのMySQLとPostgreSQLには、読むこともできる予備を2台置く構成もあります。

切り替わるときは、接続が一度切れます。アプリには、もう一度つなぐ処理を入れてください。

## 性能はどう比べる？

「どちらが速い」と一言では決められません。マシン、保存の種類、SQL、アプリとの距離で変わります。

1. 本物に近い量のデータを入れる
2. よく使うSQLを10個ほど選ぶ
3. アプリと同じ地域から動かす
4. 真ん中の値と、遅い5%の時間を見る
5. 同じ月額になる構成どうしで比べる

遅いときは、大きなマシンに変える前に、索引（インデックス）とSQLを確認しましょう。

## SQL Serverならどれを選ぶ？

SQL Serverでは、Azure SQL Databaseも大切な候補です。3つは、普通のSQL Serverとの近さが違います。

| サービス | 合う場合 |
| :--- | :--- |
| RDS for SQL Server | AWSで、今のSQL Serverに近い形で使いたい |
| Cloud SQL for SQL Server | Google Cloudのアプリから使いたい |
| Azure SQL Database | 新しいアプリで、管理をできるだけ減らしたい |

### ライセンスの違い

- **RDS**：料金に含む方法と、条件を満たす自分のライセンスを使う方法があります
- **Cloud SQL**：料金に含まれます。自分のライセンスは使えません。4 vCPUより小さくても、4 vCPU分のライセンス料がかかります
- **Azure SQL Database**：プランによって、持っているライセンスで安くなる「Azure ハイブリッド特典」を使えます。Hyperscaleには、SQLのライセンス料がありません

小さなSQL Serverでは、マシンよりライセンスのほうが高いこともあります。必ず分けて見積もりましょう。

### 移す前に確認する機能

| 機能 | 注意すること |
| :--- | :--- |
| バックアップ（.bak）から戻す | RDSとCloud SQLはできる。Azure SQL Databaseではできない |
| SQL Server Agent | Azure SQL Databaseでは使えない |
| Database Mail | Cloud SQLでは使えない |
| 別のデータベースを1つのSQLで読む | Azure SQL Databaseでは、別の方法が必要 |
| リードレプリカ | RDSとCloud SQLでは、Enterpriseエディションが必要 |

Azureで今のSQL Serverに近い機能が必要なら、**Azure SQL Managed Instance**も調べてください。Azure SQL Databaseとは別のサービスです。

### 使わない時間が長い場合

Azure SQL Databaseのサーバーレスは、使わないと自動で止まり、その間は保存の料金だけになります。次につなぐと自動で動きますが、最初の接続には時間がかかります。

試すための無料枠もあります。1つのデータベースで毎月10万vCore秒と32GBまで使えますが、SLAはありません。

## どちらを選ぶ？

### RDSが合う場合

- アプリがEC2、ECS、LambdaなどAWSにある
- Oracle、MariaDB、Db2を使う
- SQL Serverで、自分のライセンスを使いたい

### Cloud SQLが合う場合

- アプリがCloud RunやGKEなどGoogle Cloudにある
- BigQueryでもデータを調べたい
- メンテナンスも含めて99.99%の約束が必要で、Enterprise Plusを使える

## 移すときの順番

1. 使っているデータベースの版と機能を書き出す
2. コピーで試し、使えない機能がないか見る
3. 移す時間と、戻す方法を決める
4. 小さなアプリから移す
5. 移した後、件数と大切なデータを比べる

バックアップは、作るだけでは足りません。**実際に戻せるか**を、一度試しておきましょう。

## よくある質問

### 初心者にはどちらが簡単ですか？

普段使っているクラウドのほうが簡単です。どちらも画面からデータベースを作れます。

### 無料で使えますか？

新しく始める人向けのクレジットなどがあります。条件が変わるので、公式ページで確認してください。試した後は、データベースとバックアップを消したかも見ましょう。

### サーバーに自分で入れるより高いですか？

マシンの料金だけなら高く見えることがあります。バックアップ、更新、夜の対応にかかる時間も入れて比べてください。

### AWSのアプリからCloud SQLを使えますか？

使えますが、通信が遠くなり、外へ送る料金もかかります。特別な理由がなければ、同じクラウドに置きましょう。

## まとめ

**まずアプリがある場所、次に使いたいデータベースの種類、最後に同じ条件の料金で決めます。** SQL Serverなら、ライセンスと使えない機能も先に確認しましょう。

最初の一歩として、上の表の条件を2つの計算ツールに入れ、予備あり、なしの料金を比べてみてください。

## 参考にした資料

- [Amazon RDSの説明（英語）](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html)
- [Amazon RDSのSLA（英語）](https://aws.amazon.com/rds/sla/)
- [RDSを一時的に止める（英語）](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html)
- [RDSのSQL Serverライセンス（英語）](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/SQLServer.Concepts.General.Licensing.html)
- [Cloud SQLのエディション（英語）](https://docs.cloud.google.com/sql/docs/mysql/editions-intro)
- [Cloud SQLの料金（英語）](https://cloud.google.com/sql/pricing)
- [Cloud SQLのSQL Server機能（英語）](https://docs.cloud.google.com/sql/docs/sqlserver/features)
- [Azure SQL Databaseの機能比較（英語）](https://learn.microsoft.com/en-us/azure/azure-sql/database/features-comparison?view=azuresql)
- [Azure SQL Databaseのサーバーレス（英語）](https://learn.microsoft.com/en-us/azure/azure-sql/database/serverless-tier-overview?view=azuresql)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
