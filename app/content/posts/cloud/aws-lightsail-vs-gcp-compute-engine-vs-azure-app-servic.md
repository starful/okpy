---
category: cloud
cover: /static/images/covers/small-site-hosting.png
date: 2025-12-11
hatena_path: /entry/2025/12/11/_AWS_Lightsail_vs_GCP_Compute_Engine_vs_Azure_App_Service%3A_%E5%B0%8F%E8%A6%8F%E6%A8%A1%E3%82%A2%E3%83%97%E3%83%AA%E3%83%BBWeb%E3%82%B5%E3%82%A4%E3%83%88%E3%83%9B%E3%82%B9%E3%83%86%E3%82%A3%E3%83%B3%E3%82%B0
slug: aws-lightsail-vs-gcp-compute-engine-vs-azure-app-servic
summary: 小さなWebサイトを置く場所として、AWS Lightsail、Google Compute Engine、Azure App Serviceを、料金と世話の量で比べます。
title: Lightsail vs Compute Engine vs App Service｜小さなサイトの料金と選び方
seo_title: Lightsail vs Compute Engine vs App Service｜小さなサイトの料金と選び方
description: 小さなサイトに合うクラウドをAWS Lightsail、Google Compute Engine、Azure App Serviceで比較。月の料金、無料枠、通信量、サーバーの世話、WordPressとPythonアプリの選び方を説明します。
seo_description: 小さなサイトに合うクラウドをAWS Lightsail、Google Compute Engine、Azure App Serviceで比較。月の料金、無料枠、通信量、サーバーの世話、WordPressとPythonアプリの選び方を説明します。
---

この3つは、同じ種類のサービスではありません。大きな違いは、**サーバーの世話を自分でするか**です。

- **Lightsail**：毎月の料金が分かりやすい小さなサーバー
- **Compute Engine**：細かく決められるサーバー
- **App Service**：コードを置くと動く場所。サーバーの更新は任せられる

## どれを選ぶ？

| 作りたいもの | 最初に見るもの |
| :--- | :--- |
| WordPressのブログ | Lightsail |
| Linuxやサーバーの勉強 | Compute Engineの無料枠 |
| PythonやNode.jsのWebアプリ | App Service |
| 使う人が少ないAPI | Google Cloud Runも比べる |
| HTMLだけのサイト | サーバーなしで公開できるサービス |

HTML、CSS、画像だけなら、この3つは大きすぎます。S3とCloudFront、Firebase Hosting、Azure Static Web Appsなどを使えます。

## 料金の例

| サービス | 大きさ | 1か月の目安 |
| :--- | :--- | :--- |
| Lightsail（Linux） | 1GB・IPv4付き | 7ドル |
| Lightsail（Linux） | 2GB・IPv4付き | 12ドル |
| Compute Engine `e2-micro` | 1GB・アメリカ | 約6.11ドル＋IPなど |
| Compute Engine `e2-small` | 2GB・アメリカ | 約12.23ドル＋IPなど |
| App Service B1（Linux） | 1.75GB・東日本 | 約13.87ドル |

1か月は730時間です。Compute Engineは、外向きのIPv4が約3.65ドル、ディスクと外に出る通信も別です。東京では高くなります。

Lightsailの料金には、サーバー、ディスク、決まった量の通信が入っています。7ドルの形なら、ディスク40GBと通信2TBです。リージョンによって、使える通信の量が少ないことがあります。

## 無料で使える？

### Compute Engine

`e2-micro` 1台分が、毎月無料の中に入ります。ただし、**オレゴン、アイオワ、サウスカロライナの3つのリージョンだけ**です。東京は入りません。ディスクは標準の永続ディスク30GBまで、外に出る通信は1GBまでです。

外向きのIPや、違う種類のディスクで料金がかかることがあるので、請求の画面を見ましょう。

### App Service

F1は無料ですが、CPUを使えるのは1日60分です。試すためのもので、本番に使うものではありません。

### Lightsail

新しいAWSの利用者には、無料枠があります。始めた時期で内容が違うので、申し込む画面で確かめてください。

## 世話の量の違い

| 仕事 | LightsailとCompute Engine | App Service |
| :--- | :--- | :--- |
| OSの更新 | 自分 | Azure |
| PythonやNode.jsの更新 | 自分 | 新しい版を自分で選ぶ |
| アプリの更新 | 自分 | 自分 |
| HTTPS | 自分で設定 | 画面で設定できる |
| バックアップ | 自分で設定 | プランと設定で変わる |

サーバーが安くても、毎月の更新に2時間かかるなら、その時間も費用です。

## 3つの使い方

### WordPressなら

Lightsailには、WordPressが入った形があります。作った後に、次のことをします。

1. 固定IPを付ける
2. 自分のドメインをつなぐ
3. HTTPSにする
4. 自動スナップショットをオンにする
5. WordPress、テーマ、プラグインを更新する

記事を書くことだけに集中したいなら、普通のレンタルサーバーやWordPress.comも比べてください。

### Pythonのアプリなら

App Serviceなら、コードを置き、起動の設定をします。データベースは別に用意します。中のディスクだけに、大切なデータを置かないでください。

コンテナを使えるなら、Cloud Runも合います。だれも使わないときは0台にできるので、使う人が少ないアプリに向いています。

### 勉強なら

Compute Engineで、SSH、ユーザー、ファイアウォール、Nginxの設定を練習できます。外から入れるポートは、必要なものだけにします。SSHを世界中に開けないでください。

## 料金の失敗を防ぐ

- 最初の日に、予算の知らせを作る
- **Lightsailは、止めても料金が続く。** いらないなら、必要なデータを残してから消す
- Compute Engineは、止めてもディスクなどの料金が続く
- App Serviceは、アプリを止めても有料プランの料金が続く。プランも消す
- 使わない固定IP、ディスク、スナップショットを消す

予算の知らせは、料金を自動で止めるものではありません。

## 大きくなったら

App Serviceでは、使う台数を増やせます。Compute Engineでは、同じサーバーのグループを作れます。

Lightsailでは、スナップショットから大きい形を作れます。もっと細かい設定が必要になったら、EC2へ移すこともできます。

最初から大きな形にする必要はありません。CPU、メモリー、返事の時間を1か月見てから決めます。

## よくある質問

### 一番安いのはどれですか？

アメリカに置いてよい小さな勉強用なら、Compute Engineの無料枠です。日本の人に見せるWordPressなら、東京のLightsailが計算しやすいです。

### 日本の人向けなのに、アメリカに置いてもよいですか？

動きますが、返事が遅くなります。日本の人が毎日使うなら、東京か大阪を選びましょう。

### メモリー512MBで足りますか？

小さなプログラムなら動きます。WordPressとデータベースを一緒に動かすなら、1GB以上から試すほうが安全です。

## まとめ

- 決まった料金ならLightsail、細かく学ぶならCompute Engine
- OSの世話をしたくないならApp Service
- HTMLだけなら、サーバーはいらない
- 止めるだけでは料金が続くことがある

## 参考にした資料

- [AWS公式：Lightsailの料金](https://aws.amazon.com/lightsail/pricing/)
- [AWS公式：Lightsailの請求の質問](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-frequently-asked-questions-faq-billing-and-account-management.html)
- [Google Cloud公式：無料枠](https://docs.cloud.google.com/free/docs/free-cloud-features)
- [Google Cloud公式：Compute Engineの料金](https://cloud.google.com/products/compute/pricing/general-purpose)
- [Microsoft公式：App Serviceのプラン](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans)
- [Microsoft公式：App Serviceの料金](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
