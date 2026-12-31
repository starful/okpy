---
title: 'Terraformパフォーマンス最適化と大規模デプロイメント実践ガイド'
date: 2026-09-14
category: terraform
slug: terraform-performance-optimization-and-large-scale-deployments
summary: 'Terraformはインフラをコードで管理するデファクトスタンダードのツールですが、管理対象リソースが数百、数千規模に増えると`plan`や`apply`の実行時間が急激に悪化し、stateファイルの肥大化やチーム間のコンフリクトなど、小規模環境では顕在化しなかった問題が次々と表面化します。本記事では、Terra…'
lang: ja
cover: /static/images/covers/terraform-performance.png
---

Terraformの `plan` が遅いときは、**1つのstateに入っているものを減らす**のが一番の直し方です。

stateは、Terraformが「今、何を管理しているか」を書いておくファイルです。中身が多いほど、クラウドに確かめる回数が増えます。

## 遅い原因と直し方

| 原因 | 先に試すこと |
| :--- | :--- |
| 1つのstateに多く入っている | stateを分ける |
| 変わらないものまで毎回確かめる | `-minimal-refresh` を試す |
| クラウドのAPIに断られる | 並列の数を下げる |
| `data` が多い | 同じものを1回だけ読む |
| `init` が遅い | プラグインを保存して使い回す |

## まず時間を測る

直す前に、数と時間を見ます。

```sh
terraform state list | wc -l
time terraform plan
```

「何個を超えたら遅い」という決まった数はありません。クラウドの種類や通信の速さで変わるので、直す前と後を同じ条件で比べましょう。

## stateを分ける

変える回数と担当者が違うものを分けます。

- **ネットワーク**：あまり変えない
- **データベース**：慎重に変える
- **アプリ**：よく変える

本番と開発も、別のstateにします。アプリを直すときに、データベースまで確かめずにすみます。

### S3に置く設定

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "network/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

分ける場所ごとに `key` を変えます。

`use_lockfile = true` は、2人が同時に変えるのを防ぐロックです。**古い記事にある `dynamodb_table` は、Terraformでは非推奨**です。今後のバージョンでなくなる予定なので、新しく作るなら `use_lockfile` を使います。

ロック用のファイル（`.tflock`）を読む、書く、消す権限も必要です。S3のバージョニングもオンにしておくと、間違えたときに戻せます。

### DynamoDBのロックから移す

1. 全員が新しいTerraformを使っているか確かめる
2. `use_lockfile = true` を足し、`dynamodb_table` も残す
3. `terraform init -reconfigure` を動かす
4. 全員とCIが新しい設定になったら、`dynamodb_table` を消す
5. ほかで使っていないことを確かめてから、DynamoDBの表を消す

2つを同時に使えるので、途中でロックがなくなる時間を作らずにすみます。

### 別のstateの値を使う

```hcl
data "terraform_remote_state" "network" {
  backend = "s3"

  config = {
    bucket = "example-terraform-state"
    key    = "network/terraform.tfstate"
    region = "ap-northeast-1"
  }
}

# 使い方の例
# data.terraform_remote_state.network.outputs.subnet_id
```

この方法では、相手のstate全体を読む権限が必要です。stateには秘密の値が入ることもあります。見せたくないときは、AWSのパラメータストアなどに必要な値だけを置きます。

分けすぎると、動かす順番の管理が大変になります。最初は3つくらいから始めましょう。

## 変わらないものの確認を減らす

普通の `plan` は、管理しているものをすべてクラウドに確かめます。

Terraform 1.17からは、次の方法を使えます。

```sh
terraform plan -minimal-refresh
```

コードに変更があるものだけを確かめます。速くなりますが、**だれかが画面で直接変えた内容を見落とす**ことがあります。

`-refresh=false` は、確認をすべてやめます。さらに見落としやすいので、原因を調べるときだけにしましょう。

どちらを使う場合も、1日に1回などは普通の `plan` を動かすと安全です。プロバイダーのバージョンを上げるときも、普通の `plan` を使います。

## 並列の数を変える

Terraformは、最初の設定では同時に10個まで進めます。

```sh
terraform plan -parallelism=5
terraform plan -parallelism=20
```

APIから「回数が多すぎる」と断られるなら下げます。余裕があるなら少しずつ上げます。大きな数にすれば必ず速くなるわけではありません。

AWSでは、断られたときのやり直し方も設定できます。

```hcl
provider "aws" {
  region      = "ap-northeast-1"
  retry_mode  = "adaptive"
  max_retries = 10
}
```

## -targetを毎日使わない

```sh
terraform plan -target=module.app
```

`-target` は一部だけを変える方法です。公式でも、間違いを直すときなど**特別な場合だけ**使うように説明しています。

毎回使わないと遅い場合は、stateを分ける合図です。詳しくは[-targetの記事](/blog/terraform-plan-with-target-flag-scoped-apply-risks-and-rollback-strategies)を見てください。

一部を除く `-exclude` は、OpenTofuの機能です。Terraformの `plan` の説明にはありません。

## initを速くする

プロバイダーのプラグインを1か所に保存し、ほかのフォルダでも使います。

```sh
mkdir -p "$HOME/.terraform.d/plugin-cache"
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
terraform init
```

同じ保存場所を使って、複数の `init` を同時に動かさないでください。

`.terraform.lock.hcl` はGitに入れます。みんなとCIが同じバージョンのプロバイダーを使えます。

## CIでは変わった場所だけを動かす

- `network` を変えたら、`network` とその値を使う場所を確かめる
- `app` だけなら、`app` だけを確かめる
- 共通のモジュールを変えたら、使っている場所をすべて確かめる

同じstateの `apply` は、1つずつ動かします。保存したplanのファイルには秘密の値が入ることがあるので、だれでも見られる場所に置かないでください。

## よくある質問

### stateを分けると、サーバーは作り直されますか？

正しく移せば、作り直しません。先にstateの控えを取り、移した後の `plan` に「削除」や「作成」が出ないことを確かめます。出たら `apply` しないで調べます。

### countとfor_eachで速さは変わりますか？

速さよりも安全さが違います。`count` は番号で覚えるので、途中を消すと後ろがずれます。名前で分けられるものには `for_each` が向いています。

### ワークスペースを分けるだけでもよいですか？

stateは別になります。ただし、同じコードと同じ保存先を使います。本番と開発で権限を分けたいなら、フォルダと保存先も分けるほうが分かりやすいです。

## まとめ

1. 数と時間を測る
2. 変える回数と担当者でstateを分ける
3. `-minimal-refresh` と並列の数を試す
4. 普通の `plan` も決まった間隔で動かす

## 参考にした資料

- [Terraform公式：plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [Terraform公式：S3バックエンド](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform公式：CLIの設定](https://developer.hashicorp.com/terraform/cli/config/config-file)
- [OpenTofu公式：plan](https://opentofu.org/docs/cli/commands/plan/)

※内容は2026年12月に確認しました。バージョンで機能が変わることがあるので、使う前に公式ページで確かめてください。
