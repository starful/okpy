---
category: cloud
cover: /static/images/covers/aws-gcp-load-balancer.png
date: 2025-02-28
hatena_path: /entry/2025/02/28/163054
slug: クラウド負荷分散の選択肢-aws-elb-vs-gcp-cloud-load-balancing
summary: AWSとGoogle Cloudのロードバランサーを比べます。種類の選び方、1つのIPで世界に出す方法、料金の計算例、設定の注意を説明します。
title: AWS ELB vs GCP Cloud Load Balancing｜違い・種類・料金と選び方
description: AWS ELBとGoogle Cloud Load Balancingの違いを公式資料で比較。ALBとNLBの選び方、世界で1つのIPを使う方法、同じ条件の料金計算、ヘルスチェックやHTTPSの注意まで説明します。
seo_title: AWS ELB vs GCP Cloud Load Balancing｜違い・種類・料金と選び方
seo_description: AWS ELBとGoogle Cloud Load Balancingの違いを公式資料で比較。ALBとNLBの選び方、世界で1つのIPを使う方法、同じ条件の料金計算、ヘルスチェックやHTTPSの注意まで説明します。
---

ロードバランサーは、来た通信を**何台かのサーバーに分ける**ものです。1台が止まっても、ほかのサーバーで続けられます。

AWSとGoogle Cloud（GCP）の大きな違いは、**1つのIPで世界中のリージョンに分けられるか**です。Googleは1つのサービスでできます。AWSのELBはリージョンごとなので、別のサービスを足します。

## 違いの一覧

| 項目 | AWS | Google Cloud |
| :--- | :--- | :--- |
| Webサイト用 | ALB | Application Load Balancer |
| TCP・UDP用 | NLB | Network Load Balancer |
| 使える広さ | 1つのリージョン | 世界全体か、1つのリージョン |
| 世界で1つのIP | Global Acceleratorを足す | 世界全体用で使える |
| 攻撃を防ぐ | AWS WAF | Cloud Armor |

## どれを選ぶ？

- **普通のWebサイトやAPI**：Application Load Balancer
- **ゲームなどのUDP**：Network Load Balancer
- **日本の人だけが使う**：1つのリージョン用で十分
- **世界中の人が使う**：Googleの世界全体用か、AWSのELBとCloudFront・Global Accelerator

もうAWSを使っているなら、ロードバランサーのためだけにGoogleへ移る必要はありません。

## AWSの4つの種類

| 種類 | 使う場面 |
| :--- | :--- |
| ALB | Web、API。住所や名前で行き先を分ける |
| NLB | TCP、UDP、TLS、QUIC。決まったIPが必要 |
| Gateway Load Balancer | 会社のセキュリティ機器を通す |
| Classic Load Balancer | 古い種類。新しく作らない |

Classicは前の世代です。AWSも、今の種類へ移るようにすすめています。

## Googleは2つに分けて考える

最初に、**Web用のApplication**か、**TCP・UDP用のNetwork**かを選びます。次に、使う広さを選びます。

- **世界全体用**：近い場所で受け取り、動いているリージョンへ送る
- **リージョン用**：1つのリージョンの中だけで動く
- **内部用**：外から見えない、社内のサービスで使う

名前に「classic」と付くものは古い種類です。新しく作るときは、付いていないほうを選びます。

## 料金の計算例

アメリカのリージョンで、Web用を1つ、1か月（730時間）使う計算です。通した返事のデータは730GBとします。

| 項目 | AWS ALB | Google 世界全体用 |
| :--- | :--- | :--- |
| 置いておく料金 | 0.0225ドル × 730 = 16.43ドル | 0.025ドル × 730 = 18.25ドル |
| 使った量 | 0.008ドル × 730 = 5.84ドル | 0.008ドル × 730 = 5.84ドル |
| 合計 | 約22.27ドル | 約24.09ドル |

AWSの使った量は「LCU」で数えます。新しい接続、同時の接続、データ、ルールの4つのうち、一番多いもので決まります。この例は、データが一番多く、1時間に1LCUを使う場合です。

**外に出るデータの料金は入っていません。** 実際には、こちらのほうが高くなることがあります。外向きのIPv4、WAF、サーバーも別です。東京では、ALBは1時間0.0243ドルです。

## Googleで料金を見るときの注意

転送ルールは、5つまで同じ料金です。1つでも5つでも、1時間0.025ドルです。小さなサービスを1つだけ動かすなら、Cloud Runの住所をそのまま使い、ロードバランサーを置かない方法もあります。

## 失敗しやすい設定

### ヘルスチェック

ヘルスチェックは、サーバーが動いているかを調べる機能です。

- `/health` のような軽いページを作る
- ログインが必要なページを使わない
- データベースが少し遅いだけで、全部のサーバーが「故障」にならないようにする
- ファイアウォールで、ヘルスチェックの通信を許す

### サーバーを1台だけにしない

別々のゾーンに2台以上置きます。1台だけでは、ロードバランサーがあっても、止まったときに行き先がありません。

### 止める前に待つ

サーバーを入れかえるときは、動いている通信が終わるまで待つ設定を使います。AWSでは「登録解除の遅延」、Googleでは「コネクションドレイン」です。

### HTTPSにする

証明書はロードバランサーに付けられます。AWSはACM、GoogleはGoogle管理の証明書を使うと、更新を自動にできます。HTTPで来た人は、HTTPSに送ります。

## よくある質問

### ALBのIPは決まっていますか？

いいえ、変わることがあります。DNSの名前を使ってください。決まったIPが必要なら、NLBかGlobal Acceleratorを使います。

### CDNとの違いは？

CDNは、画像などを近い場所に保存して早く返します。ロードバランサーは、サーバーへ通信を分けます。一緒に使えます。

### オートスケーリングも付いていますか？

ロードバランサーは通信を分けるだけです。サーバーを増やすには、AWSではAuto Scaling、Googleではマネージドインスタンスグループを別に設定します。

## まとめ

- WebならApplication、UDPならNetwork
- 1つのIPで世界に出すなら、Googleは設定が少ない
- 置いておく料金に、使った量と外に出るデータを足す
- ヘルスチェックと2台以上のサーバーを忘れない

## 参考にした資料

- [AWS公式：ELBの機能](https://aws.amazon.com/elasticloadbalancing/features/)
- [AWS公式：ELBの料金](https://aws.amazon.com/elasticloadbalancing/pricing/)
- [AWS公式：Classic Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/classic/introduction.html)
- [Google Cloud公式：ロードバランサーの概要](https://docs.cloud.google.com/load-balancing/docs/load-balancing-overview)
- [Google Cloud公式：選び方](https://docs.cloud.google.com/load-balancing/docs/choosing-load-balancer)
- [Google Cloud公式：料金](https://cloud.google.com/load-balancing/pricing)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
