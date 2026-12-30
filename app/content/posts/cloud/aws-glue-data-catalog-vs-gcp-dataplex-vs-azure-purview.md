---
category: cloud
cover: /static/images/covers/glue-data-catalog-vs-knowledge-catalog.png
date: 2026-02-27
hatena_path: /entry/2026/02/27/090000_1
slug: aws-glue-data-catalog-vs-gcp-dataplex-vs-azure-purview
summary: AWS Glue Data CatalogとGoogle CloudのKnowledge Catalog（旧Dataplex）を、機能、権限管理、料金で比較。終了が決まったMicrosoft Purviewのデータ管理機能と、移行先も説明します。
title: AWS Glue Data CatalogとKnowledge Catalog（旧Dataplex）の違い｜Purviewからの移行先も
seo_title: AWS Glue Data CatalogとKnowledge Catalog（旧Dataplex）の違い｜Purviewからの移行先も
description: AWS Glue Data CatalogとKnowledge Catalog（旧Dataplex）の違いを、機能、権限管理、料金の計算例で比較。2027年11月に終わるPurviewのデータ管理機能の移行先も解説します。
seo_description: AWS Glue Data CatalogとKnowledge Catalog（旧Dataplex）の違いを、機能、権限管理、料金の計算例で比較。2027年11月に終わるPurviewのデータ管理機能の移行先も解説します。
---

データカタログは、社内のデータの「目録」です。どこに、どんなデータがあり、だれが使ってよいかを探せるようにします。AWS には **Glue Data Catalog**、Google Cloud には **Knowledge Catalog** があります。Knowledge Catalog は、**以前 Dataplex と呼ばれていたもの**です。

2026 年には大きな変化が 2 つありました。

- **Dataplex Universal Catalog** は、4 月 10 日に **Knowledge Catalog** へ名前が変わりました。
- **Microsoft Purview のデータ管理機能**は、終了が決まりました。新しいアカウントは作れず、サポートは **2027 年 11 月 12 日**までです。

内容と料金は、2026 年 12 月に各社の公式ページで確認したものです。

## 結論：データがある場所で選ぶ

- **データが S3 や Redshift にある**：Glue Data Catalog と Lake Formation
- **データが BigQuery や Cloud Storage にある**：Knowledge Catalog
- **Microsoft Fabric を使っている**：Fabric の OneLake カタログ
- **これから Purview でデータ管理を始めたい**：新しくは始められないので、Fabric など別の方法を選ぶ

カタログは、分析のサービスとつながって初めて役に立ちます。カタログだけを見て、別のクラウドを選ぶ必要はほとんどありません。

## 基本の違い

| 項目 | AWS Glue Data Catalog | Knowledge Catalog |
| :--- | :--- | :--- |
| 主な役割 | 表の定義を分析サービスに渡す | データを探し、説明と品質を管理する |
| 登録の方法 | クローラー、API、連携サービス | BigQuery などは自動 |
| 細かい権限 | Lake Formation で表、列、行、セルまで | BigQuery など、各サービスの権限を使う |
| データの流れの記録 | Glue、EMR、SageMaker AI など | BigQuery などを自動で記録 |
| 品質の確認 | Glue Data Quality | データ品質スキャン |
| 用語集 | あり | あり |

以前は「Glue は表の定義、Dataplex は管理」という分け方でした。今は Glue Data Catalog にも、用語集、意味で探す検索、データの流れの記録が入り、**できることは近づいています**。

## 権限の管理は別に考える

カタログに載せることと、データを見せることは別です。

**AWS** では、**Lake Formation** がデータの権限を受け持ちます。表だけでなく、列、行、セルの単位で見せる範囲を決められます。タグを付けて、まとめて権限を渡すこともできます。Lake Formation の権限を作る料金と、連携サービスで使う料金はかかりません。

**Google Cloud** では、BigQuery や Cloud Storage の側で権限を設定します。Knowledge Catalog で表を見つけても、元のデータの権限がなければ中身は読めません。

個人情報を扱うなら、先に「どの列に個人情報があるか」を印として残し、その印をもとに権限を決めると、あとの管理が楽になります。

## 料金の比較

| 項目 | AWS Glue Data Catalog | Knowledge Catalog |
| :--- | :--- | :--- |
| 保存 | 100 万個まで無料、超えた分は 10 万個につき月 1 USD | 自動で入る表の情報は無料、追加した情報は 1 GiB につき月 2 USD |
| 読み書き | 月 100 万回まで無料、超えた分は 100 万回につき 1 USD | 無料 |
| データの調査 | クローラー 1 DPU 時間 0.44 USD | 1 DCU 時間 0.06 USD から、月 100 DCU 時間まで無料 |
| データの流れの記録 | AWS のサービスから自動で入る分は無料 | 1 DCU 時間 0.089 USD から |
| 品質の確認 | 使った処理の時間で課金 | 1 DCU 時間 0.089 USD から |

