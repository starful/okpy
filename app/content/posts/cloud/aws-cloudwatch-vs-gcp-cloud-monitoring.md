---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320142347.png
date: 2025-03-21
hatena_path: /entry/2025/03/21/142630
slug: aws-cloudwatch-vs-gcp-cloud-monitoring
summary: AWS CloudWatchとGoogle Cloud Monitoringを、料金と無料枠、メトリクスの保存期間、ログ、アラートで比較。監視で最初に決めることと、費用を抑えるコツも紹介します。
title: AWS CloudWatchとGoogle Cloud Monitoringの違い｜料金・ログ・アラートで比較
description: AWS CloudWatchとCloud Monitoringの違いを、無料枠、ログ料金の計算例、保存期間、アラートで比較。監視で最初に決めることも解説します。
seo_title: AWS CloudWatchとCloud Monitoringの違い｜料金・ログ・アラートで比較
seo_description: AWS CloudWatchとCloud Monitoringの違いを、無料枠、ログ料金の計算例、保存期間、アラートで比較。監視で最初に決めることも解説します。
---

AWS CloudWatch と Google Cloud Monitoring は、クラウドで動くシステムの状態を集めて、異常を知らせるサービスです。どちらも自社のクラウドのサービスとは設定なしでつながるので、**動かしているクラウドのものを使うのが基本**です。比べる意味があるのは、ログの料金、データを残せる期間、複数の環境をまとめて見る方法の 3 点です。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どう選ぶか

- **AWS が中心**なら **CloudWatch**。
- **Google Cloud が中心**なら **Cloud Monitoring** と **Cloud Logging**。
- **両方を同じくらい使う**なら、Grafana などの共通の画面を足すか、外部の監視サービスを検討します。
- **費用が気になる**なら、サービスを変える前に**ログの量**を見直してください。監視の請求の多くはログです。

## 基本の違い

| 項目 | AWS CloudWatch | Google Cloud |
| :--- | :--- | :--- |
| メトリクスとログ | どちらも CloudWatch の中 | Cloud Monitoring と Cloud Logging に分かれる |
| メトリクスの保存 | 最長 15 か月（古いものは粗くなる） | 主要なものと独自のものは 24 か月、その他は 6 週間 |
| ログの初期の保存期間 | 無期限 | 30 日（監査ログの一部は 400 日） |
| 仮想マシンの標準の間隔 | 5 分（詳細モニタリングは 1 分） | 1 分 |
| メモリやディスクの監視 | CloudWatch エージェント | Ops エージェント |
| 複数環境をまとめる | アカウントをまたいで表示 | 複数のプロジェクトを 1 つの画面で表示 |
| Prometheus の形式 | 対応 | 対応 |

**ログの保存期間の初期設定が逆**なのは大切な違いです。CloudWatch Logs は消さずに残り続けるので、料金が少しずつ増えます。Cloud Logging は 30 日で消えるので、長く残す決まりがあるなら設定が必要です。

## 料金の比較

### 無料でできる範囲

| 項目 | AWS CloudWatch | Google Cloud |
| :--- | :--- | :--- |
| クラウドの標準のメトリクス | 無料 | 無料 |
| 独自のメトリクス | 10 個 | 150 MiB |
| ログ | 5 GB | プロジェクトごとに 50 GiB |
| ダッシュボード | 自作 3 個まで | 料金表に項目なし |
| アラーム | 10 個 | 2027 年 9 月 1 日から有料の予定 |

### ログを毎月 100 GB 集める場合

| 場所 | 取り込みの目安 |
| :--- | :--- |
| CloudWatch Logs（US East、$0.50 / GB） | 約 48 ドル |
| CloudWatch Logs（東京、$0.76 / GB） | 約 72 ドル |
| Cloud Logging（$0.50 / GiB） | 約 25 ドル |

無料枠を引いた金額です。CloudWatch では、これに保存の料金と、検索したデータ量の料金が加わります。Cloud Logging の料金には、30 日分の保存が含まれています。

### 独自のメトリクス

数え方が違うので、単純には比べられません。CloudWatch は 1 個につき月 0.30 ドルで、**ラベル（ディメンション）の組み合わせが違うと別の 1 個**として数えます。Cloud Monitoring は送ったデータの量で決まります。

