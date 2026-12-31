---
category: terraform
cover: https://storage.googleapis.com/ok-project-assets/okpy/2026072521491300.jpg
date: 2026-07-22
lang: ja
slug: opentofu-migration-from-terraform
summary: OpenTofuへの移行は、Terraform 1.5以前なら始めやすく、1.6以降は確認が必要です。控えの取り方から、試す順番、戻し方まで説明します。
title: TerraformからOpenTofuへの移行｜手順・互換性・戻し方
description: TerraformからOpenTofuへ移る手順を公式資料で解説。1.5以前と1.6以降の違い、stateの控え、planで確かめること、S3のロック、stateの暗号化、問題が出たときの戻し方まで説明します。
seo_title: TerraformからOpenTofuへの移行｜手順・互換性・戻し方
seo_description: TerraformからOpenTofuへ移る手順を公式資料で解説。1.5以前と1.6以降の違い、stateの控え、planで確かめること、S3のロック、stateの暗号化、問題が出たときの戻し方まで説明します。
---

**Terraform 1.5以前を使っているなら、OpenTofuへ移りやすいです。** 1.6以降を使っている場合は、stateと新しい機能が合うかを先に試しましょう。

どちらの場合も、**stateの控えを取り、`tofu plan` で変更が出ないことを確かめる**まで、`apply` しないでください。

## TerraformとOpenTofuの違い

| 項目 | Terraform | OpenTofu |
| :--- | :--- | :--- |
| ライセンス | BUSL 1.1 | MPL 2.0 |
| 命令 | `terraform` | `tofu` |
| stateの暗号化 | 保存先の機能を使う | 自分でも暗号化できる |
| S3のロック | `use_lockfile` | `use_lockfile` とDynamoDB |
| 一部を除くplan | 説明にない | `-exclude` |

OpenTofuは、Terraformが2023年にライセンスを変えたことをきっかけに生まれました。今は、それぞれに新しい機能が増えています。

## 必ず移る必要がある？

いいえ。Terraformのライセンスは、本番での利用も認めています。制限されるのは、HashiCorpの有料製品と競うサービスを、ほかの人に提供する場合などです。

自分の会社のクラウドを管理するだけなら、多くの場合はこの制限に当たりません。判断に迷う場合は、ライセンスの本文を法務の担当者と確かめてください。

移る理由になりやすいのは、次のような場合です。

- オープンソースのライセンスが必要
- stateを自分の鍵で暗号化したい
- OpenTofuだけの機能を使いたい

## 移る前に確かめること

- `terraform version` で今のバージョンを見る
- Terraform 1.6以降の新しい書き方を使っていないか
- HCP Terraformなど、会社のサービスにつながっていないか
- CIや社内の道具が `tofu` に対応しているか
- `terraform_remote_state` で、ほかのstateを読んでいないか
- 今の `terraform plan` に、変更が残っていないか

公式のFAQは、**Terraform 1.5.xまでで作ったstate**が使えると説明しています。1.6以降のstateは、必ず写しで試してください。

## 移行の手順

### 控えを取る

stateとコードの両方を残します。

```sh
terraform plan
terraform state pull > state-backup.json
git switch -c try-opentofu
```

`state-backup.json` には秘密の値が入ることがあります。Gitに入れず、限られた人だけが見られる場所に置きます。

### OpenTofuを入れる

Macでは次の方法があります。

```sh
brew install opentofu
tofu --version
```

