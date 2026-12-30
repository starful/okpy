---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250213152457.png
date: 2025-02-13
hatena_path: /entry/2025/02/13/152534
slug: 高性能なaws-ebsとgcp-persistent-diskの違い
summary: AWS EBSとGoogle CloudのPersistent Disk、Hyperdiskを、種類、最大性能、料金、可用性で比較。gp3とHyperdisk Balancedの計算例と、選び方の順番も紹介します。
title: AWS EBSとGoogle CloudのPersistent Disk・Hyperdiskの違い｜料金と性能で比較
seo_title: AWS EBSとGoogle CloudのPersistent Disk・Hyperdiskの違い｜料金と性能で比較
description: AWS EBSとPersistent Disk・Hyperdiskの違いを、種類の対応表、500GBの料金例、可用性で比較。迷ったときの選び方も解説します。
seo_description: AWS EBSとPersistent Disk・Hyperdiskの違いを、種類の対応表、500GBの料金例、可用性で比較。迷ったときの選び方も解説します。
---

AWS の EBS と、Google Cloud の Persistent Disk・Hyperdisk は、仮想マシンにつなぐディスクです。EC2 には EBS、Compute Engine には Persistent Disk か Hyperdisk を使うので、クラウドが決まればサービスも決まります。実際に迷うのは、**そのクラウドの中でどの種類を選ぶか**です。この記事では、2 つのクラウドの種類を対応させながら、料金と性能の決め方を説明します。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：迷ったらこの種類から

- **AWS**：まず **gp3**。ほとんどの用途に合います。
- **Google Cloud**：まず **Hyperdisk Balanced**。使いたいマシンが対応していなければ **Balanced Persistent Disk**。
- **とても速いデータベース**：AWS は **io2**、Google Cloud は **Hyperdisk Extreme**。
- **大きなファイルを順番に読む処理**：AWS は **st1**、Google Cloud は **Hyperdisk Throughput**。

最初から高性能なものを選ぶ必要はありません。どちらのクラウドも、あとから性能を上げられます。

## 種類の対応表

| 用途 | AWS EBS | Google Cloud |
| :--- | :--- | :--- |
| 普段使い | gp3 | Hyperdisk Balanced、Balanced PD |
| 高い IOPS | io2 | Hyperdisk Extreme |
| 大きなデータの順次処理 | st1 | Hyperdisk Throughput |
| 安く置いておく | sc1 | Standard PD |
| 機械学習のデータを多くの VM で読む | — | Hyperdisk ML |
| 使った容量だけ払う | gp3a、io2a | —（容量をまとめ買いするプールあり） |
| 2 つのゾーンに複製 | gp3、io2 のマルチ AZ | Regional PD、Hyperdisk Balanced High Availability |

IOPS は 1 秒間に読み書きできる回数、スループットは 1 秒間に運べるデータの量です。データベースは IOPS、ログや動画の処理はスループットが大切になります。

## 最大性能の比較

| 種類 | 最大 IOPS | 最大スループット | 最大容量 |
| :--- | :--- | :--- | :--- |
| gp3 | 80,000 | 2,000 MiB/s | 64 TiB |
| io2 | 256,000 | 4,000 MiB/s | 64 TiB |
| Hyperdisk Balanced | 160,000 | 2,400 MiB/s | 64 TiB |
| Hyperdisk Extreme | 350,000 | 5,000 MiB/s | 64 TiB |

この数字は、ディスク 1 本の上限です。**仮想マシンの側にも上限がある**ので、小さなマシンに速いディスクをつけても、その性能は出ません。ディスクより先に、マシンの上限を確認してください。

## 料金の比較

500 GB を 1 か月使ったときの目安です。AWS は US East、Google Cloud は Iowa の単価で計算しています。

| 種類 | 容量だけ | 10,000 IOPS、500 MB/s に上げた場合 |
| :--- | :--- | :--- |
| gp3 | 約 40 ドル | 約 90 ドル |
| Hyperdisk Balanced | 約 40 ドル | 約 89 ドル |
| Balanced PD | 約 50 ドル | 容量で性能が決まる |
| SSD PD | 約 85 ドル | 容量で性能が決まる |
| io2 | 約 63 ドル＋IOPS の料金 | 約 713 ドル |

gp3 と Hyperdisk Balanced は、しくみも料金もよく似ています。どちらも 3,000 IOPS までは追加料金がかかりません。スループットは、gp3 が 125 MB/s、Hyperdisk Balanced が 140 MB/s まで含まれます。