どちらでも、利用者の ID のように種類が無限に増える値をラベルに入れると、費用が急に増えます。

### Google Cloud のアラートは有料になる予定

Google Cloud のアラートのポリシーは、2027 年 9 月 1 日から有料になる予定です。条件で参照するメトリクス 1 つにつき月 0.35 ドルなどの料金が発表されています。使っていないアラートがあれば、それまでに整理しておきましょう。

## 監視で最初に決めること

ツールを選ぶより先に、何を見るかを決めると設定が進みます。まず次の 4 つで十分です。

| 見るもの | 例 | 分かること |
| :--- | :--- | :--- |
| 応答時間 | 遅いほうから 5% の時間 | 利用者が待たされていないか |
| アクセス数 | 1 分あたりのリクエスト | 急な増減がないか |
| エラー | 5xx の割合 | 壊れていないか |
| 余裕 | CPU、メモリ、ディスクの残り | あとどれくらいで限界か |

CPU の使用率だけを見ていても、利用者が困っているかは分かりません。応答時間とエラーを先に設定してください。

## アラートの作り方

アラートが多すぎると、本当に大事なものを見落とします。

1. **人がすぐ動く必要があるもの**だけを、電話やチャットへの通知にする。
2. 一瞬の変化で鳴らないように、「5 分間続いたら」のような条件にする。
3. 通知には、最初に見る画面と手順のリンクを入れる。
4. 月に 1 回、鳴っても何もしなかったアラートを消すか直す。

CloudWatch には、複数のアラームを組み合わせて 1 回だけ知らせる**複合アラーム**があります。Cloud Monitoring でも、1 つのポリシーに複数の条件を入れられます。

## 費用を抑えるコツ

- **保存期間を決める**：CloudWatch のロググループは、作ったときに 30 日や 90 日などの期間を設定します。
- **不要なログを送らない**：デバッグ用のログは本番で止めます。Cloud Logging では、除外の条件を設定できます。
- **めったに見ないログは安い区分へ**：CloudWatch Logs の Essentials（以前の低頻度アクセス）は、取り込みの単価が標準の半額です。使える機能は少なくなります。
- **長く残すログは移す**：監査のために数年残すなら、S3 や Cloud Storage に移します。

## 2 つのクラウドを一緒に見るには

Cloud Monitoring には、CloudWatch のメトリクスを集める方法が用意されています。CloudWatch も、OpenTelemetry や Prometheus の形式でほかの環境のデータを受け取れます。

どちらかに寄せる場合は、送る側の転送料と、受け取る側の取り込み料金の両方がかかります。まずは両方をそのまま使い、画面だけを Grafana でまとめるほうが、小さく始められます。

## Azure も候補に入るなら

Azure では **Azure Monitor** が同じ役割を持ちます。ログは Log Analytics に集め、KQL という言葉で検索します。Azure を主に使っているなら、ほかと比べるより Azure Monitor から始めるのが自然です。

## よくある質問

### CloudWatch だけで足りますか

AWS の中だけで、サービスの数が多くなければ足ります。複数のクラウドを使う、アプリの中の処理まで細かく追いたい、という場合に外部のサービスを検討します。

### メモリの使用率が表示されません

EC2 も Compute Engine も、メモリの詳しい情報はエージェントを入れると集まります。EC2 は CloudWatch エージェント、Compute Engine は Ops エージェントを入れてください。

## まとめ

使っているクラウドの監視サービスから始め、**応答時間とエラーのアラート、ログの保存期間**の 2 つを先に決めてください。料金の差は、サービスの違いよりログの量と保存期間で大きく変わります。

## 参考にした公式資料

- [Amazon CloudWatch の料金](https://aws.amazon.com/cloudwatch/pricing/)
- [CloudWatch のメトリクスの概念](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html)
- [CloudWatch Logs のログクラス](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch_Logs_Log_Classes.html)
- [Google Cloud Observability の料金](https://cloud.google.com/products/observability/pricing)
- [Cloud Monitoring の割り当てと保存期間](https://docs.cloud.google.com/monitoring/quotas)
- [Azure Monitor の概要](https://learn.microsoft.com/en-us/azure/azure-monitor/overview)
