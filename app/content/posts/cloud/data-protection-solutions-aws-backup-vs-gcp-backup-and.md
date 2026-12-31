---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320150845.png
date: 2025-03-26
hatena_path: /entry/2025/03/26/060428
slug: data-protection-solutions-aws-backup-vs-gcp-backup-and
summary: AWS BackupとGoogle CloudのBackup and DRを、守れるデータ、料金の決まり方、消せない保存で比べます。Googleの古い管理画面の終了予定も説明します。
title: AWS BackupとGoogle Cloud Backup and DR｜対象・料金・消せない保存の違い
seo_title: AWS BackupとGoogle Cloud Backup and DR｜対象・料金・消せない保存の違い
description: AWS BackupとGoogle Cloud Backup and DRの違いを公式資料で比較。守れるサービス、料金の決まり方、消せないバックアップ、2027年に終わるGoogleの古い管理画面、戻す練習の方法まで解説します。
seo_description: AWS BackupとGoogle Cloud Backup and DRの違いを公式資料で比較。守れるサービス、料金の決まり方、消せないバックアップ、2027年に終わるGoogleの古い管理画面、戻す練習の方法まで解説します。
---

**守りたいデータがあるクラウドのサービスを選ぶのが基本です。** AWSならAWS Backup、Google CloudならBackup and DRを使います。

Google Cloudの**古い管理画面（アプライアンス管理コンソール）は、2026年9月30日に非推奨**になりました。新しいバックアップは2027年9月30日までです。今から始めるなら、Google Cloudの普通の画面と「バックアップ保管庫」を使いましょう。

## 2つの違い

| 項目 | AWS Backup | Backup and DR |
| :--- | :--- | :--- |
| 仮想マシン | EC2 | Compute Engine |
| データベース | RDS、Aurora、DynamoDBなど | Cloud SQL、AlloyDB |
| ファイル | S3、EFS、FSx | Filestore |
| 社内のデータ | VMwareや一部のサーバー | 新しい画面では対象が少ない |
| 消せない保存 | Vault Lock | バックアップ保管庫 |

できることは、データの種類と地域で変わります。始める前に、自分のサービスが対応しているか公式の一覧で確かめてください。

## 料金の違い

### AWS Backup

主に次の合計です。

1. 保存したバックアップの量
2. 別の地域へコピーした量
3. 戻した量
4. 戻す練習や監査の機能

公式の計算例では、EBSとEFSの保存に1GB月0.05ドルを使っています。EBSを戻す料金はかからず、EFSは1GB0.02ドルです。

### Google Cloud

主に次の合計です。

1. **管理の料金**：守る元のデータ、または保存した量で決まる
2. **保存の料金**：保管庫に置いた量
3. 別の地域へ送る料金

アイオワでCompute Engineを守る場合、管理は元のデータ1GiBに月約0.02ドル、保存は1GiBに月約0.045ドルです。1時間の単価に730時間をかけました。

Cloud SQLやAlloyDBでは、管理の料金も保存した量で決まります。

2つは数え方が違います。1GBの単価だけでなく、**毎日変わる量と、残す日数**を入れて計算しましょう。

## 消せないバックアップ

悪い人が管理者のアカウントに入ると、本番のデータとバックアップの両方を消すことがあります。それを防ぐのが、決めた期間は消せない保存です。

### AWS Backup Vault Lock

- **ガバナンスモード**：特別な権限がある人は外せる
- **コンプライアンスモード**：待ち時間が終わると、だれも外せない

### Google Cloudのバックアップ保管庫

必ず残す期間を決めます。その期間は、管理者でもバックアップを消せません。期間の設定をロックすると、短くすることもできなくなります。

**どちらも、間違えて長くすると料金を止められません。** 最初は短い日数で試してください。

## 古い管理画面の終了予定

| 時期 | Google Cloudで終わること |
| :--- | :--- |
| 2026年7月31日 | 古い画面にデータベースを新しく追加する |
| 2027年7月31日 | MySQL、PostgreSQLなどの新しいバックアップ |
| 2027年9月30日 | 古い画面での新しいバックアップ |
| 2027年12月30日 | MySQL、PostgreSQLなどのデータを移す期限 |
| 2028年3月31日 | 古い画面で戻す機能 |

ここでいうMySQLやPostgreSQLは、**仮想マシンなどに自分で入れたもの**です。同じ7月の終了には、MariaDBやSAP ASEなども入ります。OracleやDb2、SAP HANAは、2027年9月30日の終了の対象です。

使っている人は、自分のデータがどの日付に当たるか、公式ページで先に確かめてください。

保管庫を使うCompute Engine、ディスク、Cloud SQL、AlloyDB、Filestoreは、この終了の対象ではありません。

## 始める前に決める2つの数字

| 決めること | 質問 |
| :--- | :--- |
| RPO | 何時間前のデータまでなら失ってよいか |
| RTO | 何時間以内に戻したいか |

RPOが24時間なら、1日1回のバックアップが目安です。RPOが5分なら、普通の毎日のバックアップでは足りません。連続したバックアップや、予備のデータベースを考えます。

## 戻す練習をする

バックアップが「成功」でも、戻せるとは限りません。3か月に1回など、日を決めて練習しましょう。

1. 本番とは別の場所に戻す
2. アプリからつながるか確かめる
3. データの数と新しさを見る
4. かかった時間を書く
5. 練習で作ったものを消す

AWS Backupには、戻す練習を自動で行う機能もあります。別に料金がかかります。

## どちらを選ぶ？

- **AWSの多くのサービスをまとめて守る**：AWS Backup
- **Compute EngineやCloud SQLを守る**：Backup and DR
- **両方のクラウドを使う**：それぞれのサービスを使い、結果を1か所で見る
- **Google Cloudの上で自分のOracleを守る**：終了予定を見て、別の製品も比べる

## よくある質問

### データベースの自動バックアップだけでは足りませんか？

小さなサイトなら足りることもあります。複数のサービスをまとめて管理したい、別のアカウントに残したい、消せないようにしたい場合に、専用のサービスを使います。

### 別の地域にもコピーするべきですか？

1つの地域が止まると困るデータなら、必要です。保存と転送の料金が増えます。データを国の外に置けるかも確かめましょう。

### どのくらい残せばよいですか？

法律や会社の決まりを先に見ます。決まりがなければ、毎日のものを短く、毎月のものを長く残す方法が始めやすいです。

## まとめ

- データがあるクラウドのサービスを選ぶ
- Google Cloudで始めるなら、古い管理画面を使わない
- 消せない設定は、短い日数で試してから
- 必ず戻す練習をする

## 参考にした資料

- [AWS Backupの対応サービス](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)
- [AWS Backupの料金](https://aws.amazon.com/backup/pricing/)
- [AWS Backup Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)
- [Google Cloud：Backup and DRの説明](https://docs.cloud.google.com/backup-disaster-recovery/docs/concepts/backup-dr)
- [Google Cloud：Backup and DRの料金](https://cloud.google.com/backup-disaster-recovery/pricing)
- [Google Cloud：終了する機能](https://docs.cloud.google.com/backup-disaster-recovery/docs/deprecations)
- [Google Cloud：古いデータベースのバックアップを移す](https://docs.cloud.google.com/backup-disaster-recovery/docs/deprecations/migrating-legacy-databases)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
