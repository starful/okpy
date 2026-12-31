---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250320143421.png
date: 2025-03-24
hatena_path: /entry/2025/03/24/091918
slug: 比較-aws-step-functions-vs-gcp-workflows
summary: AWS Step Functionsは、AWS環境でのサーバーレスワークフローを管理するマネージドサービスです。
title: '比較: AWS Step Functions vs GCP Workflows'
---

**AWSのサービスをつなぐならStep Functions、Google CloudのサービスをつなぐならWorkflows**を選びましょう。

どちらも、「注文を確かめる、支払う、メールを送る」のような仕事を、決めた順に動かすサービスです。失敗したときのやり直しも任せられます。

## Step FunctionsとWorkflowsの違い

| 項目 | Step Functions | Workflows |
| :--- | :--- | :--- |
| 書き方 | JSON、画面で作る | YAML、JSON |
| 一番長い時間 | 1年（Standard） | 1年 |
| 短い仕事用の種類 | Express（5分まで） | なし |
| 渡せるデータ | 256KiBまで | 変数の合計で512KBまで |
| 人の返事を待つ | できる | できる |
| 料金 | 進んだ回数、または時間 | 動かしたステップの数 |

大きなファイルは直接渡しません。S3やCloud Storageに置き、その場所だけを渡します。

## Step Functionsの2つの種類

| 項目 | Standard | Express |
| :--- | :--- | :--- |
| 時間 | 1年まで | 5分まで |
| 動く回数 | 1つの仕事を1回 | 2回以上動くことがある |
| 向いている仕事 | 支払い、承認 | 短い仕事を大量に |

Expressでは、同じ仕事が2回動いても困らない形にします。支払いのように2回動くと困る仕事には、Standardを選びます。

作った後で種類は変えられないので、先に決めましょう。

## 料金の違い

### 4段階の仕事を月10万回動かす例

やり直しがなく、合計40万回進む場合です。

| サービス | 計算 | 料金 |
| :--- | :--- | :--- |
| Step Functions Standard | 39万6,000回 × 0.000025ドル | 9.90ドル |
| Workflows（中のステップ） | 39万5,000回 × 1,000回0.01ドル | 3.95ドル |
| Workflows（外のステップ） | 39万8,000回 × 1,000回0.025ドル | 9.95ドル |

毎月の無料分を引きました。Step Functionsは4,000回、Workflowsは中のステップ5,000回と外のステップ2,000回です。

「中のステップ」はGoogle Cloudの中の仕事、「外のステップ」は外のAPIを呼ぶ仕事や、返事を待つ仕事です。実際には2つが混ざります。

2つのサービスは数え方が違うので、同じ仕事でも回数は同じになりません。また、LambdaやCloud Runなど、**呼び出したサービスの料金は別**です。

### 料金を減らすには

- 小さすぎる段階に分けない
- 何度も状態を聞きに行かず、終わったら知らせてもらう
- 短くて大量の仕事は、Expressも計算する

## 失敗したときの決め方

仕事をつなぐサービスを使う一番の理由は、失敗への対応です。次を決めておきましょう。

1. **やり直す失敗**：一時的な通信の問題など
2. **やり直さない失敗**：入力の間違いなど
3. **回数と間隔**：だんだん間隔を長くする
4. **元に戻す仕事**：支払いの後で失敗したら、返金するなど
5. **人に知らせる条件**

やり直すと、同じ仕事が2回動くことがあります。注文番号などを使い、2回目は何もしない形にすると安全です。

## 人の承認を待つ

どちらも、返事が来るまで止まって待てます。

- **Step Functions**：タスクトークンを渡し、返ってきたら進む
- **Workflows**：コールバック用のURLを作り、呼ばれたら進む

待つ時間の上限も決めます。返事がないまま残る仕事を減らせます。

## どちらを選ぶ？

- **LambdaやECSをつなぐ**：Step Functions
- **Cloud RunやBigQueryをつなぐ**：Workflows
- **画面で流れを見ながら作りたい**：Step Functions
- **HTTPのAPIを短いYAMLでつなぎたい**：Workflows
- **データの処理を毎日たくさん管理する**：Airflowを使うサービスも比べる

1つの関数を決まった時間に動かすだけなら、どちらもいりません。スケジューラーで足ります。

## よくある質問

### 別のクラウドのサービスも呼べますか？

HTTPで呼べるAPIなら、つなげられます。認証の情報はコードに書かず、専用の保存場所に入れてください。

### 片方からもう片方へ移せますか？

書き方が違うので、そのままでは動きません。仕事の順番と失敗への対応を書き出し、新しく作り直します。

### 動いている途中で中身を変えたらどうなりますか？

始まっている仕事は、始めたときの内容で続きます。新しい内容は、次に始まる仕事から使われます。Step Functionsでは、変えた直後に始めた仕事が前の内容で動くこともあります。

## まとめ

- 使っているクラウドに合わせて選ぶ
- 2回動くと困る仕事には、Step FunctionsのStandardを使う
- 料金は、段階の数と呼び出すサービスを合わせて計算する
- やり直しと人への知らせ方を先に決める

## 参考にした資料

- [Step Functionsの料金](https://aws.amazon.com/step-functions/pricing/)
- [Step Functionsの種類の選び方](https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html)
- [Step Functionsの制限](https://docs.aws.amazon.com/step-functions/latest/dg/service-quotas.html)
- [Workflowsの料金](https://cloud.google.com/workflows/pricing)
- [Workflowsの説明](https://docs.cloud.google.com/workflows/docs/overview)
- [Workflowsの制限](https://docs.cloud.google.com/workflows/quotas)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
