---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320142859.png
date: 2025-03-22
hatena_path: /entry/2025/03/22/101632
slug: セキュリティ監査-aws-cloudtrail-と-gcp-cloud-logging-の対決
summary: AWS CloudTrailとGoogle CloudのCloud Audit Logsを、残る記録、保管期間、料金で比べます。最初にするべき設定と、2つのクラウドの記録をまとめる方法も説明します。
title: 'セキュリティ監査: AWS CloudTrail vs GCP Cloud Logging 徹底比較'
description: AWS CloudTrailとGCP Cloud Logging（Cloud Audit Logs）のセキュリティ監査ログ機能を徹底比較。ログ収集・保管・分析の違いやマルチクラウドにおけるセキュリティ監査のポイントを解説します。
seo_title: 【比較】AWS CloudTrail vs GCP Cloud Logging｜セキュリティ監査ログの違い — OKPy
seo_description: AWS CloudTrailとGCP Cloud Loggingのセキュリティ監査ログ機能を徹底比較！ログ収集、保管、分析手法の違いやマルチクラウド運用におけるセキュリティ監査のポイントを分かりやすく解説します。
---

AWSで「だれが、いつ、何をしたか」を調べるなら**CloudTrail**、Google Cloudなら**Cloud Audit Logs**を使います。Cloud Loggingは、その記録を保管して探す場所です。

2つは、どちらか1つを選ぶものではありません。**AWSの操作はCloudTrail、Google Cloudの操作はCloud Audit Logs**に残ります。両方のクラウドを使っているなら、両方の設定が必要です。

## CloudTrailとCloud Loggingの違い

| 項目 | AWS CloudTrail | Google Cloud |
| :--- | :--- | :--- |
| 監査の記録 | CloudTrail | Cloud Audit Logs |
| 記録を探す場所 | イベント履歴、CloudWatch Logs、Athena | Cloud Logging |
| 最初から残る記録 | 管理の操作 | 管理の操作 |
| 最初の保管期間 | 90日 | 400日 |
| アプリのログ | CloudWatch Logsを使う | Cloud Loggingで扱える |

「管理の操作」とは、サーバーを作る、権限を変える、設定を消すなどの操作です。

## 最初から残るもの、残らないもの

### AWS

イベント履歴では、最近90日の管理の操作を無料で見られます。地域（リージョン）ごとの記録です。

次の記録は、自分で設定しないと残りません。

- S3のファイルを読んだ、書いたなどの**データイベント**
- 90日より前の記録

長く残すには、**証跡（トレイル）**を作り、S3に保存します。

### Google Cloud

管理アクティビティの記録は必ず残り、止めることはできません。400日間、無料で保管されます。

データを読んだ、書いたなどの**データアクセスの記録**は、多くのサービスで自分でオンにします。BigQueryのように、最初から残るサービスもあります。

普通のログは、最初の設定では30日で消えます。長さは最大3,650日まで変えられます。

## 料金の違い

| 内容 | 料金 |
| :--- | :--- |
| CloudTrail：最近90日の履歴 | 無料 |
| CloudTrail：S3への最初の1つの管理記録 | 記録を送る料金は無料 |
| CloudTrail：2つ目からの管理記録 | 10万件で2ドル |
| CloudTrail：データイベント | 10万件で0.10ドル |
| Cloud Logging：管理アクティビティ | 無料（400日） |
| Cloud Logging：普通のログ | 1GiBで0.50ドル、毎月50GiBまで無料 |
| Cloud Logging：30日を超える保管 | 1GiBで月0.01ドル |

S3の保存、検索、データ転送には、別の料金がかかります。

**すべてのデータイベントをオンにすると、件数が急に増えることがあります。** 個人情報があるバケットなど、必要な場所から始めましょう。

### CloudTrail Lakeは新しく始められない

CloudTrail Lakeは、2026年5月31日から新しい利用者の受付を終えました。古い記事ですすめられていても、新しく使う場合は、S3とAthena、またはCloudWatchを使う方法を考えます。

## 最初にする設定

### AWSのチェックリスト

- すべての地域の管理の操作を記録する証跡を作る
- 組織で使うなら、全部のアカウントをまとめる
- 記録用のS3を別のアカウントに置き、消せる人を少なくする
- ログファイルの検証をオンにし、後で変えられていないか確かめられるようにする
- 大切なS3だけ、データイベントをオンにする

### Google Cloudのチェックリスト

- 大切なデータがあるサービスで、データアクセスの記録をオンにする
- 組織全体の記録を、1つのログバケットにまとめる
- 必要な期間に合わせて、保管日数を変える
- 見られる人を少なくする
- 法律や社内の決まりで必要なら、ログバケットをロックする

ロックは、後で戻せません。期間と費用を確かめてから使います。

## どんな操作に注意する？

全部を人が見るのは難しいので、次の操作で知らせを出しましょう。

- 一番強い管理者でログインした
- 権限を増やした、新しい鍵を作った
- 記録を止めた、保存先を消した
- データを外の人へ公開した
- いつもと違う国や時間から操作した

CloudTrailの記録がS3に届くまでは、平均で約5分です。必ず5分で届く約束ではないので、すぐに止める仕組みとして頼りすぎないようにします。

危ない動きを自動で見つけるには、[脅威検知サービスの比較](/blog/徹底比較-aws・gcp・azureの脅威検知サービスをプロが解説-guardduty-scc-defende)も参考になります。

## 2つのクラウドの記録をまとめるには？

まず、それぞれのクラウドで正しく記録します。その後、同じ場所へ送ります。

1. まとめて探す道具を1つ決める（SIEMと呼ぶ道具や、BigQueryなど）
2. 時刻を世界の基準時刻（UTC）でそろえる
3. 利用者、操作、対象、結果の名前をそろえる
4. 最初は、管理の操作だけを送る

全部を送ると、データ転送と保存の料金が2つのクラウドでかかります。必要な記録だけを選びましょう。

## よくある質問

### CloudTrailとCloudWatchの違いは？

CloudTrailは「だれがAWSを操作したか」、CloudWatchは「動いているものの状態やログ」を見ます。CloudTrailの記録をCloudWatch Logsへ送り、知らせを出すこともできます。

### 監査の記録は何年残せばよいですか？

業種、契約、国の決まりで違います。法律や社内の担当者に確認し、その期間に合わせて設定してください。

### 記録を残せば、会社の規則を守ったことになりますか？

なりません。だれが確認するか、問題を見つけたときにどうするかも必要です。

### 記録は消されませんか？

Google Cloudの管理アクティビティは、利用者が変えたり止めたりできません。S3に置いた記録は、権限があれば消せるので、別のアカウントに置いて守ります。

## まとめ

**AWSでは、90日より長く残すために証跡を作る。Google Cloudでは、必要なデータアクセスの記録をオンにする。** この2つが最初の大切な設定です。

まず今日、AWSのイベント履歴かGoogle Cloudのログ画面を開き、最近の権限の変更を1つ探してみましょう。

## 参考にした資料

- [CloudTrailの説明（英語）](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [CloudTrailの料金（英語）](https://aws.amazon.com/cloudtrail/pricing/)
- [CloudTrail Lakeの受付終了（英語）](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html)
- [Cloud Audit Logsの説明（英語）](https://docs.cloud.google.com/logging/docs/audit)
- [Cloud Loggingの保管期間（英語）](https://docs.cloud.google.com/logging/quotas)
- [Google Cloudのログの料金（英語）](https://cloud.google.com/products/observability/pricing)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