ほかの環境は、[公式のインストール方法](https://opentofu.org/docs/intro/install/)を見てください。

### 初期化して確かめる

```sh
tofu init
tofu plan
```

**「No changes」と出るか、Terraformのときと同じ内容なら成功**です。知らない変更が出たら、`apply` しないで原因を調べます。

### 小さな変更で試す

最初は開発用の環境で `tofu apply` を動かします。次に、タグを1つ足すような小さな変更で試します。

問題がなければ、CIの命令も `tofu` に変えます。**同じstateを、TerraformとOpenTofuの両方で交代しながら変えない**でください。チームで切り替える日を決めましょう。

## 複数のstateがつながっているとき

`terraform_remote_state` でほかのstateを読んでいるなら、移す順番が大切です。

**読む側から先に移します。** たとえば、アプリがネットワークのstateを読んでいるなら、アプリが先で、ネットワークが後です。

1. どれがどれを読んでいるか、図にする
2. だれにも読まれていないものから移す
3. 1つ移すたびに、つながっている場所の `plan` も確かめる
4. みんなに読まれているものは最後に移す

OpenTofuはTerraformのstateを読めますが、反対は読めないことがあるからです。詳しくは[公式の説明](https://opentofu.org/docs/intro/migration/multiple-configurations/)で確かめてください。

## S3に置いたstateのロック

Terraformでは、DynamoDBを使うロックが非推奨になりました。OpenTofuでは、S3だけのロックもDynamoDBのロックも使えます。

新しく作るなら、表がいらないS3のロックが簡単です。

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

移行と同時にロックの方法まで変えると、問題の原因が分かりにくくなります。**先にOpenTofuへ移り、安定してからロックを変える**と安全です。

## stateを暗号化する

OpenTofuでは、保存する前にstateを暗号化できます。暗号化していないstateから始める例です。

```hcl
variable "passphrase" {
  type      = string
  sensitive = true
}

terraform {
  encryption {
    method "unencrypted" "migrate" {}

    key_provider "pbkdf2" "main" {
      passphrase = var.passphrase
    }

    method "aes_gcm" "main" {
      keys = key_provider.pbkdf2.main
    }

    state {
      method = method.aes_gcm.main

      fallback {
        method = method.unencrypted.migrate
      }
    }

    plan {
      method = method.aes_gcm.main

      fallback {
        method = method.unencrypted.migrate
      }
    }
  }
}
```

合言葉は16文字以上にします。コードには書かず、安全な場所から渡してください。

`fallback` があるので、最初は暗号化していないstateも読めます。1回 `apply` して暗号化できたら、`migrate` と `fallback` を消します。

**合言葉や鍵をなくすと、stateを読めなくなります。** 鍵の控えと、元に戻す練習が先です。暗号化した後は、そのままではTerraformに戻れません。

## 問題が出たときの戻し方

まだ `apply` していないなら、stateは変わっていないことが多いです。

1. OpenTofuを使うのをやめる
2. stateが変わったなら、控えから戻す
3. `terraform init` を動かす
4. `terraform plan` で知らない変更がないか見る
5. CIの命令も元に戻す

暗号化したstateは、先に公式の手順で暗号化を外します。

## よくある質問

### コードのファイル名は変えますか？

普通は `.tf` のままで動きます。

### AWSやGoogle Cloudのプロバイダーは使えますか？

使えます。OpenTofuは、自分のレジストリからプロバイダーを取ります。社内だけのプロバイダーやモジュールは、置き場所を確かめてください。

### 移行には何時間かかりますか？

stateの数、CI、使っている機能で変わるので、決まった時間は言えません。まず1つの小さなstateで試し、かかった時間から計画しましょう。

### Terraformに後で戻せますか？

OpenTofuだけの機能を使う前なら、戻しやすいです。暗号化などを使い始めると、戻す作業が増えます。

## まとめ

- Terraform 1.5以前は移りやすい。1.6以降は写しで試す
- 控えを取り、`tofu plan` に変更が出ないことを確かめる
- 開発環境から、1つずつ移す
- 暗号化は、移行が安定してから始める

## 参考にした資料

- [OpenTofu公式：移行ガイド](https://opentofu.org/docs/intro/migration/migration-guide/)
- [OpenTofu公式：複数の構成を移す](https://opentofu.org/docs/intro/migration/multiple-configurations/)
- [OpenTofu公式：よくある質問](https://opentofu.org/faq/)
- [OpenTofu公式：stateの暗号化](https://opentofu.org/docs/language/state/encryption/)
- [OpenTofu公式：S3バックエンド](https://opentofu.org/docs/language/settings/backends/s3/)
- [Terraformのライセンス](https://github.com/hashicorp/terraform/blob/main/LICENSE)

※内容は2026年12月に確認しました。バージョンで機能が変わることがあるので、使う前に公式ページで確かめてください。
