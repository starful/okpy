---
category: cloud
cover: /static/images/covers/outposts-distributed-cloud.png
date: 2025-04-01
hatena_path: /entry/2025/04/01/092603
slug: クラウドソリューションの選択-aws-outposts-vs-gcp-anthos
summary: AWS Outpostsと、GoogleのAnthosから続くサービスを比べます。今の名前、使える機械、ネットが切れたときの動き、選び方を説明します。
title: AWS Outposts vs GCP Anthos｜今の名前と違い、選び方
description: AWS OutpostsとGCP Anthosの違いを今の名前で整理。Google Distributed Cloudの3つの形、GKE on AWSの終了日、ネットが切れたときの動き、必要な設備、選び方を公式資料で説明します。
seo_title: AWS Outposts vs GCP Anthos｜今の名前と違い、選び方
seo_description: AWS OutpostsとGCP Anthosの違いを今の名前で整理。Google Distributed Cloudの3つの形、GKE on AWSの終了日、ネットが切れたときの動き、必要な設備、選び方を公式資料で説明します。
---

AWS OutpostsとGoogleのAnthosは、会社の建物の中でもクラウドのように使うためのものです。

ただし、**Anthosという名前は、今はあまり使われていません。** 会社の中で動かすものは「Google Distributed Cloud」、多くのクラスターをまとめる機能はGKEに入っています。この記事では、今の名前で比べます。

## 結論

- **AWSの機械を会社に置き、EC2などを使いたい**：AWS Outposts
- **今ある自分のサーバーでKubernetesを動かしたい**：Google Distributed Cloudのソフトだけの形
- **外のネットに一切つながない**：Google Distributed Cloudのエアギャップ
- **特別な理由がない**：普通のクラウドを使う。会社に機械を置くより簡単

## Anthosは今どうなった？

| 前の名前 | 今 |
| :--- | :--- |
| Anthos clusters on bare metal | Google Distributed Cloud（ベアメタル用のソフト） |
| Anthos clusters on VMware | Google Distributed Cloud（VMware用のソフト） |
| クラスターをまとめる機能 | GKEのフリートなど |
| GKE on AWS | **2027年3月17日に終わる** |

GKE EnterpriseにあったConfig ManagementやPolicy Controllerなどは、今は普通のGKEに入り、追加料金なしで使えます。一部の機能は別の料金です。

GKE on AWSを使っているなら、終わる日までに、EKSなどへ移す計画が必要です。新しく始めるのはやめましょう。

## 違いの一覧

| 項目 | AWS Outposts | Google Distributed Cloud |
| :--- | :--- | :--- |
| 使う機械 | AWSの機械だけ | Googleの機械か、自分のサーバー |
| 主に動かすもの | EC2、EBS、ECS、EKSなど | Kubernetes、コンテナ、仮想マシン |
| 完全に切り離す | できない | エアギャップならできる |
| 機械の世話 | AWS | 形によってGoogleか自分 |

## Google Distributed Cloudの3つの形

| 形 | 機械 | 外とのつながり |
| :--- | :--- | :--- |
| コネクテッド | Googleの機械 | Google Cloudとつなぐ |
| エアギャップ | Googleが用意した機械 | つながない |
| ソフトだけ | 自分のサーバーやVMware | Google Cloudとつないで管理する |

今のサーバーを使い続けたいなら、「ソフトだけ」を調べます。OutpostsはAWSの機械だけなので、自分のサーバーは使えません。

## ネットが切れたらどうなる？

### AWS Outposts

Outpostsは、いつもAWSのリージョンとつながっていることを前提にしています。

切れても、動いているEC2とEBSは続き、会社の中から使えます。でも、新しく作る、止めるなどの操作は、つながるまで進まないことがあります。**長い間、ネットのない場所には向いていません。**

### Google Distributed Cloud コネクテッド

つながりが切れたとき、動いているものは最大7日続けられます。その間は、できない操作があります。切れている間に機械が再起動したときの設定も、先に決めておきます。

どちらも、買う前に「ネットを切る試験」をしましょう。

## 置く場所に必要なもの

Outpostsの新しいラックでは、次のものが必要です。

- 高さ42Uのラックを置く場所
- 小さい形でも10kVA以上の電気
- 速く、切れにくいネット
- AWSのEnterprise Support

小さい場所には、ラックではなく1Uか2UのOutpostsサーバーもあります。日本は、ラックを置ける国に入っています。

料金は、Outpostsが1年・3年・5年などの契約です。どちらも、機械、サポート、電気、場所、ネット、働く人の費用を足して比べてください。

## 選ぶ前の5つの質問

1. データを会社の外に出せない決まりは、本当にあるか
2. 何ミリ秒以内の返事が必要か
3. ネットが1日切れても動く必要があるか
4. 今のサーバーは、あと何年使えるか
5. Kubernetesを世話できる人がいるか

1と2の答えが「ない」なら、東京や大阪のリージョンで足りるかもしれません。まずそこから試します。

## 小さく始める手順

1. 動かしたいアプリを1つ選ぶ
2. 普通のクラウドで動かし、遅さを測る
3. 足りないことを書き出す
4. 会社に置く形の見積もりをとる
5. ネットを切る、機械を止める試験をする

## よくある質問

### Anthosの記事や資格の本は、もう使えませんか？

考え方は役に立ちます。でも、名前、コマンド、料金は変わっています。作業するときは、今の公式ページを見てください。

### AWSで、自分のサーバーにKubernetesを入れられますか？

EKS Anywhereがあります。AWSも、ネットがない場所ではOutpostsでなくEKS Anywhereなどを案内しています。

### Azureにも同じものはありますか？

Azure Localがあります。クラウドとつなぐ形と、つながない形があります。

## まとめ

- Anthosは、今はGoogle Distributed CloudとGKEの機能に分かれた
- OutpostsはAWSの機械を会社に置く
- GKE on AWSは2027年3月17日に終わる
- ネットが切れたときの動きと、全部の費用を先に確かめる

## 参考にした資料

- [AWS公式：Outpostsラックの質問](https://aws.amazon.com/outposts/rack/faqs/)
- [AWS公式：Outpostsとは](https://docs.aws.amazon.com/outposts/latest/userguide/what-is-outposts.html)
- [Google Cloud公式：Distributed Cloud](https://docs.cloud.google.com/distributed-cloud/docs)
- [Google Cloud公式：切れたときの動き](https://docs.cloud.google.com/distributed-cloud/connected/latest/docs/survivability)
- [Google Cloud公式：GKE on AWSの終了](https://docs.cloud.google.com/kubernetes-engine/multi-cloud/docs/aws/release-notes)
- [Google Cloud公式：GKEの料金と機能](https://cloud.google.com/kubernetes-engine/pricing)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
