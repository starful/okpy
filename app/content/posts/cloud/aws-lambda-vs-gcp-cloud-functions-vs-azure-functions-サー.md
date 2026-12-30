---
category: cloud
cover: /static/images/covers/aws-lambda-vs-cloud-run-functions.png
date: 2025-12-23
hatena_path: /entry/2025/12/23/093000
slug: aws-lambda-vs-gcp-cloud-functions-vs-azure-functions-サー
summary: AWS LambdaとGoogle CloudのCloud Run functions（旧Cloud Functions）を、料金の計算例、実行時間、同時実行で比較。Azure Functionsとコードの共有方法も紹介します。
title: AWS LambdaとCloud Run functionsの違い｜料金・制限・同時実行で比較（Azureも）
seo_title: AWS LambdaとCloud Run functionsの違い｜料金・制限・同時実行で比較（Azureも）
description: AWS LambdaとCloud Run functions（旧Cloud Functions）の違いを、料金の計算例、実行時間、同時実行で比較。Azure Functionsの選び方も解説します。
seo_description: AWS LambdaとCloud Run functions（旧Cloud Functions）の違いを、料金の計算例、実行時間、同時実行で比較。Azure Functionsの選び方も解説します。
---

AWS Lambda と Google Cloud の Cloud Run functions は、サーバーを用意せずにプログラムを動かすサービスです。Cloud Run functions は、**以前 Cloud Functions と呼ばれていたもの**です。どちらも、使った分だけ料金を払います。いちばん大きな違いは同時実行で、**Lambda は基本的に 1 つの環境で 1 件ずつ、Cloud Run functions は 1 つの環境で複数の件を同時に**処理できます。

料金と仕様は 2026 年 12 月に各社の公式ページで確認したものです。

## 結論：どれを選ぶか

- **S3 や DynamoDB など、AWS のサービスの動きに合わせて処理する**なら **Lambda**。
- **Google Cloud や Firebase を使っている**なら **Cloud Run functions**。
- **Web の API で、外部の返事を待つ時間が長い**なら、同時に処理できる Cloud Run functions が費用で有利になりやすくなります。
- **.NET や Microsoft のサービスが中心**なら **Azure Functions**。

## 基本の違い

| 項目 | AWS Lambda | Cloud Run functions |
| :--- | :--- | :--- |
| 最長の実行時間 | 30 分（Managed Instances の非同期などは 90 分） | HTTP は 60 分、イベントは 9 分 |
| メモリ | 128 MB〜10,240 MB | 最大 16 GiB |
| CPU | メモリに比例 | メモリと別に選べる |
| 1 つの環境での同時処理 | 基本は 1 件 | 最大 1,000 件 |
| 中のしくみ | Lambda 専用の環境 | Cloud Run のコンテナ |
| 起動を速くする方法 | プロビジョンド同時実行、SnapStart | 最小インスタンス |
| 毎月の無料枠 | 100 万回、40 万 GB 秒 | 200 万回、18 万 vCPU 秒、36 万 GiB 秒 |

Lambda の最長時間は、長い間 15 分でした。古い記事には 15 分と書かれていますが、**今の公式資料では、通常の関数は 30 分**です。EC2 の上で動かす Lambda Managed Instances なら、非同期の呼び出しと、SQS などのイベントソースからの呼び出し（Amazon MQ と DocumentDB を除く）は 90 分まで延ばせます。同期の呼び出しは、こちらも 30 分です。

Cloud Run functions の数字は、今の形のものです。以前からある第 1 世代は、実行時間が最長 9 分、同時処理は 1 件です。

## 料金の比較

1 か月に 1,000 万回、1 回 0.2 秒、メモリ 512 MB で動かした場合の目安です。無料枠を引いています。

| 構成 | 1 か月の目安 |
| :--- | :--- |
| Lambda（x86） | 約 11.8 ドル |
| Cloud Run functions、1 件ずつ処理（1 vCPU） | 約 48.5 ドル |
| Cloud Run functions、10 件ずつ同時に処理（1 vCPU） | 約 3.7 ドル |

同じ処理でも、同時に何件さばけるかで結果が逆になります。

- **外部の API やデータベースの返事を待つ処理**は、待っている間に別の件を進められるので、同時処理の効果が出ます。
- **画像の変換のように CPU を使い続ける処理**は、同時に入れても遅くなるだけです。

