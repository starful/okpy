---
title: 'Terraform Secrets Management with HashiCorp Vault 実践ガイド'
date: 2026-07-30
category: terraform
slug: terraform-secrets-management-with-hashicorp-vault
summary: 'Terraform でインフラを構築する際、データベースのパスワード、API キー、TLS 証明書などの機密情報(シークレット)をどのように扱うかは非常に重要な設計課題です。シークレットを `.tf` ファイルや `terraform.tfstate` にそのまま平文で書き込んでしまうと、Git リポジトリや s…'
cover: /static/images/covers/terraform-vault.png
lang: ja
---

Vaultは、パスワードや鍵を安全に置き、使う人を決めるためのサーバーです。

Terraformと使うときに一番大切なのは、**読んだ秘密をstateに残さないこと**です。前の書き方の `data` で読むと、stateに残ります。今は `ephemeral` を使います。

## Vaultが必要なとき

| 場合 | 合うもの |
| :--- | :--- |
| AWSだけを使う | Secrets Manager |
| Google Cloudだけを使う | Secret Manager |
| いくつかのクラウドや社内のサーバーで使う | Vault |
| 使うたびに短いパスワードを作りたい | Vault |

Vaultは、置くだけでは終わりません。更新、バックアップ、止まったときの対応が必要です。小さなチームなら、先にクラウドのサービスを考えましょう。

## 用意するバージョン

- Terraform 1.11以上
- Vaultプロバイダー 5以上

`ephemeral` は1.10から、`_wo` で終わる書き込み専用の引数は1.11から使えます。

```hcl
terraform {
  required_version = ">= 1.11"

  required_providers {
    vault = {
      source  = "hashicorp/vault"
      version = "~> 5.0"
    }
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "vault" {
  address = "https://vault.example.com"
}
```

`token` は書きません。自分のパソコンでは `vault login` をし、CIでは後で説明するOIDCを使います。

## 秘密を読んで、RDSに渡す

```hcl
ephemeral "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "app/database"
}

resource "aws_db_instance" "app" {
  identifier          = "app-db"
  engine              = "postgres"
  instance_class      = "db.t4g.micro"
  allocated_storage   = 20
  username            = "app_admin"
  password_wo         = ephemeral.vault_kv_secret_v2.db.data.password
  password_wo_version = 1
  storage_encrypted   = true
  skip_final_snapshot = true
}
```

- `ephemeral`：読むだけで、stateに残さない
- `password_wo`：AWSに渡すだけで、stateに残さない
- `password_wo_version`：パスワードを変えたとき、数字を増やす

Vaultの値を変えただけでは、Terraformは気づきません。**数字を1から2にして、`apply` します。**

練習の例なので `skip_final_snapshot = true` です。本番では `false` にします。

### 使わないほうがよい書き方

```hcl
data "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "app/database"
}
```

この形で読んだ値は、stateと `plan` のファイルに残ります。`sensitive` で画面から隠しても、stateには残ったままです。

## 秘密をVaultに入れる

一番安全なのは、秘密の値だけは人かアプリが直接入れる方法です。

```sh
vault kv put -mount=secret app/database password=-
```

`password=-` と書くと、値をキーボードなどから受け取ります。コマンドの履歴に、パスワードが残りません。入力が終わったら `Ctrl+D` を押します。

Terraformから入れるなら、`data_json_wo` を使います。

```hcl
ephemeral "random_password" "db" {
  length  = 32
  special = false
}

resource "vault_kv_secret_v2" "db" {
  mount = "secret"
  name  = "app/database"

  data_json_wo = jsonencode({
    password = ephemeral.random_password.db.result
  })
  data_json_wo_version = 1
}
```

`data_json` は、stateに残ります。後ろの `_wo` を忘れないでください。

## 読める場所を小さくする

Terraformが読む場所だけを許します。

```hcl
resource "vault_policy" "terraform_app" {
  name = "terraform-app"

  policy = <<-EOT
    path "secret/data/app/*" {
      capabilities = ["read"]
    }

    path "auth/token/create" {
      capabilities = ["update"]
    }
  EOT
}
```

KVのバージョン2では、決まりを書くときだけ、道の間に `data` が入ります。`secret/app/*` と書くと、読めずに403になります。

2つ目は、Vaultプロバイダーが短い時間のtokenを作るために必要です。

## GitHub Actionsから使う

長いtokenをGitHubに置かず、OIDCでログインします。

1. Vaultで、GitHubのOIDCを信じる設定をする
2. どのリポジトリの、どのブランチならよいかを決める
3. Actionsに `id-token: write` を出す
4. Vaultプロバイダーの `auth_login_jwt` で、短い時間のtokenをもらう

**リポジトリの名前だけでなく、ブランチや環境も条件にします。** そうしないと、だれかのプルリクエストから本番の秘密を読めることがあります。

GitHub以外では、AppRoleも使えます。その場合の `secret_id` はパスワードと同じなので、短い時間と少ない回数にします。

## 使うたびにパスワードを作る

Vaultのデータベース機能は、その場で新しいユーザーを作り、時間が来たら消します。

```hcl
ephemeral "vault_database_secret" "reader" {
  mount = "postgres"
  name  = "app-reader"
}
```

これは、Terraformがデータベースの設定をするときに向いています。**動き続けるアプリには、Terraformから渡しません。** 時間が来ると使えなくなるからです。アプリやVault Agentが、自分でVaultから受け取るようにします。

## 前のやり方から変える

1. `data "vault_..."` を使っている所を探す
2. 渡す先に、`_wo` の引数があるか見る
3. `ephemeral` と `_wo` に変える
4. `plan` と `apply` をする
5. **パスワードを新しくする**

コードを変えても、前のstateには古い値が残っています。だから最後の5が必要です。

`_wo` がないリソースでは、stateを読める人を少なくし、早めに別の方法を考えます。

## よくあるエラー

| エラー | 見る所 |
| :--- | :--- |
| `permission denied` | policyの道に `data` があるか |
| `no secret found` | `mount` と `name` を分けて書いたか |
| `invalid use of ephemeral value` | 渡す先が `_wo` か |
| 途中でtokenが切れる | tokenの時間が短すぎないか |

## よくある質問

### Vaultは無料ですか？

自分で動かすCommunity Editionは無料で始められます。Business Source Licenseなので、同じようなサービスを売る使い方には制限があります。サーバーの料金と、守る時間もかかります。

### stateの暗号化があれば、dataでもよいですか？

暗号化しても、stateを読める人には見えます。使えるなら `ephemeral` にします。

### Vaultが止まったら？

新しい `plan` や `apply` ができなくなります。本番では、止まりにくい形にし、データのスナップショットも取ります。

## まとめ

- 1つのクラウドだけなら、そのクラウドのサービスから考える
- Vaultから読むときは `ephemeral`、渡すときは `_wo`
- CIでは長いtokenを置かず、OIDCを使う
- 前のstateに入った秘密は、新しいものに変える

## 参考にした資料

- [Vaultプロバイダー：ephemeralの使い方](https://registry.terraform.io/providers/hashicorp/vault/latest/docs/guides/using_ephemeral_resources)
- [Vaultプロバイダー：KVの秘密を読む](https://registry.terraform.io/providers/hashicorp/vault/latest/docs/ephemeral-resources/kv_secret_v2)
- [Terraform公式：書き込み専用の引数](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only)
- [GitHub公式：VaultとOIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-hashicorp-vault)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
