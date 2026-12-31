---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250317122254.png
date: 2025-03-17
hatena_path: /entry/2025/03/17/122306
slug: 最適解-aws-secrets-manager-vs-gcp-secret-manager
summary: AWS Secrets ManagerとGoogle CloudのSecret Managerを、料金の例とパスワードの自動更新で比べます。鍵が外に出たときの対応も説明します。
title: AWS Secrets Manager vs GCP Secret Manager｜料金と自動更新の違い
description: AWS Secrets ManagerとGCP Secret Managerの違いを、公式の料金と機能で比較。月額の計算例、自動ローテーション、Parameter Storeとの使い分け、鍵が漏れたときの手順まで説明します。
seo_description: AWS Secrets ManagerとGCP Secret Managerの違いを、公式の料金と機能で比較。月額の計算例、自動ローテーション、Parameter Storeとの使い分け、鍵が漏れたときの手順まで説明します。
seo_title: AWS Secrets Manager vs GCP Secret Manager｜料金と自動更新の違い
---

**アプリが動いているクラウドのものを選びましょう。** AWSならSecrets Manager、Google CloudならSecret Managerです。

一番大きな違いは、パスワードの自動更新です。AWSには、RDSなどのパスワードを自動で変える機能があります。Google Cloudは「変える時間です」と知らせるだけで、**実際に変える処理は自分で作ります**。

## 何のためのサービス？

パスワードやAPIキーをコードに書くと、GitHubなどから外に出ることがあります。これらのサービスに入れると、次のことができます。

- 暗号化して保存する
- 使える人とアプリを決める
- 使った記録を残す
- 新しい値に変える

## 2つの違い

| 項目 | AWS Secrets Manager | Google Cloud Secret Manager |
| :--- | :--- | :--- |
| 自動で値を変える | 対応サービスはできる。ほかはLambdaで作る | 知らせを受けて動く処理を自分で作る |
| 1つの値の大きさ | 最大65,536バイト | 最大64KiB |
| 料金の数え方 | シークレットの数 | 有効なバージョンの数と場所 |
| 消した後 | 7日以上の待ち時間があり、戻せる | 設定すると、消す前に待ち時間を作れる |
| 使った記録 | CloudTrail | Cloud Audit Logs（設定が必要） |

## 料金の違い

### 20個、月100万回読む例

Google Cloudは、1つの場所に、有効なバージョンが1つずつある場合です。

| 内容 | AWS | Google Cloud |
| :--- | :--- | :--- |
| 保存 | 20 × 0.40ドル = 8ドル | 14 × 0.06ドル = 0.84ドル |
| 読む回数 | 100 × 0.05ドル = 5ドル | 99 × 0.03ドル = 2.97ドル |
| 合計 | 13ドル | 約3.81ドル |

Google Cloudは、毎月6バージョンと1万回の無料分を引きました。税金と、自動更新に使うサービスの料金は入っていません。

Google Cloudでは、**古いバージョンを無効にしただけでは、料金が続きます**。使わないと確かめてから、破棄しましょう。

### 読む回数を減らす

アプリが動くたびに毎回読むと、料金も時間も増えます。数分間だけメモリに覚えておく方法が便利です。ただし、値を変えた後に、古い値が少し残ることも考えます。

## 自動更新の違い

### AWS

RDS、Aurora、Redshiftなどの管理者パスワードは、Lambdaを作らなくても自動で変えられます。ほかのサービスのキーは、Lambdaで処理を作ります。

### Google Cloud

決めた時間になると、Pub/Subに知らせが届きます。Cloud Runなどで受け取り、次の処理を自分で作ります。

1. 新しいパスワードを作る
2. データベースなどのパスワードを変える
3. Secret Managerに新しいバージョンを入れる
4. アプリが新しい値で動くか確かめる
5. 古い値を無効にする

途中で失敗したときに戻す方法も必要です。

### 本当に自動更新が必要？

できるなら、パスワードやキーを**持たない方法**が一番です。AWSのIAMロールや、Google Cloudのサービスアカウントをアプリに付けると、クラウドの中では長く使う鍵がいらないことが多いです。

## AWSのParameter Storeとの使い分け

AWSには、設定を入れるParameter Storeもあります。

| 入れるもの | 合うサービス |
| :--- | :--- |
| URLや機能のオン・オフなどの設定 | Parameter Store（標準は無料） |
| パスワード、APIキー | Secrets Manager |

Parameter Storeでも値を暗号化できますが、AWSは、パスワードやAPIキーにはSecrets Managerをすすめています。

## 安全に使うチェックリスト

- 開発用と本番用の値を分ける
- アプリごとに、必要な値だけを読めるようにする
- 値をログや画面に出さない
- `.env` ファイルをGitに入れない
- だれが読んだかの記録を残す
- 値を変える手順を、一度試しておく

Google Cloudで「だれが読んだか」を残すには、データアクセスの監査ログをオンにします。[監査の記録の説明](/blog/セキュリティ監査-aws-cloudtrail-と-gcp-cloud-logging-の対決)も見てください。

## 鍵が外に出たときは？

GitHubなどに出してしまったら、**ファイルを消すだけでは足りません**。

1. すぐに新しい鍵を作り、アプリを切り替える
2. 出てしまった鍵を無効にする
3. 使われた記録と請求を調べる
4. どこから出たかを直す
5. 必要なら、会社の担当者やお客様に知らせる

悪用されている可能性があるなら、アプリが少し止まっても、先に無効にすることを考えます。

## どちらを選ぶ？

- **アプリがAWSにあり、RDSなどの管理者パスワードを自動で変えたい**：AWS Secrets Manager
- **アプリがCloud RunやGKEにある**：Google Cloud Secret Manager
- **両方のクラウドを使う**：それぞれのアプリに近いほうへ置く。同じ値を両方に置くなら、変える順番を決める

## よくある質問

### 環境変数に入れるだけではだめですか？

コードに書くよりは良い方法です。しかし、エラーの画面やログに出ることがあります。だれが見たか、いつ変えたかも分かりにくいです。

### Google Cloudのほうが安いので、AWSからも使うべきですか？

おすすめしません。別のクラウドへ入るための鍵や設定が必要になり、間違いやすくなります。数ドルの差より、簡単で安全な形を選びましょう。

### KMSとの違いは？

KMSは、データを暗号化する鍵を管理します。Secrets ManagerやSecret Managerは、パスワードなどの値を保存します。詳しくは[AWS KMSとCloud KMSの比較](/blog/セキュリティ強化への道-aws-kms-vs-gcp-cloud-kms)で説明しています。

### どのくらいの間隔で変えればよいですか？

会社の決まりと、値が出たときの影響で決めます。人が辞めたとき、外に出た可能性があるときは、予定を待たずに変えます。

## まとめ

**アプリと同じクラウドのサービスを使い、できる場所では鍵を持たない方法にする。** これが一番簡単で安全です。

最初に、コードの中にパスワードやAPIキーが残っていないかを探しましょう。見つけたら、移すだけでなく、新しい値に変えてください。

## 参考にした資料

- [AWS Secrets Managerの料金（英語）](https://aws.amazon.com/secrets-manager/pricing/)
- [AWSが管理する自動更新（英語）](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html)
- [AWS Parameter Storeの説明（英語）](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
- [Google Cloud Secret Managerの料金（英語）](https://cloud.google.com/secret-manager/pricing)
- [Secret Managerの更新の知らせ（英語）](https://docs.cloud.google.com/secret-manager/docs/secret-rotation)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
