---
category: cloud
cover: /static/images/covers/aws-direct-connect-vs-cloud-interconnect.png
date: 2025-03-05
hatena_path: /entry/2025/03/05/140722
slug: ネットワーク接続の革新-aws-direct-connect-vs-gcp-cloud-interconnec
summary: AWS Direct ConnectとGoogle Cloud Interconnectを、接続料金、転送料、帯域、SLAの条件、暗号化で比較。VPNで足りるケースも紹介します。
title: AWS Direct ConnectとCloud Interconnectの違い｜料金・帯域・SLAを比較
description: AWS Direct ConnectとCloud Interconnectの違いを、料金の計算例、帯域、SLAの条件、暗号化で比較。VPNで足りるケースも解説します。
seo_title: AWS Direct ConnectとCloud Interconnectの違い｜料金・帯域・SLAを比較
seo_description: AWS Direct ConnectとCloud Interconnectの違いを、料金の計算例、帯域、SLAの条件、暗号化で比較。VPNで足りるケースも解説します。
---

AWS Direct Connect と Google Cloud Interconnect は、会社のネットワークとクラウドを、インターネットを通らない回線でつなぐサービスです。どちらを使うかは、ほとんどの場合**つなぐ先のクラウド**で決まります。比べる意味があるのは、費用、回線の太さ、止まりにくい構成の条件、暗号化の 4 点です。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どう選ぶか

- **AWS につなぐ**なら **Direct Connect**、**Google Cloud につなぐ**なら **Cloud Interconnect**。
- **1 Gbps までの細い回線**で足りるなら、どちらもパートナー経由の接続が向いています。
- **通信量が少ない、すぐに始めたい**なら、専用線の前に **VPN** を試します。
- **AWS と Google Cloud の両方をつなぐ**なら、クラウド同士を直接つなぐ **Cross-Cloud Interconnect** も候補です。

## 基本の違い

| 項目 | AWS Direct Connect | Google Cloud Interconnect |
| :--- | :--- | :--- |
| 自分で物理回線を引く | 専用接続：1、10、100、400 Gbps | Dedicated：10、100、400 Gbps の回線を束ねる |
| パートナー経由 | ホスト接続：50 Mbps〜25 Gbps | Partner：50 Mbps〜50 Gbps |
| クラウド側の接続単位 | 仮想インターフェイス（VIF） | VLAN アタッチメント |
| 複数リージョンへの接続 | Direct Connect ゲートウェイ | VPC のグローバルルーティング |
| 暗号化の初期設定 | なし | なし |
| 最も高い SLA | 99.99%（冗長構成のとき） | 99.99%（冗長構成のとき） |

帯域は、契約した太さが上限です。負荷に合わせて自動で太くなるわけではないので、増やすときは回線や接続を追加します。

## 料金の比較

どちらも「接続している時間」と「クラウドから外へ出すデータ量」の 2 つでかかります。クラウドへ入れるデータの転送料は、Direct Connect では無料です。

### 接続の料金

| 回線 | Direct Connect（日本） | Cloud Interconnect |
| :--- | :--- | :--- |
| 1 Gbps（専用） | $0.285 / 時 | なし（パートナー経由を使う） |
| 10 Gbps（専用） | $2.142 / 時 | $2.328 / 時 |
| 100 Gbps（専用） | $22.50 / 時 | $23.28 / 時 |
| 400 Gbps（専用） | $85.00 / 時 | $85.00 / 時 |

Cloud Interconnect は、これに VLAN アタッチメントの料金が加わります。10 Gbps までなら 1 つ 1 時間 0.10 ドルです。

### 出ていくデータの料金

日本の接続拠点から、東京リージョンのデータを受け取る場合の目安です。

- **Direct Connect**：1 GB あたり 0.041 ドル
- **Cloud Interconnect**：1 GiB あたり 0.042 ドル（アジアの多くの地域）

AWS の東京リージョンからインターネットへ出すと、最初の 10 TB は 1 GB あたり 0.114 ドルです。専用線の単価は半分以下なので、**毎月たくさん出すほど回線の料金を取り戻しやすく**なります。

### 例：10 Gbps を 1 本、毎月 10 TB 出す場合

| 内訳 | Direct Connect | Cloud Interconnect |
| :--- | :--- | :--- |
| 接続（730 時間） | 約 1,564 ドル | 約 1,699 ドル |
| VLAN アタッチメント | なし | 約 73 ドル |
| 転送（10 TB） | 約 420 ドル | 約 430 ドル |
| 合計 | 約 1,984 ドル | 約 2,202 ドル |

