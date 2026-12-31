---
category: cloud
cover: /static/images/covers/cloud-vpn-comparison.png
date: 2026-01-19
hatena_path: /entry/2026/01/19/090000
slug: aws-site-to-site-vpn-vs-gcp-cloud-vpn-vs-azure-vpn-gate
summary: 会社とクラウドをつなぐVPNを、AWS・Google Cloud・Azureで比べます。料金の計算、1本の速さ、止まりにくい作り方を説明します。
title: AWS・Google Cloud・Azure VPNの比較｜料金・速さ・選び方
seo_title: AWS・Google Cloud・Azure VPNの比較｜料金・速さ・選び方
description: AWS Site-to-Site VPN、Google Cloud VPN、Azure VPN Gatewayを公式資料で比較。1か月の料金計算、トンネルの速さ、99.99%の条件、古い種類の終了、つながらないときの調べ方まで説明します。
seo_description: AWS Site-to-Site VPN、Google Cloud VPN、Azure VPN Gatewayを公式資料で比較。1か月の料金計算、トンネルの速さ、99.99%の条件、古い種類の終了、つながらないときの調べ方まで説明します。
---

会社のネットワークとクラウドを、インターネットの中で暗号化してつなぐのがVPNです。

**使っているクラウドのVPNを選べば大丈夫です。** VPNだけのために、クラウドを変える必要はありません。大切なのは、2本でつなぎ、1本が切れても動くようにすることです。

## 違いの一覧

| クラウド | 使うもの | 速さの目安 |
| :--- | :--- | :--- |
| AWS | Site-to-Site VPN | 1本で最大1.25Gbps。5Gbpsの種類もある |
| Google Cloud | HA VPN | 1本で1〜3Gbpsくらい |
| Azure | VPN Gateway（名前に `AZ` が付くもの） | 種類により650Mbps〜10Gbps |

これは一番よいときの数字です。小さなデータが多いと、もっと遅くなります。会社の機械やインターネットの線が遅ければ、その速さまでしか出ません。

## 料金の計算例

アメリカのリージョンで、1か所と1か月（730時間）つなぐ計算です。

| クラウド | 計算 | 合計 |
| :--- | :--- | :--- |
| AWS | 接続1つ × 0.05ドル × 730 | 36.5ドル |
| Google Cloud | トンネル2本 × 0.05ドル × 730 | 73ドル |
| Azure `VpnGw1AZ` | 0.21ドル × 730 | 153.3ドル |

AWSは、1つの接続に2本のトンネルが入っています。Azureは本体の料金だけで、接続の料金は入れていません。

**外に出るデータの料金は、どれも別です。** AWSの公式の例では、5TBを送ると、VPN本体より通信の料金のほうがずっと高くなっています。送る量を先に調べましょう。

## 新しく作るときに選ばないもの

### Google CloudのClassic VPN

Classic VPNでは、2025年8月1日から、BGPを使う新しいトンネルを作れません。新しく作るならHA VPNを選びます。

### Azureの `AZ` が付かない種類

`VpnGw1` から `VpnGw5` のうち、`AZ` が付かないものは、2025年11月1日から新しく作れません。前から使っている人も、`AZ` が付く種類へ移る必要があります。

## 止まりにくくする

- トンネルを2本とも使える状態にする
- 会社の機械も、できれば2台にする
- インターネットの会社も分ける
- 道順はBGPで自動に切り替える
- 1本を止めて、本当に切り替わるか試す

GoogleのHA VPNは、決められた形で作ると99.99%の約束があります。相手がAWSなら、4本のトンネルが必要です。1本だけでは、この条件になりません。

## つなぐ前に決めること

1. 会社とクラウドのIPの範囲。**同じ範囲があると、うまくつながらない**
2. 会社の機械が、IKEv2とBGPを使えるか
3. 通す必要があるIPとポート
4. 1日に送るデータの量
5. 切れたとき、だれが調べるか

共有の鍵は、長くて予想できないものにします。メールやチャットで送らず、パスワード管理の道具を使います。

## つながらないとき

次の順番で調べると、早く見つかります。

| 見る所 | よくある原因 |
| :--- | :--- |
| 1. トンネルの状態 | 鍵、IKEの版、外のIPが違う |
| 2. 道順 | BGPの番号が違う、道が伝わっていない |
| 3. ファイアウォール | どちらかで通信を止めている |
| 4. 返事の道 | 行きと帰りで違う道を通る |

小さい通信はできるのに、大きなファイルだけ止まるなら、MTUかMSSの設定を疑います。VPNでは暗号の情報が付くので、1回に送れる大きさが小さくなります。

## VPNと専用の線

| 場合 | 合うもの |
| :--- | :--- |
| 早く、安く始めたい | VPN |
| いつも同じ速さが必要 | Direct Connect、Cloud Interconnect、ExpressRoute |
| 専用の線が切れたときの予備 | VPN |

専用の線は、申し込みから使えるまで時間がかかります。先にVPNで始め、足りなくなったら変える方法もあります。

## よくある質問

### 社員が家から使うVPNと同じですか？

違います。この記事のVPNは、会社とクラウドのネットワークどうしをつなぎます。社員1人ずつなら、クライアントVPNや、アプリごとに守る方法を使います。

### AWSとGoogle Cloudもつなげますか？

つなげます。IPの範囲を分け、両方で外に出るデータの料金を計算してください。

### 2本使えば、速さも2倍ですか？

形によっては増えます。AWSではTransit Gatewayなどを使います。1つの大きな通信は、1本の速さまでしか出ないことがあります。

## まとめ

- 使っているクラウドのVPNを選ぶ
- 2本でつなぎ、切り替えを試す
- Classic VPNと、Azureの `AZ` なしは新しく選ばない
- 本体の料金に、外に出るデータの料金を足す

## 参考にした資料

- [AWS公式：VPNの料金](https://aws.amazon.com/vpn/pricing/)
- [AWS公式：Site-to-Site VPNの上限](https://docs.aws.amazon.com/vpn/latest/s2svpn/vpn-limits.html)
- [Google Cloud公式：Cloud VPN](https://docs.cloud.google.com/network-connectivity/docs/vpn/concepts/overview)
- [Google Cloud公式：Classic VPNの変更](https://docs.cloud.google.com/network-connectivity/docs/vpn/deprecations/classic-vpn-deprecation)
- [Microsoft公式：VPN Gatewayの種類](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus)
- [Microsoft公式：古い種類からの移行](https://learn.microsoft.com/en-us/azure/vpn-gateway/gateway-sku-consolidation)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
