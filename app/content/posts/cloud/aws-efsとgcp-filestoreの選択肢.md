---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250214135052.png
date: 2025-02-14
hatena_path: /entry/2025/02/14/135109
slug: aws-efsとgcp-filestoreの選択肢
summary: AWS EFSとGoogle Cloud Filestoreを、課金のしくみ、容量の決め方、性能、可用性で比較。共有ファイルストレージが本当に必要かの見分け方も紹介します。
title: AWS EFSとGoogle Cloud Filestoreの違い｜料金・容量・性能で比較
seo_title: AWS EFSとGoogle Cloud Filestoreの違い｜料金・容量・性能で比較
description: AWS EFSとFilestoreの違いを、料金の計算例、容量、性能、可用性で比較。使った分だけ払うか、先に容量を決めるかが選び方の分かれ目です。
seo_description: AWS EFSとFilestoreの違いを、料金の計算例、容量、性能、可用性で比較。使った分だけ払うか、先に容量を決めるかが選び方の分かれ目です。
---

AWS EFS と Google Cloud の Filestore は、複数のサーバーから同じファイルを読み書きできる共有ストレージです。どちらも NFS という方式でつなぎます。いちばん大きな違いは料金のしくみで、**EFS は使った分だけ、Filestore は先に確保した容量の分だけ**払います。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どちらを選ぶか

- **EC2、ECS、EKS、Lambda から使う**なら **EFS**。
- **Compute Engine や GKE から使う**なら **Filestore**。
- **データの量が読めない、普段は少ししか使わない**なら、使った分だけ払う EFS のしくみが合います。
- **必要な容量と性能が決まっていて、一日中使う**なら、先に確保する Filestore のしくみで費用を予測しやすくなります。

クラウドをまたいでつなぐと、遅延と転送料が大きくなります。まずサーバーのあるほうを選んでください。

## 基本の違い

| 項目 | AWS EFS | Google Cloud Filestore |
| :--- | :--- | :--- |
| 料金の数え方 | 保存した量と読み書きした量 | 確保した容量（使っていなくてもかかる） |
| 容量 | 自動で増減 | 100 GiB から。自分で増減する |
| 接続方式 | NFSv4.0、NFSv4.1 | NFSv3。ゾーンとリージョンの階層は NFSv4.1 も可 |
| 性能の決め方 | 初期設定は自動で伸縮（Elastic） | 容量と、設定した IOPS で決まる |
| 1 つのゾーンだけに置く | One Zone | ゾーン |
| 複数のゾーンに置く | リージョン（推奨） | リージョン |
| SLA | リージョン 99.99%、One Zone 99.9% | リージョン 99.99%、ゾーン 99.9% |
| 自動で安い層へ移す | あり | なし |
| Windows の EC2 から | 対象外 | — |

## 料金の比較

1 TB を保存したときの、1 か月の目安です。米国リージョン（AWS は US East、Google Cloud は Iowa）の単価で計算しています。

| 使い方 | 1 か月の目安 |
| :--- | :--- |
| EFS リージョン、すべて Standard | 約 300 ドル＋読み書きの料金 |
| EFS リージョン、8 割を低頻度アクセスへ | 約 73 ドル＋読み書きと移動の料金 |
| EFS One Zone、すべて Standard | 約 160 ドル＋読み書きの料金 |
| Filestore ゾーン、1 TiB を確保 | 約 256 ドル |
| Filestore リージョン、1 TiB を確保 | 約 461 ドル |

Filestore の金額は、カスタムパフォーマンスを使わない場合です。東京リージョンの EFS Standard は 1 GB あたり月 0.36 ドルで、米国の 0.30 ドルより高くなります。

### EFS で見落としやすい費用

EFS の初期設定では、読み書きした量にも料金がかかります。US East では、読み取りが 1 GB あたり 0.03 ドル、書き込みが 0.06 ドルです。**保存量が少なくても、毎日大量に読み書きすると高くなります**。

毎月 1 TB を保存して 10 TB を読むと、保存の約 300 ドルに、読み取りの約 300 ドルが加わります。

### Filestore で見落としやすい費用

