---
category: cloud
cover: /static/images/covers/cloud-waf.png
date: 2026-02-23
hatena_path: /entry/2026/02/23/090000_1
slug: aws-waf-vs-gcp-cloud-armor-vs-azure-waf-クラウド時代のウェブ防壁-wa
summary: AWS WAF、Google Cloud Armor、Azure WAFを、守れる場所、料金の例、始め方で比べます。間違って正しい利用者を止めないための手順も説明します。
title: AWS WAF vs GCP Cloud Armor vs Azure WAF｜Web防壁の最適な選び方ガイド
description: AWS WAF、GCP Cloud Armor、Azure WAFを技術・コスト・統合性から徹底比較。セキュリティ要件に最適なWeb防壁の選び方を完全ガイド。
seo_title: AWS WAF vs GCP Cloud Armor vs Azure WAF｜Web防壁の最適な選び方ガイド
seo_description: AWS WAF、GCP Cloud Armor、Azure WAFを技術・コスト・統合性から徹底比較。セキュリティ要件に最適なWeb防壁の選び方を完全ガイド。
---

WAFは、**サイトのサーバーがあるクラウドのものを選ぶのが基本**です。AWSならAWS WAF、Google CloudならCloud Armor、AzureならAzure WAFから考えましょう。

3つとも、SQLインジェクションなどのよくある攻撃を止める基本の機能を持っています。違いが大きいのは、**どこに付けられるか**と**料金の決まり方**です。

## WAFとは？

WAFは、Webサイトに来た通信の中身を見て、危ないものを止める仕組みです。

- **止められるもの**：SQLインジェクション、悪いスクリプト、短い時間に多すぎるアクセスなど
- **止められないもの**：弱いパスワード、間違った権限の設定、アプリの考え方の間違いなど

WAFを入れても、アプリの更新や安全な作り方は必要です。

## 3つの違い

| サービス | 主に付けられる場所 |
| :--- | :--- |
| AWS WAF | CloudFront、ALB、API Gateway（REST API）、AppSync、Cognitoなど |
| Cloud Armor | Google Cloudの外部ロードバランサなど |
| Azure WAF | Front Door、Application Gateway |

どのサービスも、自分で作るルールと、クラウド会社が用意したルールを使えます。用意されたルールには、よくある攻撃の形が入っています。

Azure Front Doorでは、**Standardで使えるのは自分で作るルールだけ**です。用意されたルールも使うにはPremiumが必要です。

## 料金の違い

### 1か月1,000万リクエストの例

ポリシー1つ、自分で作ったルール5つの場合です。

| 内容 | AWS WAF | Cloud Armor Standard |
| :--- | :--- | :--- |
| ポリシー | 5ドル | 約5ドル |
| ルール5つ | 5ドル | 約5ドル |
| 1,000万リクエスト | 6ドル | 7.5ドル |
| 合計 | 16ドル | 約17.5ドル |

Cloud Armorは、世界向けのポリシーの料金です。1つの地域だけのポリシーでは、100万リクエスト0.60ドルになります。ロードバランサ、ログ、データ転送、税金は入っていません。

この条件では、大きな差はありません。料金だけで別のクラウドに変える必要はないでしょう。

### Azure WAFは、付ける場所で決まる

Azure Front Door Premiumは、基本料金が月330ドルです。これに、リクエストとデータの料金が加わります。Application Gatewayに付ける場合は、使う時間と処理の量で決まります。