実際の請求には、API Gateway、ログ、データ転送の料金も加わります。小さな処理では、本体より**周りのサービスの料金のほうが高い**こともあります。

## コールドスタートとは

しばらく使われていないと、最初の 1 回だけ環境の準備に時間がかかります。これをコールドスタートと呼びます。

減らす方法は、次の順で試してください。

1. 使っていないライブラリを外し、プログラムを小さくする。
2. データベースへの接続などは、処理のたびではなく、最初に 1 回だけ作る。
3. メモリを増やす（Lambda では CPU も増えます）。
4. Java などは Lambda の SnapStart を使う。
5. それでも困るなら、プロビジョンド同時実行や最小インスタンスで、環境をいつも用意しておく。

5 番目は、使わない時間にも料金がかかります。社内の道具や夜間の処理なら、コールドスタートを気にしなくてよいことがほとんどです。

## 複数の関数でコードを共有する方法

同じ処理を何度も書かないために、共通の部品を分ける方法です。

| サービス | 主な方法 |
| :--- | :--- |
| Lambda | Lambda レイヤー、コンテナイメージ、社内パッケージ |
| Cloud Run functions | 社内パッケージ（Artifact Registry）、コンテナ |
| Azure Functions | 1 つの Function App にまとめる、社内パッケージ |

**Lambda レイヤー**は、共通のライブラリを別に置き、複数の関数から使うしくみです。1 つの関数につき 5 つまで使えます。便利ですが、手元で動かしにくく、どの関数がどのバージョンを使っているか分かりにくくなります。

迷ったら、普通のライブラリとして社内パッケージにする方法をおすすめします。どのクラウドでも同じやり方で使えて、テストもしやすいからです。

## 向いていない使い方

- **ずっと動き続ける処理**：一日中使うなら、コンテナや仮想マシンのほうが安くなります。
- **上限を超える長い処理**：Step Functions や Workflows で分けるか、Cloud Run jobs、AWS Batch を使います。
- **データベースへの接続が多い処理**：環境が増えるたびに接続も増えます。RDS Proxy などで接続をまとめるか、同時に動く数に上限をつけてください。

## 作る前に決めておくこと

1. **失敗したらどうするか**：何回やり直し、それでもだめなときにどこへ残すかを決めます。
2. **二重に動いても大丈夫か**：同じイベントが 2 回届くことがあります。
3. **同時に動く数の上限**：間違いで無限に呼び出すと、料金が急に増えます。
4. **権限**：関数ごとに、必要な権限だけをつけます。

## Azure Functions の特徴

新しく作るなら、**Flex Consumption プラン**が基本です。使った分だけの料金で、最大 1,000 の環境まで自動で増えます。以前の Consumption プランは、公式資料で「レガシー」とされています。

データベースやキューとのつなぎを設定だけで書ける「バインディング」と、長い手順を書ける「Durable Functions」が特徴です。Visual Studio と .NET を使うチームには、最も扱いやすい選択です。

## よくある質問

### Cloud Functions はなくなったのですか

なくなっていません。名前が Cloud Run functions に変わり、Cloud Run の上で動くようになりました。第 1 世代も残っていますが、新しく作るなら Cloud Run functions を選びます。

### Cloud Run と Cloud Run functions はどう使い分けますか

関数を 1 つ書くだけなら Cloud Run functions、自分のコンテナや Web アプリ全体を動かすなら Cloud Run です。動く場所は同じなので、あとから移るのも難しくありません。

### Lambda で Web アプリを動かせますか

動かせます。Node.js の Web アプリをそのまま動かす Lambda Web Functions も加わりました。ほかの言語の Web アプリなら、コンテナを動かす ECS（Fargate）とも比べてください。

## まとめ

**使っているクラウドのものを選ぶ**のが基本です。費用を比べるときは、呼び出しの回数だけでなく、**1 つの環境で何件を同時に処理できるか**を入れて計算してください。

## 参考にした公式資料

- [AWS Lambda の料金](https://aws.amazon.com/lambda/pricing/)
- [AWS Lambda の上限](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)
- [AWS Lambda の概要](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
- [Cloud Run functions の世代の比較](https://docs.cloud.google.com/run/docs/functions/comparison)
- [Cloud Run の料金](https://cloud.google.com/run/pricing)
- [Cloud Run の同時実行](https://docs.cloud.google.com/run/docs/about-concurrency)
- [Azure Functions のプランの比較](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale)
