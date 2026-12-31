---
category: terraform
cover: /static/images/covers/terraform-modules.png
date: 2026-07-22
lang: ja
slug: terraform-modules-best-practices
summary: Terraformモジュールは、いつも一緒に作るものを1つにまとめる仕組みです。S3の例で、分け方、変数、テスト、作り直さずに移す方法を説明します。
title: Terraformモジュールの作り方｜分け方・変数・テスト・安全な直し方
seo_title: Terraformモジュールの作り方｜分け方・変数・テスト・安全な直し方
description: Terraformモジュールの作り方をS3の例で解説。モジュールにする目安、フォルダの形、変数の確認、プロバイダーの渡し方、movedで作り直さずに移す方法、terraform testまで説明します。
seo_description: Terraformモジュールの作り方をS3の例で解説。モジュールにする目安、フォルダの形、変数の確認、プロバイダーの渡し方、movedで作り直さずに移す方法、terraform testまで説明します。
---

Terraformのモジュールは、**いつも一緒に作るものを1つにまとめる**仕組みです。

ただし、何でもモジュールにすると分かりにくくなります。**同じ組み合わせを2回以上使う**ときや、**会社の決まりを必ず入れたい**ときに作りましょう。

## モジュールにするか決める

| 場合 | おすすめ |
| :--- | :--- |
| 1か所だけで使う | そのまま書く |
| 同じ組み合わせを何度も使う | モジュールにする |
| 安全な設定を必ず入れたい | モジュールにする |
| 1つの部品をそのまま包むだけ | 作らない |

S3のバケットだけでなく、「公開しない」「古い版も残す」という設定まで一緒に入れるなら、モジュールにする意味があります。

## フォルダの形

```text
.
├── main.tf
└── modules/
    └── private-bucket/
        ├── README.md
        ├── main.tf
        ├── outputs.tf
        ├── variables.tf
        └── versions.tf
```

ファイルの名前が変わっても動きますが、この形にすると、ほかの人が探しやすくなります。

## 公開しないS3バケットのモジュール

### versions.tf：使えるバージョン

```hcl
terraform {
  required_version = ">= 1.7"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}
```

共通のモジュールでは、必要な一番低いバージョンを書きます。上まで細かく決めると、ほかのモジュールと一緒に使えなくなることがあります。

### variables.tf：外から決める値

```hcl
variable "name" {
  description = "バケットの名前"
  type        = string

  validation {
    condition     = length(var.name) >= 3 && length(var.name) <= 63
    error_message = "名前は3文字から63文字にしてください。"
  }
}

variable "tags" {
  description = "付けるタグ"
  type        = map(string)
  default     = {}
}
```

`validation` で、間違った値を早く止めます。変数は少なくしましょう。安全のために変えてほしくない設定は、変数にしません。

### main.tf：作るもの

```hcl
resource "aws_s3_bucket" "this" {
  bucket = var.name
  tags   = var.tags
}

resource "aws_s3_bucket_public_access_block" "this" {
  bucket                  = aws_s3_bucket.this.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id

  versioning_configuration {
    status = "Enabled"
  }
}
```

### outputs.tf：外に渡す値

```hcl
output "arn" {
  description = "バケットのARN"
  value       = aws_s3_bucket.this.arn
}
```

ほかの場所で本当に使う値だけを出します。

## モジュールを使う

一番上の `main.tf` に書きます。

```hcl
provider "aws" {
  region = "ap-northeast-1"
}

module "logs" {
  source = "./modules/private-bucket"

  name = "example-logs-20261231"
  tags = { Environment = "dev" }
}

output "logs_arn" {
  value = module.logs.arn
}
```

S3の名前は世界で1つだけです。自分の名前に変えてください。

```sh
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

## プロバイダーは外から渡す

リージョンやアカウントを決める `provider` は、**一番上のコードに書きます**。共通のモジュールの中には書きません。中に書くと、`count` や `for_each`、`depends_on` をモジュールに使えなくなります。

2つのリージョンを使うモジュールでは、必要な名前だけを決めます。

```hcl
terraform {
  required_providers {
    aws = {
      source                = "hashicorp/aws"
      version               = ">= 5.0"
      configuration_aliases = [aws.source, aws.backup]
    }
  }
}
```

使う側で、どのプロバイダーか渡します。

```hcl
module "copy" {
  source = "./modules/bucket-copy"

