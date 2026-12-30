---
category: cloud
cover: /static/images/covers/aws-s3-vs-cloud-storage.png
date: 2025-02-12
hatena_path: /entry/2025/02/12/105930
slug: aws-s3-vs-gcp-cloud-storage-機能比較
summary: AWS S3とGoogle Cloud Storageを、保存料金、ストレージクラスの最低保存期間、冗長化の範囲、自動階層化で比較。迷ったときの決め方と、見落としやすい費用もまとめます。
title: AWS S3とGoogle Cloud Storageの違い｜料金・ストレージクラス・選び方
description: AWS S3とGoogle Cloud Storageの違いを、料金、ストレージクラス、冗長化、整合性で比較。選び方と見落としやすい費用も解説します。
seo_title: AWS S3とGoogle Cloud Storageの違い｜料金・ストレージクラス・選び方
seo_description: AWS S3とGoogle Cloud Storageの違いを、料金、ストレージクラス、冗長化、整合性で比較。選び方と見落としやすい費用も解説します。
---

AWS S3 と Google Cloud Storage は、どちらもファイルを「オブジェクト」として保存するサービスです。耐久性や整合性といった土台の性能に大きな差はありません。選ぶときに効いてくるのは、**データを使う側のサービスがどちらのクラウドにあるか**、**複数リージョンに置く必要があるか**、**めったに読まないデータをどれだけ長く置くか**の 3 点です。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どちらを選ぶか

- **処理が AWS にある**（EC2、Lambda、Athena、Redshift など）なら **S3**。
- **処理が Google Cloud にある**（BigQuery、GKE、Cloud Run など）なら **Cloud Storage**。
- **1 つのバケットを 2 つのリージョンにまたがって置きたい**なら、デュアルリージョンを選べる **Cloud Storage** が簡単です。
- **すぐ読める状態のまま、長期保管の単価を下げたい**なら、取り出しにミリ秒しかかからない Archive がある **Cloud Storage** も候補になります。

保存単価の差より、クラウドをまたいでデータを読み出すときの転送料のほうが大きくなりやすいので、最初に「どこで処理するか」を決めるのが近道です。

## 基本の違い

| 項目 | AWS S3 | Google Cloud Storage |
| :--- | :--- | :--- |
| 耐久性（設計値） | 99.999999999% | 99.999999999% |
| 整合性 | 書き込み直後から最新を読める（強い整合性） | 書き込み直後から最新を読める（強い整合性） |
| 1 オブジェクトの上限 | 48.8 TiB | 5 TiB |
| 置き場所 | リージョン（一部のクラスは 1 つのゾーン） | リージョン、デュアルリージョン、マルチリージョン |
| 自動階層化 | S3 Intelligent-Tiering | Autoclass |
| 公開の初期設定 | 新しいバケットは公開アクセスをブロック | 公開アクセス防止を設定できる |

「S3 は書き込み直後に古いデータが返ることがある」という説明を今も見かけますが、現在の S3 は PUT と DELETE の直後から最新の状態を返します。整合性は選ぶ理由になりません。

## ストレージクラスの比較

よく読むデータと、めったに読まないデータを分けて置くと費用が下がります。注意したいのは**最低保存期間**です。期間より早く消しても、残りの日数分が請求されます。

| 使い方 | AWS S3 | 最低保存期間 | Google Cloud Storage | 最低保存期間 |
| :--- | :--- | :--- | :--- | :--- |
| 日常的に読む | Standard | なし | Standard | なし |
| 月 1 回ほど | Standard-IA | 30 日 | Nearline | 30 日 |
| 四半期に 1 回ほど | Glacier Instant Retrieval | 90 日 | Coldline | 90 日 |
| 年 1 回以下 | Glacier Flexible Retrieval / Deep Archive | 90 日 / 180 日 | Archive | 365 日 |

大きな違いは一番下の段にあります。S3 の Glacier Flexible Retrieval と Deep Archive は、読む前に**復元の操作**が必要で、数分から数時間かかります。Cloud Storage の Archive は復元の操作なしで読めますが、最低保存期間が 365 日と長く、取り出し料金もかかります。

## 料金の比較

米国リージョン（AWS は US East、Google Cloud は Iowa）の保存料金です。単位は 1 GB あたりの月額で、Google Cloud は 1 GiB あたりです。

| クラス | AWS S3 | Google Cloud Storage |
| :--- | :--- | :--- |
| Standard | $0.023（最初の 50 TB） | 約 $0.020 |
| 月 1 回ほど | $0.0125（Standard-IA） | 約 $0.010（Nearline） |
| 四半期に 1 回ほど | $0.004（Glacier Instant Retrieval） | 約 $0.004（Coldline） |

Standard に 1 TB を 1 か月置くと、S3 が約 24 ドル、Cloud Storage が約 20 ドルです。東京リージョンの S3 Standard は 1 GB あたり 0.025 ドルで、米国より少し高くなります。Cloud Storage もリージョンで単価が変わるので、使う場所の金額は公式の料金ページで確認してください。

### 保存料金のほかにかかる費用