これは 1 本だけの計算です。本番で冗長にすると、接続の料金は本数の分だけ増えます。さらに、**通信会社の回線、データセンターの構内配線、ルーター**の費用が別にかかり、こちらのほうが高くなることもあります。見積もりは必ず両方を合わせて比べてください。

## 専用接続とパートナー経由の違い

**専用接続（Dedicated）** は、クラウドの接続拠点に自分のルーターを置き、物理的につなぐ方法です。10 Gbps 以上を安定して使う会社に向いています。拠点に機器を置けることが条件になります。

**パートナー経由**は、通信会社がすでに持っている回線の一部を借りる方法です。細い帯域から始められ、拠点に機器を置く必要もありません。日本の会社が最初に使うなら、多くの場合はこちらが現実的です。

どちらも申し込んですぐには使えません。物理回線の工事や通信会社との契約があるので、移行の予定から逆算して早めに動いてください。

## 止まりにくい構成にするには

99.99% の SLA は、1 本つないだだけでは適用されません。

- **Direct Connect**：複数の拠点に冗長な接続を置く構成が条件です。AWS の Resiliency Toolkit で、最大の回復性、高い回復性、開発とテスト用の構成を選んで作れます。
- **Cloud Interconnect**：Dedicated で重要な本番に使うなら、2 つの都市圏に 2 本ずつ、合わせて 4 本以上が基本です。同じ都市圏の 2 本は、別のエッジ可用性ドメインに分けます。

費用を抑えるなら、主回線を専用線、予備を VPN にする方法もあります。切り替わったときに帯域が足りるかを、実際に切り替えて確かめておいてください。

## 専用線でも暗号化は別に必要

「専用線だから安全」と思われがちですが、**どちらも初期設定では通信を暗号化しません**。インターネットを通らないことと、暗号化されていることは別の話です。

- **MACsec**：対応する専用接続で、回線の区間を暗号化します。Direct Connect ではホスト接続には使えません。
- **IPsec VPN を重ねる**：専用線の上に VPN を通します。Google Cloud では HA VPN over Cloud Interconnect として用意されています。
- **アプリ側の TLS**：区間に関係なく、通信そのものを守ります。まずここを徹底するのが基本です。

## VPN で足りるケース

次のうち 2 つ以上に当てはまるなら、まず VPN で始めることをおすすめします。

- 通信量が毎月数百 GB くらいまで
- 多少の遅延の揺れがあっても業務が止まらない
- つなぐ拠点が 1 か所だけ
- 今月中に使い始めたい

VPN で実際の通信量と遅延を測ってから専用線の太さを決めると、払いすぎを防げます。

## Azure も候補に入るなら

Azure の専用線接続は **ExpressRoute** です。接続プロバイダー経由のほか、ExpressRoute Direct では 10、100、400 Gbps を 2 本 1 組で直接つなげます。ExpressRoute Global Reach を使うと、自社の拠点同士を Microsoft の回線経由でつなげます。

Microsoft 365 を速くするために ExpressRoute を入れたいという相談がありますが、Microsoft は、Microsoft 365 をインターネット経由で使う前提で設計していて、ExpressRoute は特定の場合にだけ勧めています。先に Microsoft の資料を確認してください。

## よくある質問

### 専用線にすると必ず速くなりますか

遅延のばらつきは減りやすくなりますが、距離による遅延は変わりません。遠いリージョンにつなぐなら、近いリージョンへ移すほうが効果は大きくなります。

### Direct Connect で Google Cloud にもつなげますか

Direct Connect は AWS につなぐためのサービスです。両方を使うなら、同じデータセンターからそれぞれの回線を引くか、Google の Cross-Cloud Interconnect で AWS と直接つなぎます。

## まとめ

回線の料金も転送料も、両社に大きな差はありません。**つなぐ先のクラウドで選び、太さは VPN で測ってから決め、本番は冗長構成と暗号化まで含めて見積もる**のが、失敗しにくい進め方です。

## 参考にした公式資料

- [AWS Direct Connect の料金](https://aws.amazon.com/directconnect/pricing/)
- [AWS Direct Connect の SLA](https://aws.amazon.com/directconnect/sla/)
- [AWS Direct Connect の暗号化](https://docs.aws.amazon.com/directconnect/latest/UserGuide/encryption-in-transit.html)
- [Cloud Interconnect の概要](https://docs.cloud.google.com/network-connectivity/docs/interconnect/concepts/overview)
- [Cloud Interconnect の料金](https://cloud.google.com/network-connectivity/interconnect/pricing)
- [Azure ExpressRoute の概要](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-introduction)