DPU と DCU は、処理の大きさと時間を合わせた単位です。1 単位の中身が違うので、単価だけでは比べられません。Glue のクローラーは、1 回につき最低 10 分の料金がかかります。Knowledge Catalog の料金は、請求書では今も「Dataplex」の名前で出ます。

### 計算例：表やパーティションが 200 万個ある場合

Glue Data Catalog に 200 万個を保存し、月 300 万回読み書きするとします。

- 保存：無料の 100 万個を引いた 100 万個で、10 USD
- 読み書き：無料の 100 万回を引いた 200 万回で、2 USD
- 合計：**月 12 USD** ほど

カタログそのものは、大きな金額になりません。費用が増えやすいのは、**クローラー、品質の確認、データの流れの記録を、広い範囲で何度も動かすとき**です。大切な表だけを選んで始めてください。

## Purview のデータ管理機能を使っている場合

終わるのは、Purview の **Unified Catalog と、以前の Azure Purview から続くデータ管理機能**です。Purview のすべてが終わるわけではありません。秘密度ラベルや情報漏えい対策など、セキュリティとコンプライアンスの機能は続きます。

| 時期 | 内容 |
| :--- | :--- |
| 2026 年 11 月 | 終了の発表。新しいアカウントは作成できない |
| 2027 年 11 月 12 日まで | 今の機能は保守だけで続く |
| そのあと | サポート終了 |

Microsoft は、データの近くで管理する形に変えるとして、**Microsoft Fabric** への移行を案内しています。Fabric の OneLake カタログでは、データを探し、管理の状態を確認し、権限をまとめて見られます。

今すぐ止まるわけではないので、次の順番で準備します。

1. 登録しているデータ、用語集、品質のルールを一覧にする
2. 実際に使っているものだけを残す
3. Fabric に同じ機能があるかを確認する
4. 合わないものは、別のカタログ製品も比べる

Azure だけでなく、社内のサーバーやほかのクラウドのデータも Purview に登録していた場合は、3 番の確認に時間がかかります。早めに始めてください。

## 使い始める順番

最初から全社のデータを登録しようとすると、ほとんど続きません。

1. よく使われる表を 10 個ほど選ぶ
2. 表ごとに、持ち主と短い説明を書く
3. 個人情報が入っている列に印を付ける
4. 探す人に使ってもらい、足りない説明を足す
5. うまくいったら、次の部署に広げる

道具より大事なのは、**説明を直す人を決めること**です。持ち主のいない目録は、すぐに古くなります。

## よくある質問

### Dataplex の設定やプログラムは、作り直しが必要ですか

必要ありません。公式資料によると、変わったのはサービスの名前で、API、クライアント ライブラリ、コマンド、IAM の名前はそのままです。

### Glue Data Catalog だけで、データの管理は足りますか

表の定義を共有するだけなら足ります。列や行ごとに見せる範囲を変えたいなら、Lake Formation も使います。

### AWS と Google Cloud の両方にデータがあります

まず、それぞれのクラウドのカタログを使い、表の名前と持ち主の書き方をそろえます。全体を 1 か所で探す必要が強くなったら、複数のクラウドに対応した製品を検討します。

## まとめ

**データがある場所のカタログを使う**のが基本です。Purview のデータ管理機能だけは、新しく選ばず、使っているなら 2027 年 11 月までの移行を計画してください。

## 参考にした公式資料

- [AWS Glue Data Catalog](https://docs.aws.amazon.com/glue/latest/dg/catalog-and-crawler.html)
- [AWS Glue の料金](https://aws.amazon.com/glue/pricing/)
- [AWS Lake Formation とは](https://docs.aws.amazon.com/lake-formation/latest/dg/what-is-lake-formation.html)
- [Knowledge Catalog の概要](https://docs.cloud.google.com/knowledge-catalog/docs/introduction)
- [Knowledge Catalog の料金](https://cloud.google.com/products/knowledge-catalog/pricing)
- [Microsoft Purview のデータ管理](https://learn.microsoft.com/en-us/purview/data-governance-overview)
- [Purview のデータ管理機能の終了のお知らせ](https://techcommunity.microsoft.com/blog/microsoft-security-blog/a-next-step-in-the-evolution-of-the-microsoft-data-governance-strategy/4572227)
- [Microsoft Fabric の OneLake カタログ](https://learn.microsoft.com/en-us/fabric/governance/onelake-catalog-overview)