Filestore は、確保した容量に料金がかかります。1 TiB を確保して 100 GiB しか使っていなくても、1 TiB 分の請求です。使わない検証環境は消すか、小さくしておいてください。基本の階層（Basic）は、増やすことはできても減らせません。

## 使わないファイルを安くする方法

EFS には、しばらく読まれていないファイルを安い層へ自動で移すライフサイクル管理があります。推奨の設定では、30 日読まれないと低頻度アクセス、90 日読まれないとアーカイブに移ります。

- 128 KiB より小さいファイルも、低頻度アクセスとアーカイブでは 128 KiB として計算されます。
- アーカイブは最低 90 日分の料金がかかります。
- 移すときと読むときにも料金がかかります。

Filestore には同じ機能がありません。古いファイルは Cloud Storage へ移す手順を自分で用意します。

## 性能の違い

**EFS** の初期設定の Elastic スループットは、アクセスに応じて自動で性能が変わります。リージョンのファイルシステムの読み取りの遅延は約 1 ミリ秒、書き込みは約 2.7 ミリ秒からです。小さなファイルを何万個も順番に開く処理では、この遅延が積み重なって遅く感じます。

**Filestore** は、容量に応じて性能が決まります。ゾーンとリージョンの階層では、カスタムパフォーマンスを使うと、容量とは別に IOPS を決められます。小さい容量で高い IOPS が必要な場合に便利です。

どちらも、処理を並列にしたほうが性能を引き出しやすくなります。導入の前に、実際のファイルの大きさと数で試してください。

## コンテナで使うとき

- **EKS、ECS**：EFS を使うと、別のゾーンにある Pod やタスクからも同じファイルを読めます。
- **GKE**：Filestore の CSI ドライバーで、複数の Pod から同時に書き込めるボリュームを作れます。小さなボリュームをたくさん使うなら、1 つのインスタンスを分けて使うマルチシェアもあります。

データベースのファイルを共有ストレージに置くのは避けてください。1 台のサーバーだけが使うなら、EBS や Persistent Disk のほうが速く、費用も抑えられます。

## 本当に共有ストレージが必要か

選ぶ前に、次の表で確かめてみてください。

| やりたいこと | 向いているもの |
| :--- | :--- |
| 画像や動画を保存して配信する | S3、Cloud Storage |
| 1 台のサーバーのディスクを増やす | EBS、Persistent Disk |
| 複数のサーバーで同じファイルを編集する | EFS、Filestore |
| Windows の共有フォルダを移す | FSx for Windows File Server、Azure Files |

オブジェクトストレージで済むなら、保存の単価は 10 分の 1 ほどになります。アプリを直せるなら、先に S3 や Cloud Storage を検討する価値があります。

## Azure も候補に入るなら

**Azure Files** は、NFS に加えて、Windows の共有フォルダで使われる SMB に対応しています。社内の Windows のファイルサーバーを移したいなら、EFS や Filestore より Azure Files が向いています。AWS で同じことをするなら、EFS ではなく FSx for Windows File Server を選びます。

## よくある質問

### 会社のサーバーからも使えますか

どちらも、VPN や専用線で VPC とつなげば使えます。ただし距離の分だけ遅くなるので、日常のファイル共有より、データの移行や連携に向いています。

### 途中でゾーンからリージョンへ変えられますか

どちらも、新しいファイルシステムを作ってデータを移すのが確実です。止められないシステムは、最初からリージョンで作ってください。

## まとめ

**量が読めないなら EFS、量と性能が決まっているなら Filestore** のしくみが合います。ただし、実際にはサーバーのあるクラウドで決まることがほとんどです。費用は保存量だけでなく、EFS なら読み書きの量、Filestore なら使っていない容量を必ず確認してください。

## 参考にした公式資料

- [Amazon EFS の料金](https://aws.amazon.com/efs/pricing/)
- [Amazon EFS の性能](https://docs.aws.amazon.com/efs/latest/ug/performance.html)
- [Amazon EFS のライフサイクル管理](https://docs.aws.amazon.com/efs/latest/ug/lifecycle-management-efs.html)
- [Filestore の料金](https://cloud.google.com/filestore/pricing)
- [Filestore のサービス階層](https://docs.cloud.google.com/filestore/docs/service-tiers)
- [Azure Files の概要](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-introduction)
