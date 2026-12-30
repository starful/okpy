---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20261223085135.jpg
date: 2025-02-07
hatena_path: /entry/2025/02/07/185924
slug: マルチクラウド対応と総合スコア-aws-eks-vs-gcp-gke
summary: AWS EKSとGoogle Kubernetes Engine（GKE）を、クラスター料金、ノード管理、アップグレードとサポート期間、権限管理で比較。Azure AKSを選ぶ場面も紹介します。
title: AWS EKSとGKEの違い｜料金・ノード管理・アップグレードで比較（AKSも）
seo_title: AWS EKSとGKEの違い｜料金・ノード管理・アップグレードで比較
description: AWS EKSとGKEの違いを、クラスター料金、ノード管理、アップグレード、権限で比較。延長サポートの追加料金など、見落としやすい費用も解説します。
seo_description: AWS EKSとGKEの違いを、クラスター料金、ノード管理、アップグレード、権限で比較。延長サポートの追加料金など、見落としやすい費用も解説します。
---

EKS と GKE は、どちらも Kubernetes の管理部分（コントロールプレーン）をクラウド側に任せるサービスです。クラスターの基本料金は同じで、差が出るのは**ノードをどこまで任せるか**、**アップグレードをどう進めるか**、**周りのサービスとどうつなぐか**です。この記事では EKS と GKE を中心に比べ、最後に Azure の AKS も取り上げます。

料金と仕様は 2026 年 12 月に各社の公式ページで確認したものです。

## 結論：どれを選ぶか

- **AWS のサービス（RDS、S3、IAM など）を中心に使っている**なら **EKS**。
- **ノードの管理をできるだけなくしたい、小さく始めたい**なら **GKE の Autopilot**。
- **Microsoft Entra ID や Windows コンテナを使っている**なら **AKS**。
- **動かすコンテナが数個だけ**なら、Kubernetes の前に ECS や Cloud Run を検討してください。運用がずっと軽くなります。

どれも標準の Kubernetes なので、アプリの設定ファイルは大部分をそのまま使い回せます。選ぶ基準は、Kubernetes の機能より周りのサービスです。

## 基本の違い

| 項目 | AWS EKS | Google GKE |
| :--- | :--- | :--- |
| クラスター料金 | 1 時間 $0.10 | 1 時間 $0.10 |
| 無料の枠 | なし | 月 $74.40 分（ゾーンまたは Autopilot の 1 クラスター相当） |
| ノードを任せる方法 | EKS Auto Mode、Fargate | Autopilot |
| サポート期間 | 通常 14 か月、延長でさらに 12 か月（1 時間 $0.60） | チャンネルで決まる。Extended の延長期間は追加料金 |
| Pod への権限 | EKS Pod Identity、IRSA | Workload Identity Federation for GKE |
| 自社のサーバーとの併用 | EKS Hybrid Nodes など | フリート機能など |

## 料金の比較

### クラスターの基本料金

EKS も GKE も 1 クラスター 1 時間 0.10 ドルで、1 か月（730 時間）では約 73 ドルです。GKE は請求先アカウントごとに月 74.40 ドルの無料枠があるので、ゾーンの Standard クラスターか Autopilot クラスター 1 つなら、基本料金は実質かかりません。リージョンの Standard クラスターにはこの枠を使えません。

「Autopilot はクラスター料金が無料」という説明を見かけますが、Autopilot にも同じ基本料金がかかります。無料枠で相殺されるのは 1 つ目までです。

### 見落としやすい延長サポート

EKS で古いバージョンを使い続けると、通常のサポートが終わった日から 1 時間 0.60 ドルに上がります。1 か月で約 438 ドル、通常の 6 倍です。AWS CLI や API で作ったクラスターは、指定しないと延長サポートが有効になります。アップグレードの予定を先に決めておいてください。

### ノードの料金

- **EKS**：EC2 の料金がかかります。Auto Mode を使うと、EC2 の料金に管理料金が加わります。
- **GKE Standard**：Compute Engine の料金がかかります。
- **GKE Autopilot**：汎用の Pod は、Pod が要求した CPU、メモリ、一時ストレージの分だけ、秒単位でかかります。ノードの空きに払う必要はありませんが、**要求値を大きく書きすぎると、その分もそのまま請求**されます。

## ノードの管理をどこまで任せるか

### GKE Autopilot

Google が、ほとんどの本番用途に勧めているモードです。Pod の設定を見て、GKE がノードを用意し、増減と更新も行います。特権コンテナなど、一部の設定には制限があります。ノードを細かく触りたいときは Standard を選びます。

### EKS Auto Mode

EKS で Autopilot に近い役割を持つのが Auto Mode です。Karpenter の仕組みでノードを増減し、ロードバランサー、ストレージ、ネットワークの部品もまとめて管理します。ノードは最長 21 日で新しいものに入れ替わり、SSH では入れません。

