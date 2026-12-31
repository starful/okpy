---
title: 'Terraform における機密情報の扱いとセキュアな Output 管理'
date: 2026-08-01
category: terraform
slug: terraform-sensitive-data-handling-and-secure-output-management
summary: 'Terraform でインフラをコード化していく中で、必ず直面するのが「パスワード」「APIキー」「証明書の秘密鍵」といった機密情報（センシティブデータ）の扱いです。うっかり `terraform plan` の実行ログや `terraform show` の出力に平文パスワードが表示されてしまい、CI のログに…'
cover: /static/images/covers/terraform-sensitive-data.png
lang: ja
---

`sensitive = true` は、パスワードを**画面に出さない**だけです。stateには、そのまま残ります。

Terraform 1.11以上なら、パスワードをstateに残さない方法があります。まず、できることの違いを見ましょう。

## 4つの方法の違い

| 方法 | 画面 | stateとplan |
| :--- | :--- | :--- |
| 何もしない | 見える | 残る |
| `sensitive` | 見えない | **残る** |
| `ephemeral` | 見えない | 残らない |
| 書き込み専用の引数（`_wo`） | 見えない | 残らない |

`ephemeral` はTerraform 1.10、書き込み専用の引数は1.11から使えます。

一番よいのは、**Terraformがパスワードを知らなくてもよい形**です。次の順番で考えます。

1. IAMなどで、パスワードをなくす
2. クラウドにパスワードを作らせる
3. `ephemeral` と `_wo` で渡す
4. どうしてもできないときだけ、`sensitive` とstateの保護

## AWSにパスワードを作らせる

RDSなら、AWSがSecrets Managerにパスワードを作り、管理できます。

```hcl
resource "aws_db_instance" "app" {
  identifier                  = "app-db"
  engine                      = "postgres"
  instance_class              = "db.t4g.micro"
  allocated_storage           = 20
  db_name                     = "app"
  username                    = "app_admin"
  manage_master_user_password = true
  storage_encrypted           = true
  skip_final_snapshot         = false
  final_snapshot_identifier   = "app-db-final"
}

output "db_secret_arn" {
  value = aws_db_instance.app.master_user_secret[0].secret_arn
}
```

出しているのは、パスワードではなく**置いてある場所**です。アプリは、この場所から読みます。

AWSは、普通は7日ごとに新しいパスワードに変えます。アプリが新しい値を読み直せるようにしてください。

## stateに残さずに渡す

自分でパスワードを作るなら、`ephemeral` と `password_wo` を使います。

```hcl
terraform {
  required_version = ">= 1.11"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.7"
    }
  }
}

ephemeral "random_password" "db" {
  length  = 32
  special = false
}

resource "aws_secretsmanager_secret" "db" {
  name = "app/db-password"
}

resource "aws_secretsmanager_secret_version" "db" {
  secret_id                = aws_secretsmanager_secret.db.id
  secret_string_wo         = ephemeral.random_password.db.result
  secret_string_wo_version = 1
}

ephemeral "aws_secretsmanager_secret_version" "db" {
  secret_id = aws_secretsmanager_secret_version.db.secret_id
}

resource "aws_db_instance" "app" {
  identifier          = "app-db"
  engine              = "postgres"
  instance_class      = "db.t4g.micro"
  allocated_storage   = 20
  username            = "app_admin"
  password_wo         = ephemeral.aws_secretsmanager_secret_version.db.secret_string
  password_wo_version = aws_secretsmanager_secret_version.db.secret_string_wo_version
  skip_final_snapshot = true
}
```

`ephemeral "random_password"` は、動かすたびに新しい値を作ります。そのため、一度Secrets Managerに置き、データベースには置いた値を渡しています。

Terraformはパスワードを覚えていないので、変わったことも分かりません。**変えたいときは、`secret_string_wo_version` を1から2にします。**

この例は練習用なので、最後のスナップショットを残しません。本番では `skip_final_snapshot = false` にします。

## sensitiveを使う場面

古いTerraformや、`_wo` がないリソースでは `sensitive` を使います。

```hcl
variable "api_token" {
  type      = string
  sensitive = true
}

output "endpoint_with_token" {
  value     = "https://api.example.com/?token=${var.api_token}"
  sensitive = true
}
```

秘密の値を使って作った文字も、秘密になります。`output` に出すなら、`sensitive = true` が必要です。

でも、次のコマンドでは見えます。

```sh
terraform output -raw endpoint_with_token
terraform output -json
terraform state pull
```

CIでこのコマンドを使うと、ログに残ることがあります。`nonsensitive()` も、秘密でないと確かめた値だけに使います。

## stateを守る

`sensitive` だけを使うなら、stateをパスワードと同じように守ります。

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "app/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

- 公開をすべて止める
- 読める人とCIだけに権限を出す
- バージョニングをオンにする
- だれが読んだかを記録する
- `*.tfstate`、`*.tfvars`、`tfplan` をGitに入れない

**保存した `plan` のファイルにも、秘密の値が入ることがあります。** CIの保存場所に、長く置かないでください。

## 値の渡し方

環境変数なら、コードに書かずに渡せます。

```sh
read -rs TF_VAR_api_token
export TF_VAR_api_token
terraform plan
unset TF_VAR_api_token
```

`terraform plan -var='api_token=...'` は、コマンドの履歴に残るので使いません。

CIでは、GitHub Actionsのsecretなどに置きます。AWSやGoogle Cloudへのログインは、OIDCを使えば長い鍵がいりません。

## もうstateに入ってしまったら

コードを `ephemeral` に変えても、前のstateには残っています。

1. **先に、パスワードや鍵を新しくする**
2. 古い鍵を使えなくする
3. コードを、stateに残らない形に変える
4. 前のstateとバックアップを見られる人を調べる
5. Gitに入ったなら、履歴も直す

Gitから消すだけでは足りません。見られたかもしれない鍵は、必ず変えます。

## よくある質問

### OpenTofuならstateを全部暗号化できますか？

できます。OpenTofuには、stateとplanを暗号化する機能があります。鍵をなくすと読めなくなるので、鍵の管理も必要です。

### モジュールのoutputでも必要ですか？

はい。子のモジュールで `sensitive` にした値を、親でも出すなら、親の `output` にも書きます。

### random_passwordのresourceは安全ですか？

`resource "random_password"` の値は、stateに残ります。残したくないなら、`ephemeral "random_password"` を使います。

## まとめ

- `sensitive` は画面で隠すだけ
- できればクラウドにパスワードを作らせる
- Terraform 1.11以上では、`ephemeral` と `_wo` を使う
- stateに入った秘密は、先に新しいものに変える

## 参考にした資料

- [Terraform公式：秘密のデータ](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
- [Terraform公式：ephemeral](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral)
- [Terraform公式：書き込み専用の引数](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only)
- [AWSプロバイダー：RDS](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