  providers = {
    aws.source = aws.tokyo
    aws.backup = aws.osaka
  }
}
```

## 今あるものをモジュールに移す

場所を変えただけなのに、Terraformは「古いものを消し、新しく作る」と考えます。`moved` で、同じものだと伝えます。

```hcl
moved {
  from = aws_s3_bucket.logs
  to   = module.logs.aws_s3_bucket.this
}
```

`plan` で、移動だけになっているか見ます。**削除や作り直しが出たら、`apply` しないでください。**

ほかの人も使うモジュールでは、`moved` をすぐに消さないほうが安全です。まだ古い版の人がいると、消した後に作り直しになることがあります。詳しくは[movedの記事](/blog/terraform-moved-blocks-for-infrastructure-refactoring-and-reorganization)で説明しています。

## バージョンを決める

外のモジュールは、使う版を書きます。

### Terraform Registryの場合

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.8.1"
}
```

これは書き方の例です。新しく使うときは、Registryで今の版を確かめます。

### Gitの場合

`version` は使えません。`ref` にタグかコミットを書きます。

```hcl
module "bucket" {
  source = "git::https://example.com/modules.git//private-bucket?ref=v1.2.0"
}
```

`.terraform.lock.hcl` が記録するのは、プロバイダーの版です。**モジュールの版は記録しません。** だから自分で決める必要があります。

## モジュールをテストする

`terraform test` はTerraform 1.6から使えます。下の `mock_provider` は1.7からです。本物のAWSに作らず、変数の使い方を確かめられます。

モジュールのフォルダに `name.tftest.hcl` を作ります。

```hcl
mock_provider "aws" {}

run "name_is_used" {
  command = plan

  variables {
    name = "example-test-bucket"
  }

  assert {
    condition     = aws_s3_bucket.this.bucket == "example-test-bucket"
    error_message = "バケットの名前が違います。"
  }
}
```

```sh
cd modules/private-bucket
terraform init
terraform test
```

`command = plan` を書かないと、最初の設定では `apply` を使います。モックのないテストでは、**本物のものを作って料金がかかる**ことがあるので注意してください。

モックでは、AWSの権限や、名前がもう使われているかまでは分かりません。大事なモジュールは、試すためのアカウントでも確かめます。

## よくある失敗

- **変数が多すぎる**：元の部品を直接書くほうが簡単になる
- **モジュールの中にモジュールを重ねる**：公式も、1段の平らな形をすすめている
- **AWS、Google Cloud、Azureを1つで作ろうとする**：できることが違うので、クラウドごとに作る
- **1つに全部入れる**：小さな変更でも影響が大きくなる
- **出力に秘密の値を入れる**：`sensitive = true` でもstateには残ることがある

## よくある質問

### モジュールを分けると、stateも分かれますか？

いいえ。同じ場所から使うモジュールは、同じstateに入ります。stateを分けるには、`apply` する場所を分けます。

### すべて別のGitリポジトリにしますか？

最初は同じリポジトリで十分です。多くのチームが使い、別々に版を上げたいときに分けます。

### 公開されているモジュールを使ってもよいですか？

使えます。作られるもの、必要な権限、更新の様子を見て、版を決めて使いましょう。

## まとめ

- いつも一緒に作る組み合わせだけをまとめる
- 変数は少なく、安全な設定は中で決める
- プロバイダーは外から渡す
- 場所を変えるときは `moved` を使う
- 版を決め、テストしてから広げる

## 参考にした資料

- [Terraform公式：標準のフォルダの形](https://developer.hashicorp.com/terraform/language/modules/develop/structure)
- [Terraform公式：モジュールの組み合わせ方](https://developer.hashicorp.com/terraform/language/modules/develop/composition)
- [Terraform公式：モジュールとプロバイダー](https://developer.hashicorp.com/terraform/language/modules/develop/providers)
- [Terraform公式：movedで直す](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
- [Terraform公式：テスト](https://developer.hashicorp.com/terraform/language/tests)

※内容は2026年12月に確認しました。バージョンで機能が変わることがあるので、使う前に公式ページで確かめてください。
