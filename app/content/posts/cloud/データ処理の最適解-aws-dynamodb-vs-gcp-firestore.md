---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250219075518.png
date: 2025-02-19
hatena_path: /entry/2025/02/19/075546
slug: データ処理の最適解-aws-dynamodb-vs-gcp-firestore
summary: AWS DynamoDBとGCP Firestoreの機能、コスト、パフォーマンスを比較し、企業がどのNoSQLデータベースを選ぶべきかを徹底解説。
title: 'AWS DynamoDB vs GCP Firestore: 企業が選ぶべきNoSQLはどっち?'
description: DynamoDB vs Firestoreの機能、コスト、パフォーマンスを徹底比較。リアルタイム性能やスケーラビリティの違いなど、企業選定の完全ガイド。
seo_title: 'AWS DynamoDB vs GCP Firestore: 企業が選ぶべきNoSQLはどっち?'
seo_description: DynamoDB vs Firestoreの機能、コスト、パフォーマンスを徹底比較。リアルタイム性能やスケーラビリティの違いなど、企業選定の完全ガイド。
---

**スマートフォンやWebの画面をすぐに更新したいならFirestore、AWSの中で大量のデータを決まった形で読むならDynamoDB**が基本です。

どちらもサーバーの管理がいらないNoSQLデータベースです。NoSQLは、表と表をつなぐ代わりに、使う形のままデータを置く方法です。

## DynamoDBとFirestoreの違い

| 項目 | DynamoDB | Firestore |
| :--- | :--- | :--- |
| 得意なこと | キーで素早く読む | 画面とデータを合わせる |
| 1件の大きさ | 400KBまで | 1MiBまで |
| 画面への自動更新 | 別に作る | できる |
| 電波がないとき | 別に作る | アプリに保存できる |
| 料金の数え方 | 読む量と書く量 | 読む件数と書く件数 |
| SLA（1つの地域） | 99.99% | 99.99% |

この記事では、FirestoreのStandardエディションで比べます。Firestoreには、検索の機能が多いEnterpriseエディションもあり、料金の数え方が違います。

## 料金の違い

### 1か月に1,000万回読み、200万回書く例

1件は1KBまで、保存は20GBです。DynamoDBはバージニア北部、Firestoreはアイオワの単価を使いました。

| 内容 | DynamoDB | Firestore |
| :--- | :--- | :--- |
| 読む | 1.25ドル | 2.55ドル |
| 書く | 1.25ドル | 1.26ドル |
| 保存 | 0ドル | 約2.85ドル |
| 合計 | 2.50ドル | 約6.66ドル |

DynamoDBはオンデマンド、最新の値を読む設定です。保存は最初の25GBが無料です。

Firestoreは、毎日同じ量を使うとして、1日5万回の読み取り、2万回の書き込み、1GiBの保存の無料分を引きました。

バックアップ、データ転送、索引、税金は入っていません。小さなアプリなら、Firestoreは無料分だけで足りることもあります。

### 料金が急に増える原因

- **DynamoDB**：表を全部読む `Scan` を何度も使う
- **DynamoDB**：1件が大きい。読む料金は4KBごと、書く料金は1KBごとに増える
- **Firestore**：1つの画面で何百件も読む
- **Firestore**：リアルタイム更新で、変わった書類を多くの人が読む

Firestoreで100件の一覧を1万人が1回ずつ開くと、100万回の読み取りです。一覧は20件ずつ出すなど、最初から読む数を減らしましょう。

## データの置き方の違い

### DynamoDB

表に項目を入れます。必ず**パーティションキー**を決めます。同じキーの中を並べるなら、ソートキーも使います。

たとえば「利用者ごとの注文を新しい順に読む」なら、次の形です。

| 役割 | 例 |
| :--- | :--- |
| パーティションキー | 利用者の番号 |
| ソートキー | 注文した日時 |

別の条件で探すには、索引を追加します。後から自由に検索するのは苦手なので、**先に「何で探すか」を書き出す**ことが大切です。

### Firestore

書類（ドキュメント）を、集まり（コレクション）に入れます。フォルダにファイルを入れる形に近いです。

1つの項目での検索は、最初から索引があります。複数の条件を合わせるときは、追加の索引が必要になることがあります。

## リアルタイムとオフライン

Firestoreは、データが変わるとアプリに知らせます。チャットや共同の買い物リストを作りやすい理由です。

AndroidとiPhoneのアプリ、Webでは、電波がないときも保存したデータを読めます。つながると、変えた内容を送ります。

DynamoDBで同じことをするには、変更を伝えるDynamoDB Streamsと、画面に送る仕組みを組み合わせます。

## 安全に使うために

### DynamoDB

アプリの画面から直接つながず、APIを間に置くのが普通です。IAMで、使える表と操作を決めます。

### Firestore

アプリから直接読めるので、**セキュリティルールがとても大切**です。試すときの「だれでも読める」設定のまま公開しないでください。

## どちらを選ぶ？

- **チャット、共同編集、スマートフォンのアプリ**：Firestore
- **LambdaなどAWSのサービスと使う**：DynamoDB
- **読み方が決まっていて、数がとても多い**：DynamoDB
- **1人で早く作りたい**：Firestore
- **表をつないで集計したい**：どちらより、[RDSやCloud SQL](/blog/マネージドデータベースサービスの選択-aws-rds-vs-gcp-cloud-sql)を先に考える

## よくある質問

### どちらが速いですか？

条件をそろえずに、どちらが速いとは言えません。データの形、地域、読む量で変わります。自分のデータで試してください。

### 後から変えられますか？

できますが、データの置き方も検索の書き方も違います。アプリのコードも直すので、簡単ではありません。最初に小さく試しましょう。

### お金の計算や在庫にも使えますか？

どちらにも、複数の変更をまとめて行うトランザクションがあります。全部できるか、全部やめるかにできます。複雑な集計が多いなら、表をつなげるデータベースが向いています。

## まとめ

- 画面とすぐに合わせるならFirestore
- 決まった読み方を大量に行うならDynamoDB
- 料金は、読む数と保存する量を入れて計算する

## 参考にした資料

- [DynamoDBの料金](https://aws.amazon.com/dynamodb/pricing/on-demand/)
- [DynamoDBの制限](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html)
- [DynamoDBのSLA](https://aws.amazon.com/dynamodb/sla/)
- [Firestoreの料金](https://cloud.google.com/firestore/pricing)
- [Firestoreの制限](https://firebase.google.com/docs/firestore/quotas)
- [FirestoreのSLA](https://cloud.google.com/firestore/sla)
- [Firestoreのオフライン機能](https://firebase.google.com/docs/firestore/manage-data/enable-offline)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