Auto Mode を使わない場合は、マネージドノードグループか、自分で入れた Karpenter を使います。「EKS はノードの管理が大変」という評価は、この使い方を指していることが多く、今は Auto Mode も含めて比べる必要があります。

## アップグレードの違い

| | AWS EKS | Google GKE |
| :--- | :--- | :--- |
| 基本の考え方 | 自分で時期を決めて上げる | チャンネルに登録し、自動で上がる |
| 選べる速さ | 提供中のバージョンから選ぶ | Rapid、Regular（初期設定）、Stable、Extended |
| 新しい版が出る早さ | 1.37 は公開から約 1 か月後 | Rapid は公開から 1〜2 週間 |
| 時期の調整 | サポートが終わる前に上げる | メンテナンスの時間帯や除外期間を設定する |
| 戻せるか | 7 日以内なら 1 つ前へ戻せる（条件あり） | 手順を公式資料で確認する |

GKE の自動アップグレードは、完全には止められません。止められない時期があるサービスでは、メンテナンスの除外期間を先に設定します。EKS は自分の都合で決められますが、放っておくと延長サポートの料金がかかり、最後は自動で上がります。

どちらでも、上げる前に**廃止された API を使っていないか**と、**Pod が同時に止まりすぎない設定（PodDisruptionBudget）**を確認してください。

## 権限とネットワーク

**権限**は、Pod ごとにクラウドの権限を割り当てます。EKS では、設定が簡単な EKS Pod Identity が使えます。以前からの IRSA も使えますが、クラスターごとに OIDC プロバイダーの設定が必要です。GKE では Workload Identity Federation for GKE が推奨です。どちらも、鍵のファイルを Pod に置かずに済みます。

**ネットワーク**で注意したいのは IP アドレスの数です。EKS の標準の構成では、Pod に VPC の IP アドレスを割り当てます。小さいサブネットで始めると、Pod を増やしたときに足りなくなるので、最初に余裕を持たせてください。

## 用途別の選び方

- **AWS に本番のデータベースがある**：EKS。まず Auto Mode で始め、足りない設定があればノードグループを足します。
- **専任の担当者がいない小さなチーム**：GKE の Autopilot。無料枠で検証環境も作りやすくなります。
- **BigQuery や TPU を使う機械学習**：GKE。
- **検証用のクラスターをたくさん作る**：基本料金のかからない AKS の Free。ただし SLA はなく、10 ノード未満の小さな環境向けです。
- **データセンターのサーバーも一緒に管理したい**：EKS Hybrid Nodes のほか、GKE や Azure Arc も含めて、対応する環境と料金を比べます。

## Azure の AKS も候補に入るなら

AKS は料金プランが 3 つに分かれています。

- **Free**：基本料金はかかりませんが、SLA がありません。10 ノード未満の検証向けです。
- **Standard**：SLA がつく、本番向けのプランです。
- **Premium**：SLA に加えて、同じバージョンを 24 か月使える長期サポートがつきます。

ノードを任せる方法としては AKS Automatic があります。Microsoft Entra ID で社員の権限を管理している会社や、Windows コンテナを動かす会社では、最初に比べたいサービスです。

## よくある質問

### EKS から GKE へ移行できますか

Deployment や Service の設定は、ほぼそのまま使えます。作り直しになるのは、Ingress とロードバランサー、ストレージクラス、権限、監視の部分です。

### 複数のクラウドで Kubernetes を使うべきですか

必要な理由がはっきりしているときだけにしてください。権限、ネットワーク、監視、アップグレードをクラウドの数だけ運用することになります。「将来移れるように」という理由なら、1 つのクラウドで標準の機能を中心に使うだけでも備えになります。

### 個人の学習にはどれがいいですか

手元のパソコンで動く kind や minikube で十分です。クラウドで試すなら、無料枠のある GKE か AKS の Free が始めやすく、終わったらクラスターを消すのを忘れないでください。

## まとめ

基本料金は EKS も GKE も同じです。**AWS のサービスとつなぐなら EKS、運用を軽くしたいなら GKE の Autopilot、Microsoft の環境なら AKS** が出発点になります。決める前に、アップグレードを誰がいつ行うかまで考えておくと、延長サポートの料金や急な更新で困りません。

## 参考にした公式資料

- [Amazon EKS の料金](https://aws.amazon.com/eks/pricing/)
- [Amazon EKS の Kubernetes バージョン](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html)
- [EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)
- [GKE の料金](https://cloud.google.com/kubernetes-engine/pricing)
- [GKE の Autopilot と Standard](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/choose-cluster-mode)
- [GKE のリリースチャンネル](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/release-channels)
- [AKS の料金プラン](https://learn.microsoft.com/en-us/azure/aks/free-standard-pricing-tiers)