- **リクエスト料金**：小さいファイルを大量に読み書きすると、保存料金を超えることがあります。
- **取り出し料金**：Standard 以外から読むときにかかります。Cloud Storage は Nearline が 1 GiB あたり 0.01 ドル、Coldline が 0.02 ドル、Archive が 0.05 ドルです。
- **転送料金**：インターネットや別のクラウドへ出すデータにかかります。
- **小さいオブジェクトの切り上げ**：S3 の Standard-IA と Glacier Instant Retrieval は、128 KB 未満でも 128 KB として計算します。
- **削除したデータ**：Cloud Storage は削除後も 7 日間は復元できる「ソフト削除」が初期設定で有効です。一時ファイルを頻繁に作り直すバケットでは、消したはずのデータの保存料金が増えます。

## 冗長化と可用性

S3 Standard は、1 つのリージョンの中の 3 つ以上のアベイラビリティゾーンにデータを置きます。リージョンの障害にも備えるときは、別リージョンのバケットへの**レプリケーション**を自分で設定します。

Cloud Storage は、バケットを作るときに置き場所の種類を選びます。

- **リージョン**：保存料金が最も安く、処理と同じ場所に置くなら基本の選択です。
- **デュアルリージョン**：東京と大阪のように 2 つのリージョンに置きます。片方が止まっても、アクセス先を変えずに読み書きできます。
- **マルチリージョン**：アジア、米国、EU といった広い範囲に置き、広い地域への配信に向きます。

デュアルリージョンとマルチリージョンは、書き込むたびに複製の料金がかかります。リージョン間の複製は非同期なので、直前に書いたデータがもう片方に届いていない時間があります。15 分以内の複製を求めるなら、デュアルリージョンで Turbo Replication を使います。

## 自動階層化はどう違うか

どのデータがどれだけ読まれるか分からないときは、自動で安いクラスへ移す機能が便利です。

- **S3 Intelligent-Tiering** はオブジェクトごとに選べます。取り出し料金はなく、代わりに監視の料金がかかります。128 KB 未満のオブジェクトは監視の対象外で、常に頻繁アクセスの料金になります。
- **Autoclass** はバケット単位で設定します。有効にすると取り出し料金がかからず、読まれたデータは Standard に戻ります。

読む頻度がはっきりしているデータなら、ライフサイクルのルールで日数を決めて移すほうが、費用を予測しやすくなります。

## 性能で気をつけること

S3 は、パーティション化されたプレフィックスごとに、書き込み系で毎秒 3,500 回以上のリクエストを処理でき、アクセスが増えると自動で広がります。大量アクセスを見込むなら、キーの先頭を 1 か所に集めず、複数のプレフィックスに分けておくと広がりやすくなります。

Cloud Storage では、**同じオブジェクトを上書きできるのは 1 秒に 1 回程度**という制限に注意してください。カウンターやログを 1 つのファイルに書き足し続ける使い方には向きません。

どちらも、処理するサーバーと同じリージョンに置くのが、遅延と転送料の両方を下げる基本です。

## Azure も候補に入るなら

Azure で同じ役割を持つのは **Blob Storage** です。アクセス層は Hot、Cool、Cold、Archive の 4 つで、最低保存期間の目安は Cool が 30 日、Cold が 90 日、Archive が 180 日です。Archive は S3 の Glacier Flexible Retrieval と同じように、読む前に戻す時間が必要です。認証やデータ分析をすでに Azure でまとめているなら、Blob Storage を選ぶのが自然です。

## よくある質問

### S3 から Cloud Storage へ移行できますか

できます。Google Cloud の Storage Transfer Service は S3 からの転送に対応しています。移行の前に、AWS から外へ出す転送料、最低保存期間が残っているデータの料金、アプリで使っている S3 固有の機能を確認してください。

### S3 用のツールは Cloud Storage でも使えますか

Cloud Storage の XML API は HMAC キーに対応していて、S3 向けのツールの接続先を変えて使えることがあります。ただし、すべての機能が同じように動くわけではないので、使う操作を先に試してください。

### バックアップにはどちらが向いていますか

元のデータがあるクラウドとは別の場所に置くと、アカウントの事故にも備えられます。復元を急ぐデータは、復元の操作が要らないクラスを選んでください。

## まとめ

耐久性と整合性はほぼ同じなので、**処理する場所に合わせる**のが基本です。そのうえで、リージョンをまたぐ冗長化を簡単にしたいなら Cloud Storage、AWS のサービスと組み合わせるなら S3 を選ぶと、大きく外しません。費用は保存単価だけで比べず、取り出し、転送、最低保存期間まで入れて見積もってください。

## 参考にした公式資料

- [Amazon S3 のストレージクラス](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)
- [Amazon S3 の料金](https://aws.amazon.com/s3/pricing/)
- [Cloud Storage のストレージクラス](https://docs.cloud.google.com/storage/docs/storage-classes)
- [Cloud Storage の料金](https://cloud.google.com/storage/pricing)
- [Cloud Storage のロケーション](https://docs.cloud.google.com/storage/docs/locations)
- [Azure Blob Storage のアクセス層](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview)
