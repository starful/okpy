---
category: cloud
cover: /static/images/covers/cloud-data-transfer.png
date: 2025-04-03
hatena_path: /entry/2025/04/03/104942
slug: クラウドデータ移行ソリューションの選択-gcp-transfer-appliance-vs-aws-snowb
summary: AWS Snowball Edgeは、新しい利用者は使えなくなりました。今使えるAWSの方法とGoogleのTransfer Applianceを、日数と料金で比べます。
title: 大容量データの移行｜AWS Snowballの今とGoogle Transfer Appliance
seo_title: 大容量データの移行｜AWS Snowballの今とGoogle Transfer Appliance
description: 大容量データをクラウドへ移す方法を比較。新規受付が終わったAWS Snowball Edgeの代わり、Google Transfer Applianceの料金と日本での利用、ネットで送る日数の計算、失敗しない手順まで説明します。
seo_description: 大容量データをクラウドへ移す方法を比較。新規受付が終わったAWS Snowball Edgeの代わり、Google Transfer Applianceの料金と日本での利用、ネットで送る日数の計算、失敗しない手順まで説明します。
---

**AWS Snowball Edgeは、新しい利用者は使えなくなりました。** 前から使っている人は続けられますが、これから始める人は別の方法を選びます。

GoogleのTransfer Applianceは、今も使えます。日本も利用できる場所に入っています。

## 今選べる方法

| 方法 | AWS | Google Cloud |
| :--- | :--- | :--- |
| ネットで送る | DataSync | Storage Transfer Service |
| 機械を送ってもらう | 新しい人はSnowball Edgeを使えない | Transfer Appliance |
| 自分の機械を持っていく | Data Transfer Terminal | なし |
| 専用の線を使う | Direct Connect | Cloud Interconnect |

AWSは、パートナーの会社が機械を送るサービスも案内しています。

## まずネットで送る日数を計算する

回線の8割を使えた場合の計算です。

| データ | 100Mbps | 1Gbps |
| :--- | :--- | :--- |
| 1TB | 約1.2日 | 約0.1日 |
| 10TB | 約11.6日 | 約1.2日 |
| 50TB | 約58日 | 約5.8日 |
| 100TB | 約116日 | 約11.6日 |

計算は「データの量 × 8 ÷ 使える速さ」です。小さなファイルが多いと、もっと長くなります。

**1週間くらいで終わるなら、ネットで送るほうが簡単です。** Googleも、1週間より長くかかることを、Transfer Applianceが合う条件の1つにしています。

## AWSで使える方法

### DataSync：ネットで送る

社内のファイルサーバーや、ほかのクラウドからS3などに送ります。変わったものだけを送り、正しく届いたかも確かめられます。

公式の計算例では、データ1GBごとに0.015ドルと、1回の実行に0.55ドルがかかっています。使い方と地域で変わり、S3の料金も別です。

### Data Transfer Terminal：自分で持っていく

予約した場所に自分のディスクを持っていき、とても速い線で送ります。

料金はデータの量ではなく、使った時間で決まります。公式ページの例は、北米の中で1ポート1時間300ドルです。**行ける場所は、AWSの管理画面で予約するときに確かめてください。** 日本から使えるかを先に見ましょう。

## Google Transfer Appliance

機械を送ってもらい、データを入れて送り返します。Googleが中身をCloud Storageに入れます。

| 項目 | 40TB | 300TB |
| :--- | :--- | :--- |
| 基本の料金 | 300ドル | 1,800ドル |
| 追加料金なしの日数 | 10日 | 25日 |
| 過ぎた後の1日 | 30ドル | 90ドル |

送料は別で、場所によって変わります。日本への送料と届く日は、注文する前に確かめます。ネットを使って送る「オンライン」の使い方では、別の料金もかかります。

注文してから、届く、入れる、送り返す、クラウドに入るまでの時間が必要です。機械にコピーする時間だけで計画しないでください。

## ほかのクラウドから移すとき

AWSのS3からGoogle Cloud Storageへは、Storage Transfer Serviceで直接送れます。**元のクラウドから外に出るデータの料金**がかかることがあるので、先に計算しましょう。

自分のパソコンにいったん全部を入れる必要はありません。

## 失敗しない手順

1. いらないファイルを消し、量を調べる
2. 名前、更新日、権限のうち、残すものを決める
3. 1%くらいを送り、時間と料金を測る
4. 全部を送る
5. ファイルの数、大きさ、チェックサムを比べる
6. 送っている間に変わったものを、もう一度送る
7. アプリの読む場所を切り替える
8. しばらく問題がなければ、元のデータを消す

**確かめる前に、元のデータを消さないでください。**

## 安全のために

- 送る前から暗号化し、鍵は別に管理する
- 個人の情報があるなら、会社の決まりと、置く国を確かめる
- だれが機械やディスクを持っているか記録する
- 作業が終わったら、使った権限を消す

## よくある質問

### Snowballを今使っています。止まりますか？

AWSは、今の利用者には影響がないと説明しています。ただし、ほかの方法も調べるようにすすめているので、次の移行では比べておきましょう。

### Snowmobileは使えますか？

トラックで運ぶSnowmobileに頼る計画は立てないでください。今のAWSの案内は、DataSync、Data Transfer Terminal、パートナーのサービスです。

### データを入れる料金は無料ですか？

S3やCloud Storageに入れる通信は無料のことが多いです。でも、移すための道具、書き込みの回数、保存の料金はかかります。

## まとめ

- 新しい人は、AWS Snowball Edgeを使えない
- まずネットで送る日数を計算する
- 1週間より長いなら、機械や持ち込みも比べる
- 届いたデータを確かめてから、元を消す

## 参考にした資料

- [AWS公式：Snowball Edgeの利用の変更](https://docs.aws.amazon.com/snowball/latest/developer-guide/snowball-edge-availability-change.html)
- [AWS公式：DataSyncの料金](https://aws.amazon.com/datasync/pricing/)
- [AWS公式：Data Transfer Terminalの料金](https://aws.amazon.com/data-transfer-terminal/pricing/)
- [Google Cloud公式：Transfer Appliance](https://docs.cloud.google.com/transfer-appliance/docs/4.0/overview)
- [Google Cloud公式：Transfer Applianceの料金](https://cloud.google.com/transfer-appliance/pricing)
- [Google Cloud公式：Storage Transfer Service](https://docs.cloud.google.com/storage-transfer/docs/overview)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