小さなサイトでは差が大きくなるので、[Azureの料金ページ](https://azure.microsoft.com/en-us/pricing/details/frontdoor/)で自分の地域を選んで確認してください。

### 追加料金に注意

- **AWS WAF**：ボット対策などの特別なルールは、別に料金がかかります
- **Cloud Armor**：ボット対策はreCAPTCHAの料金になります。上位のEnterpriseでは、月の基本料金とデータの料金がかかります
- **CloudFrontの定額プラン**：AWS WAFも含まれます。使えるルールの数はプランで違います

## 正しい利用者を止めない始め方

最初からすべて止めると、お客様の注文や問い合わせまで止めることがあります。

1. サイトの大切な動き（ログイン、検索、注文など）を書き出す
2. 用意されたルールを、**記録だけ**の設定で入れる
3. 1から2週間、ログを見る
4. 正しい通信が当たったルールだけ、例外を作る
5. 問題の少ないルールから、止める設定に変える
6. 変えた後に、大切な動きをもう一度試す

記録だけの設定は、サービスごとに名前が違います。

| サービス | 記録だけの設定 |
| :--- | :--- |
| AWS WAF | Count |
| Cloud Armor | プレビュー モード |
| Azure WAF | 検出モード |

期間は目安です。月末だけ使う機能があるなら、その日も含めて確認しましょう。

## 最初に入れるルール

- クラウド会社が用意した、基本の攻撃を防ぐルール
- 同じIPアドレスからの多すぎるアクセスを制限するルール
- 管理画面へのアクセスを、決まった場所だけに許すルール

国で止めるルールは、海外にいるお客様や、海外から動く監視サービスも止めることがあります。必要な理由があるときだけ使いましょう。

## 見落としやすいこと

### 元のサーバーに直接入れる

WAFの後ろのサーバーに、別の住所から直接入れると、WAFを通りません。サーバー側で、CDNやロードバランサからの通信だけを許します。

### ログに個人情報が入る

URLや入力内容に、名前やトークンが入ることがあります。残す項目と期間を決め、見られる人を少なくします。

### 誰も見ていない

止めた数が急に増えたとき、知らせが届くようにします。ルールを直す担当者も決めましょう。

## どれを選ぶ？

- **CloudFrontやALBを使っている**：AWS WAF
- **Google Cloudの外部ロードバランサを使っている**：Cloud Armor
- **Front DoorやApplication Gatewayを使っている**：Azure WAF
- **いくつものクラウドを使っている**：入口を1つのCDNにまとめ、そこでWAFを使う方法も考える

CDNから考えたい場合は、[CloudFrontとCloud CDNの比較](/blog/比較分析-aws-cloudfrontとgcp-cloud-cdn)も見てください。

## よくある質問

### 小さなサイトにもWAFは必要ですか？

ログイン、支払い、個人情報があるなら、考える価値があります。文章だけの静的なサイトなら、まずソフトの更新と強いログインを優先しましょう。

### DDoS攻撃も止められますか？

多すぎるWebアクセスを減らす助けになります。ネットワークをいっぱいにする大きな攻撃には、AWS Shieldなど、別の対策も関係します。

### WAFを入れると遅くなりますか？

通信の中身を調べるので、少し時間が増える可能性があります。入れる前と後に、同じページで時間を測りましょう。

### 用意されたルールだけで十分ですか？

始めるには良い方法です。しかし、自分のアプリだけの問題は分かりません。脆弱性の検査や更新も続けてください。

## まとめ

**今使っているロードバランサやCDNに付けられるWAFを選び、最初は記録だけで始めましょう。** 料金は、ルールの数とリクエスト数を入れて計算します。

最初の一歩は、自分のサイトの入口がどこか（CDN、ロードバランサ、API）を書き出すことです。

## 参考にした資料

- [AWS WAFの料金（英語）](https://aws.amazon.com/waf/pricing/)
- [AWS WAFを付けられる場所（英語）](https://docs.aws.amazon.com/waf/latest/developerguide/how-aws-waf-works-resources.html)
- [Cloud Armorの料金（英語）](https://cloud.google.com/armor/pricing)
- [Cloud Armorの説明（英語）](https://docs.cloud.google.com/armor/docs/cloud-armor-overview)
- [Front DoorのAzure WAF（英語）](https://learn.microsoft.com/en-us/azure/web-application-firewall/afds/afds-overview)
- [Azure Front Doorの料金（英語）](https://azure.microsoft.com/en-us/pricing/details/frontdoor/)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
