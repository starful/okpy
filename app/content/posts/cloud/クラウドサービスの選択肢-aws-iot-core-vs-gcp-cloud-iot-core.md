---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320145557.png
date: 2025-03-30
hatena_path: /entry/2025/03/30/070250
slug: クラウドサービスの選択肢-aws-iot-core-vs-gcp-cloud-iot-core
summary: GoogleのCloud IoT Coreは2023年8月に終了しました。AWS IoT Coreの料金と、Google Cloudで機器をつなぐ3つの方法を説明します。
title: AWS IoT CoreとGCP Cloud IoT Core｜Google側は終了、今の選び方
description: GCP Cloud IoT Coreは2023年8月16日に終了し、今は使えません。AWS IoT Coreの機能と料金の計算例、Google Cloudで機器をつなぐ3つの方法、機器の数に合う選び方を公式資料で解説します。
seo_title: AWS IoT CoreとGCP Cloud IoT Core｜Google側は終了、今の選び方
seo_description: GCP Cloud IoT Coreは2023年8月16日に終了し、今は使えません。AWS IoT Coreの機能と料金の計算例、Google Cloudで機器をつなぐ3つの方法、機器の数に合う選び方を公式資料で解説します。
---

**Google CloudのCloud IoT Coreは、2023年8月16日に終了しました。** 今から選ぶことはできません。

クラウド会社のサービスで機器をつなぐなら、**AWS IoT Core**が候補です。Google Cloudを使い続けるなら、MQTTブローカーやIoT専用の製品を組み合わせます。

MQTTは、小さな機器がデータを送るときによく使う通信の方法です。

## 今選べる方法

| 方法 | 向いている場合 |
| :--- | :--- |
| AWS IoT Core | 接続の仕組みを自分で管理したくない |
| Google Cloud＋MQTTブローカー | 機器とクラウドが互いに話す |
| Google Cloud＋IoT専用の製品 | 機器の管理や更新も必要 |
| 機器からPub/Subへ直接 | 数百台まで、データを送るだけ |

## AWS IoT Coreでできること

- MQTT、WebSocket、HTTPSで機器をつなぐ
- 機器ごとに証明書を使い、できることを決める
- 届いたデータを、ルールでLambdaやS3、DynamoDBなどに送る
- **デバイスシャドウ**で、機器の最後の状態を覚える

機器の電源が切れていても、シャドウに「次はこうしてほしい」という状態を残せます。機器がつながったときに受け取ります。

## AWS IoT Coreの料金

### 1,000台が1分ごとに送る例

1,000台が30日間ずっとつながり、1分に1回、5KBまでのデータを送る場合です。公式の計算例にある単価を使いました。

| 内容 | 計算 | 料金 |
| :--- | :--- | :--- |
| 接続 | 4,320万分 × 100万分0.08ドル | 約3.46ドル |
| データ | 4,320万件 × 100万件1ドル | 43.20ドル |
| 合計 | | 約46.66ドル |

ルールの実行、データの保存、税金は入っていません。単価は地域で変わります。

**接続よりも、送る回数のほうが高くなります。** 1分ごとを5分ごとにすると、データの料金は5分の1になります。本当に必要な間隔を決めましょう。

データは5KBごとに1件と数えます。6KBなら2件です。

## Google Cloudで機器をつなぐ3つの方法

### MQTTブローカーを置く

EMQXやHiveMQのようなMQTTブローカーを、Compute EngineやGKEで動かします。受け取ったデータは、Pub/Subなどに送ります。

機器が多い場合や、機器に命令を返す場合に向いています。更新と見守りは自分で行います。

### IoT専用の製品を使う

機器の登録、状態の確認、ソフトの更新まで必要なら、Google Cloudで動くIoT専用の製品を選びます。製品の料金も別にかかります。

### Pub/Subに直接送る

Google Cloudの資料では、機器が**数百台まで**の場合の方法です。機器の管理はできず、機器どうしの通信にも向きません。

機器にGoogle Cloudの認証の情報を入れるので、盗まれたときの止め方も決めておきます。

## どれを選ぶ？

- **もうAWSを使っている**：AWS IoT Core
- **機器が少なく、データを送るだけ**：Pub/Subへ直接
- **機器に命令も送る**：AWS IoT Core、またはMQTTブローカー
- **何千台も更新して管理する**：IoT専用の製品も比べる
- **分析だけGoogle Cloudで行いたい**：AWS IoT Coreで受けてから送る方法もある。データを外に出す料金に注意

## 古いCloud IoT Coreの設定が残っているとき

機器はもうつながりません。次の順で確認しましょう。

1. 機器の送り先に、古いアドレスが残っていないか調べる
2. 使っていないPub/Subのトピックや、サービスアカウントを探す
3. 新しい送り先を決め、少ない機器で試す
4. 問題がなければ、残りの機器を変える
5. 使わない鍵と権限を消す

機器を遠くから更新できない場合は、現場での作業も計画に入れてください。

## よくある質問

### Cloud IoT Coreは、名前を変えて残っていますか？

いいえ。Googleは終了とし、同じ機能をそのまま続ける自社の後継サービスは案内していません。

### 1台だけ試すときも料金がかかりますか？

AWSには無料枠があります。始めた時期によって条件が違うので、自分のアカウントの内容を確かめてください。

### 機器の安全のために、最初に何をしますか？

機器ごとに違う証明書を使います。1つの鍵を全部の機器に入れると、1台が盗まれただけで全部を変えることになります。

## まとめ

- GCP Cloud IoT Coreは2023年に終了した
- AWS IoT Coreの料金は、送る回数で大きく変わる
- Google Cloudでは、機器の数と管理の必要で方法を選ぶ

## 参考にした資料

- [Google Cloud：Cloud IoT Coreの終了日](https://docs.cloud.google.com/dotnet/docs/reference/Google.Cloud.Iot.V1/latest)
- [Google Cloud：機器をつなぐ構成の選び方](https://docs.cloud.google.com/architecture/connected-devices)
- [AWS IoT Coreの料金](https://aws.amazon.com/iot-core/pricing/)
- [AWS IoT Coreの通信方法](https://docs.aws.amazon.com/iot/latest/developerguide/protocols.html)
- [AWS IoT Coreのルール](https://docs.aws.amazon.com/iot/latest/developerguide/iot-rules.html)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
