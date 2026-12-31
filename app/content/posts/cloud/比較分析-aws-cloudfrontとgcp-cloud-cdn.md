---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250227172533.png
date: 2025-02-27
hatena_path: /entry/2025/02/27/172628
slug: 比較分析-aws-cloudfrontとgcp-cloud-cdn
summary: AWS CloudFrontとGoogle Cloud CDNを、料金の例、速さの測り方、安全、設定のしやすさで比べます。Global Acceleratorとの違いも説明します。
title: AWS CloudFront vs GCP Cloud CDN徹底比較【2026年版】料金・速度で選ぶ
description: CloudFrontとCloud CDNの違いを、公式の料金と機能で比較。月500GBの料金例、速さの測り方、WAF、キャッシュの消し方、AWS Global Acceleratorとの使い分けまで説明します。
seo_title: AWS CloudFront vs GCP Cloud CDN徹底比較【2026年版】料金・速度で選ぶ
seo_description: CloudFrontとCloud CDNの違いを、公式の料金と機能で比較。月500GBの料金例、速さの測り方、WAF、キャッシュの消し方、AWS Global Acceleratorとの使い分けまで説明します。
---

**サイトのサーバーがAWSにあるならCloudFront、Google Cloudのロードバランサをすでに使っているならCloud CDN**から考えるのが簡単です。

小さなサイトで毎月の料金を決めておきたい場合は、定額プランのあるCloudFrontが分かりやすいです。どちらが速いかは、見る人の場所とサイトの設定で変わるので、自分のサイトで測って決めましょう。

## CloudFrontとCloud CDNの違い

CDNは、画像やページのコピーを利用者の近くに置き、早く届ける仕組みです。

| 項目 | CloudFront | Cloud CDN |
| :--- | :--- | :--- |
| 使い始め方 | 単体で使える | 外部アプリケーション ロードバランサが必要 |
| 料金 | 定額か、使った分 | 使った分 |
| 攻撃を防ぐ機能 | AWS WAF、AWS Shield | Cloud Armor |
| 近くの場所で動かす処理 | CloudFront Functions、Lambda@Edge | Service Extensions |
| 元のサーバー | AWSの外でもよい | Google Cloudの外でもよい |

## 料金の違い

### CloudFront：定額プランと、使った分の2つ

定額プランは、サイトの設定（ディストリビューション）1つごとの料金です。

| プラン | 月の料金 | 月の目安 |
| :--- | :--- | :--- |
| Free | 0ドル | 100万回、100GB |
| Pro | 15ドル | 1,000万回、50TB |
| Business | 200ドル | 1億2,500万回、50TB |
| Premium | 1,000ドル | 5億回、50TB |

目安を超えても、追加の料金はかかりません。ただし、大きく超える月が続くと、届け方が調整されて遅くなる可能性があります。使えない機能もあるので、細かい設定が必要なら、使った分だけ払う方法を選びます。

### Cloud CDN：使った分を足す

主に次の料金がかかります。

- 利用者へ送ったデータ
- キャッシュを調べた回数
- 元のサーバーからキャッシュへ入れたデータ
- ロードバランサの料金

### 例：日本で月500GiB、500万回の場合

Cloud CDNの公式料金で計算した例です。

| 内容 | 計算 | 月の料金 |
| :--- | :--- | :--- |
| 送ったデータ | 500 × 0.09ドル | 45ドル |
| キャッシュの確認 | 500万回 ÷ 1万 × 0.0075ドル | 3.75ドル |
| キャッシュへ入れる | 25GiB × 0.02ドル | 0.5ドル |
| ロードバランサの基本 | 730時間 × 0.025ドル | 18.25ドル |
| 合計 |  | 約67.5ドル |

ロードバランサのデータ処理料、元のサーバーの料金、税金は入っていません。すべてアジアの中で送り、元のデータの5%をキャッシュへ入れると考えました。

同じ量なら、CloudFrontのPro（15ドル）の目安に入ります。ただし、Google Cloudですでにロードバランサを使っていれば、その基本料金は新しく増えません。**今の構成を入れて比べることが大切です。**

## 速さはどう比べる？

「世界の拠点の数」だけでは、自分のサイトの速さは分かりません。次の順で測りましょう。

1. 同じ画像やページを、2つのCDNに置く
2. 利用者が多い場所から、同じ時間に測る
3. 1回目と2回目以降を分けて記録する
4. 何回も測り、真ん中の値と遅いときの値を見る

ターミナルでは、次のように測れます。

```bash
curl -s -o /dev/null -w '最初の応答: %{time_starttransfer}秒 / 全体: %{time_total}秒\n' https://example.com/image.jpg
```

