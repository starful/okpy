---
category: cloud
cover: /static/images/covers/beanstalk-app-engine.png
date: 2025-02-10
hatena_path: /entry/2025/02/10/180645
slug: 比較分析-aws-elastic-beanstalk-vs-gcp-app-engine
summary: AWS Elastic Beanstalkは、Amazonが提供するPaaS（Platform as a Service） であり、Webアプリケーションやバックエンドサービスを迅速かつ簡単にデプロイ、管理できるマネージドサービスです。
title: 比較分析：AWS Elastic Beanstalk vs GCP App Engine
---

Elastic BeanstalkとApp Engineは、コードを渡すと、**サーバーの準備と公開をまとめてしてくれる**サービスです。

**Google Cloudで新しく作るなら、App EngineよりCloud Runを先に考えましょう。** Google自身が、新しい利用者にはCloud Runをすすめています。AWSで、普通のWebアプリをEC2で動かしたいなら、Elastic Beanstalkを選べます。

## 違いの一覧

| 項目 | Elastic Beanstalk | App Engine（スタンダード） |
| :--- | :--- | :--- |
| 動く場所 | 自分のEC2か、EKS | Googleが管理する場所 |
| 使わないとき0台 | 標準の使い方ではならない | できる |
| サーバーの設定 | 細かく変えられる | あまり変えられない |
| サービスの料金 | 無料。使ったEC2などにかかる | 動いた時間にかかる |
| 新しく作るなら | 選べる | Cloud Runがおすすめ |

## どれを選ぶ？

- **AWSで、サーバーの中も見たい**：Elastic Beanstalk
- **Googleで新しく作る**：Cloud Run
- **もうApp Engineで動いている**：すぐに移る必要はない。次に大きく直すときに考える
- **AWSで、使わないとき0にしたい**：Lambdaなどを考える

## Elastic Beanstalkの2つの使い方

| 使い方 | 動く場所 | 合う場面 |
| :--- | :--- | :--- |
| Standard | EC2 | 小さなアプリ。Windowsも使える |
| Cluster | EKS（Kubernetes） | 多くのアプリをまとめる |

最初の1つなら、Standardが分かりやすいです。ClusterはEKSの料金もかかるので、アプリが少ないと高くなることがあります。

Go、Java、.NET、Node.js、PHP、Python、Ruby、Dockerに対応しています。

### 料金で気を付けること

Beanstalkは無料ですが、作られるものに料金がかかります。

- EC2
- ロードバランサー
- 外向きのIPv4
- データベース
- ログ

試すだけなら、ロードバランサーのない「単一インスタンス」を選びます。使い終わったら環境を消してください。

**データベースは、Beanstalkの環境の中に作らない**ほうが安全です。環境を消すときに、一緒に消してしまうことがあります。RDSを別に作り、住所を環境変数で渡しましょう。

## App Engineの2つの使い方

| 項目 | スタンダード | フレキシブル |
| :--- | :--- | :--- |
| 起動 | 数秒 | 数分 |
| 使わないとき0台 | できる | できない（1台は必要） |
| 自分のコンテナ | 使えない | 使える |
| WebSocket | 使えない | 使える |

スタンダードの一番小さいF1は、1日に28時間分まで無料です。その後は1時間0.05ドルからです。地域で変わり、データベースや通信は別です。

フレキシブルは、使う人がいなくても1台分の料金がかかります。この使い方をしたいなら、Cloud Runと比べてください。

## Cloud Runがすすめられる理由

- 自分のコンテナを使える
- 使わないとき0にできる
- WebSocketやGPUも使える
- App Engineのスタンダードと、中の仕組みの多くが同じ

簡単なアプリなら、コードのあるフォルダから公開できます。

```sh
gcloud run deploy my-app --source . --region asia-northeast1
```

このコマンドは実際に公開し、料金がかかることがあります。だれが見られるかの質問が出たら、よく読んで答えてください。

## App Engineから移るとき

1. 使っているApp Engineだけの機能を書き出す（Cron、タスク、古いメモリーの保存など）
2. 環境変数と権限をまとめる
3. Cloud Runに、もう1つ同じアプリを出す
4. テストし、少しだけ通信を送る
5. 問題がなければ、住所を切り替える
6. しばらくしてから、古いバージョンを止める

App EngineのアプリはURLも変わります。自分のドメインを使っていると、切り替えが楽です。

## 言語のバージョンも確かめる

古い言語は、安全のための更新が止まります。App Engineの予定では、**Python 3.10のサポートは2026年10月4日に終わりました**。Python 3.11は2027年10月24日までです。

Beanstalkも、古いプラットフォームは使えなくなります。年に1回は、使っているバージョンを見ましょう。

## よくある質問

### App Engineはなくなりますか？

公式の移行の説明に、サービス全体の終わりの日は書かれていません。ただし、新しく作る人にはCloud Runがすすめられています。

### Beanstalkは古いですか？

今も更新されています。EKSを使うClusterも加わりました。ただし、アプリごとに小さく動かすなら、ECSやLambdaとも比べましょう。

### 初心者はどれがよいですか？

小さなWebアプリなら、Cloud Runが始めやすいです。サーバーの仕組みも学びたいなら、BeanstalkでEC2の動きを見られます。

## まとめ

- Googleで新しく作るならCloud Run
- AWSでEC2を細かく見たいならElastic Beanstalk
- 今のApp Engineは、急がず計画して移る
- 使わない環境は消し、言語のバージョンを確かめる

## 参考にした資料

- [AWS公式：Elastic Beanstalkとは](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/Welcome.html)
- [AWS公式：Elastic Beanstalkの料金](https://aws.amazon.com/elasticbeanstalk/pricing/)
- [Google Cloud公式：App EngineとCloud Runの比較](https://docs.cloud.google.com/appengine/migration-center/run/compare-gae-with-run)
- [Google Cloud公式：App Engineの2つの環境](https://docs.cloud.google.com/appengine/docs/the-appengine-environments)
- [Google Cloud公式：App Engineの料金](https://cloud.google.com/appengine/pricing)
- [Google Cloud公式：サポートの予定](https://docs.cloud.google.com/appengine/docs/standard/lifecycle/support-schedule)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