io2 は、設定した IOPS に高い料金がかかります。同じ 10,000 IOPS なら gp3 のほうがずっと安いので、**遅延の安定と 99.999% の耐久性が必要な場合**に選んでください。

### 見落としやすい費用

- **確保した容量に払う**：500 GB のうち 50 GB しか使っていなくても、500 GB 分の料金です。AWS の gp3a と io2a は、保存した分だけ払う新しい種類です。
- **止めたマシンのディスク**：仮想マシンを止めても、ディスクの料金は続きます。
- **つながっていないディスク**：マシンを消したあとに残ったディスクを、月に 1 回確認しましょう。
- **スナップショット**：古いものが増え続けないように、消す期間を決めます。

## 性能の決まり方の違い

**gp3 と Hyperdisk** は、容量と性能を別々に決められます。容量は 100 GB のままで、IOPS だけを上げることができます。

**Persistent Disk** は、容量が大きいほど速くなります。小さいディスクで高い性能が必要なときは、使わない容量まで買うことになります。新しく作るなら、Hyperdisk が使えるかを先に確認してください。

古い **gp2** も、容量で性能が決まる種類です。今も gp2 を使っているなら、gp3 への変更を検討してみてください。マシンを止めずに変更できます。

## 可用性の違い

ふつうのディスクは、1 つのゾーンの中にあります。そのゾーンが止まると、ディスクも使えなくなります。

- **Google Cloud**：Regional Persistent Disk と Hyperdisk Balanced High Availability は、2 つのゾーンに同時に書き込みます。
- **AWS**：gp3 と io2 を、2 つの AZ にまたがる**マルチ AZ ボリューム**として作れます。以前の記事には「EBS は 1 つの AZ だけ」と書かれていることがありますが、今は選べます。

どちらも、離れたゾーンへの書き込みを待つので、書き込みの遅延が増えます。料金も高くなります。RDS や Cloud SQL を使うなら、ゾーンをまたぐ複製はデータベースの側で用意されるので、ディスクで行う必要はありません。

## 選ぶ順番

1. **今の使い方を測る**：CloudWatch や Cloud Monitoring で、IOPS とスループットのピークを見ます。
2. **gp3 か Hyperdisk Balanced の初期設定で始める**。
3. **マシンの上限を確認する**：ディスクより先にマシンが限界になることがあります。
4. **足りないほうだけを上げる**：IOPS とスループットのどちらが不足しているかを見ます。
5. **それでも足りなければ** io2 か Hyperdisk Extreme を試します。

## 作ったあとに気をつけること

EBS も Persistent Disk も、**大きくすることはできますが、小さくすることはできません**。小さくしたいときは、新しいディスクを作ってデータを写します。最初から大きく作りすぎないほうが安全です。

ディスクを大きくしたあとは、OS の側でもファイルシステムを広げる作業が必要です。忘れると、料金だけが増えて容量は変わりません。

## Azure も候補に入るなら

Azure の **Premium SSD v2** は、gp3 や Hyperdisk Balanced と同じように、容量と性能を別々に決められます。もっと速いものが必要なら **Ultra Disk** があります。種類によって、使えるリージョンやマシンに制限があるので、先に対応表を確認してください。

## よくある質問

### 複数のサーバーから同じディスクを使えますか

io2 のマルチアタッチや Hyperdisk Balanced で、複数のマシンにつなげられます。ただし、普通のファイルシステムで同時に書き込むとデータが壊れます。ファイルを共有したいだけなら、EFS や Filestore を使ってください。

### スナップショットがあればバックアップは十分ですか

ディスクが壊れたときには役立ちます。アカウントの乗っ取りや操作ミスにも備えるなら、別のアカウントやプロジェクトにも写しておきます。戻せるかどうかを、実際に試しておくことも大切です。

## まとめ

**AWS なら gp3、Google Cloud なら Hyperdisk Balanced** から始め、測った結果を見て足りないところだけを上げてください。2 つの料金はほぼ同じなので、ディスクの値段でクラウドを選ぶ必要はありません。

## 参考にした公式資料

- [Amazon EBS のボリュームの種類](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)
- [Amazon EBS の料金](https://aws.amazon.com/ebs/pricing/)
- [Google Cloud Hyperdisk の概要](https://docs.cloud.google.com/compute/docs/disks/hyperdisks)
- [Persistent Disk の概要](https://docs.cloud.google.com/compute/docs/disks/persistent-disks)
- [Google Cloud のディスクの料金](https://cloud.google.com/compute/disks-image-pricing)
- [Azure のディスクの種類](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types)