`https://example.com/image.jpg` は、自分の画像のURLに変えてください。

キャッシュから返った割合も見ます。割合が低いと、CDNを変えても速くなりません。まず `Cache-Control` を正しく設定しましょう。

## キャッシュの消し方

新しい画像にしたのに古い画像が出るときは、キャッシュを消します。

- **CloudFront**：使った分だけ払う方法では、毎月1,000個のパスまで無料です。超えると料金がかかります
- **Cloud CDN**：1つのプロジェクトで、1分に500回まで頼めます。1回は約10秒で反映されます

毎回消すより、`logo-v2.png` のように名前を変えるほうが簡単で確実です。

## 安全のために確認すること

- ログインした人だけのページを、間違ってキャッシュしない
- 元のサーバーへ直接入れないようにする
- WAFのルールは、最初は記録だけにして、正しい利用者を止めないか見る
- 料金の知らせを設定する

CloudFrontの定額プランには、AWS WAFとDDoS対策が含まれます。使えるルールの数はプランで違います。Cloud Armorの料金は、Cloud CDNとは別です。

## AWS Global Acceleratorとの違い

AWS Global Acceleratorも世界中のAWSの拠点を使いますが、**CDNではなく、コピーを置きません**。利用者の通信を近くの拠点で受け取り、AWSのネットワークを通してサーバーへ運びます。

| やりたいこと | 合うサービス |
| :--- | :--- |
| 画像、動画、ページを早く届ける | CloudFront、Cloud CDN |
| ゲームなど、HTTPではない通信（TCP、UDP） | Global Accelerator |
| 変わらないIPアドレスが必要 | Global Accelerator |
| 別の地域のサーバーへすぐに切り替えたい | Global Accelerator |

Global Acceleratorは、動いている間は1時間0.025ドルです。1か月を730時間とすると、約18.25ドルになります。これに、運んだデータの料金と、普通のデータ転送料が加わります。使わなくても、消すまで基本料金がかかります。

Google Cloudでは、世界で1つのIPアドレスを使えるグローバルの外部ロードバランサが近い役割をします。Cloud CDNは、そのロードバランサにキャッシュの機能を足すものです。

## どちらを選ぶ？

### CloudFrontが合う場合

- サーバーや画像がAWSにある
- 毎月の料金を決めておきたい
- CDNだけを始めたい
- URLの書き換えなど、小さな処理を近くの場所で動かしたい

### Cloud CDNが合う場合

- Google Cloudの外部アプリケーション ロードバランサを使っている
- 画像がCloud Storageにある
- 管理する場所をGoogle Cloudにまとめたい

[AWSとGoogle Cloudのロードバランサの違い](/blog/クラウド負荷分散の選択肢-aws-elb-vs-gcp-cloud-load-balancing)も、一緒に確認しましょう。

## よくある質問

### AWSのサーバーでCloud CDNを使えますか？

使えます。Google Cloudの外にあるサーバーも、元のサーバーにできます。ただし、AWSから外へ送る料金がかかり、管理する場所も2つになります。

### 動画の配信にも使えますか？

どちらも使えます。Google Cloudには、大きな動画の配信に向いたMedia CDNもあります。

### 小さなブログにも必要ですか？

利用者が近くに集まり、今も十分に速いなら、急ぐ必要はありません。先に画像を小さくすると、効果が大きいことがあります。

### 途中で変えられますか？

変えられます。両方を用意して確かめ、DNSの向き先を変えます。すぐ戻せるように、前の設定をしばらく残しましょう。

## まとめ

**AWS中心か、定額で始めたいならCloudFront。Google Cloudのロードバランサを使っているならCloud CDN。** HTTPではない通信や固定のIPアドレスが必要なら、Global Acceleratorを考えます。

まず、1か月のデータ量とリクエスト数を調べ、同じ条件で料金と速さを比べましょう。

## 参考にした資料

- [CloudFrontの料金（英語）](https://aws.amazon.com/cloudfront/pricing/)
- [CloudFrontの定額プラン（英語）](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html)
- [Cloud CDNの料金（英語）](https://cloud.google.com/cdn/pricing)
- [Cloud CDNの説明（英語）](https://docs.cloud.google.com/cdn/docs/overview)
- [Cloud Load Balancingの料金（英語）](https://cloud.google.com/load-balancing/pricing)
- [AWS Global Acceleratorのよくある質問（英語）](https://aws.amazon.com/global-accelerator/faqs/)
- [AWS Global Acceleratorの料金（英語）](https://aws.amazon.com/global-accelerator/pricing/)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
