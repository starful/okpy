---
category: terraform
cover: /static/images/covers/terraform-aws-provider.png
date: 2026-07-18
lang: ja
slug: terraform-aws-provider-basics
summary: TerraformでAWSに小さなS3バケットを作り、変え、消すまでを説明します。認証、バージョン、stateの置き場所、よくあるエラーも分かります。
title: Terraform AWS Provider入門｜最初の設定からS3作成・削除まで
seo_title: Terraform AWS Provider入門｜最初の設定からS3作成・削除まで
description: Terraform AWS Provider入門。安全な認証、バージョン6の設定、S3バケットを作って消すまでの流れ、planの読み方、S3のstateロック、importの方法、よくあるエラーの直し方を説明します。
seo_description: Terraform AWS Provider入門。安全な認証、バージョン6の設定、S3バケットを作って消すまでの流れ、planの読み方、S3のstateロック、importの方法、よくあるエラーの直し方を説明します。
---

AWS Providerは、TerraformがAWSに「作る」「変える」「消す」と伝えるための部品です。

この記事では、**S3バケットを1つ作り、変え、消す**ところまで進めます。サーバーを作らないので、小さく試せます。

## 用意するもの

- Terraform
- AWS CLI
- 練習用のAWSアカウント
- 練習に必要な分だけの権限

会社の本番アカウントでは練習しないでください。

## 認証：鍵をコードに書かない

AWS Providerは、AWS CLIと同じログインの情報を使えます。IAM Identity Centerを使う会社なら、次のようにログインします。

```sh
aws configure sso
aws sso login --profile practice
export AWS_PROFILE=practice
aws sts get-caller-identity
```

最後のコマンドで、**思っていたアカウント番号か**を見ます。違うアカウントに作る事故を防げます。

`access_key` や `secret_key` を `.tf` に書かないでください。Gitに入ると、後から消しても履歴に残ります。

## 最初のコード

`main.tf` というファイルを作ります。

```hcl
terraform {
  required_version = ">= 1.11"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "ap-northeast-1"

  default_tags {
    tags = {
      Project   = "terraform-practice"
      ManagedBy = "terraform"
    }
  }
}

resource "aws_s3_bucket" "practice" {
  bucket_prefix = "tf-practice-"
}

resource "aws_s3_bucket_public_access_block" "practice" {
  bucket                  = aws_s3_bucket.practice.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "bucket_name" {
  value = aws_s3_bucket.practice.bucket
}
```

| 部分 | 役割 |
| :--- | :--- |
| `required_providers` | 使う部品とバージョン |
| `provider` | リージョンと、全部に付けるタグ |
| `resource` | 作るもの |
| `output` | 最後に見せる値 |

S3の名前は、世界でほかの人と同じにできません。`bucket_prefix` を使うと、後ろに違う文字を付けてくれます。

## 作る、変える、消す

```sh
terraform init
terraform fmt
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
```

1. `init`：AWS Providerを取ってくる
2. `fmt`：形を整える
3. `validate`：書き方の間違いを見る
4. `plan`：何が変わるかを見る
5. `apply`：本当に変える

`plan` の記号を必ず見ます。

| 記号 | 意味 |
| :--- | :--- |
| `+` | 作る |
| `~` | 変える |
| `-` | 消す |
| `-/+` | **消して、作り直す** |

データベースに `-/+` が出たら、そのまま進めないでください。中のデータが消えることがあります。

練習が終わったら消します。

```sh
terraform destroy
```

## バージョンを決める

`~> 6.0` は、6の中の新しい版を使い、7にはしないという意味です。

`init` をすると `.terraform.lock.hcl` ができます。**このファイルはGitに入れます。** チームの全員が同じ版を使えるからです。

新しい版にするときは、次のようにします。

```sh
terraform init -upgrade
terraform plan
```

5から6のように大きな数字が変わるときは、公式の移行の説明を読み、開発環境で先に試します。

## リソースどうしをつなぐ

`aws_s3_bucket.practice.id` のように書くと、Terraformは「先にバケットを作る」と分かります。順番を自分で書く必要はありません。

`depends_on` は、このつながりが見えないときだけ使います。

## stateをS3に置く

Terraformは、作ったものを `terraform.tfstate` に覚えます。1人の練習ならパソコンの中でもよいですが、チームではS3に置きます。

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "practice/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

`use_lockfile` は、2人が同時に変えるのを防ぎます。Terraform 1.11から正式に使えます。**古い記事の `dynamodb_table` は、新しく使わないでください。** これからなくなる予定です。

stateには、パスワードなどが入ることがあります。Gitに入れず、見られる人を少なくします。詳しくは[stateの管理](/blog/terraform-state-and-remote-backend)を見てください。

## 別のリージョンに作る

バージョン6からは、リソースに `region` を書けます。

```hcl
resource "aws_s3_bucket" "osaka" {
  region        = "ap-northeast-3"
  bucket_prefix = "tf-practice-osaka-"
}
```

後から `region` を変えると作り直しになるので、最初に決めます。

## すでにあるものを入れる

画面で作ったS3なども、Terraformで管理できます。

```hcl
import {
  to = aws_s3_bucket.old
  id = "my-existing-bucket"
}
```

```sh
terraform plan -generate-config-out=generated.tf
```

できたコードを読み、いらない部分を直します。次の `plan` で「変わるものがない」状態にしてから、`apply` します。

## よくあるエラー

| エラー | 見る所 |
| :--- | :--- |
| `No valid credential sources found` | ログインと `AWS_PROFILE` |
| `ExpiredToken` | もう一度 `aws sso login` |
| `AccessDenied` | どの操作の権限がないか |
| `BucketAlreadyExists` | S3の名前を変える |
| `Error acquiring the state lock` | ほかの人が作業中か |

ロックのエラーで、すぐに `force-unlock` を使わないでください。まず、ほかの人やCIが動いていないか聞きます。

## よくある質問

### 画面で直してもよいですか？

次の `apply` で元に戻ることがあります。急いで直したときは、同じ内容をコードにも入れます。

### 練習でお金はかかりますか？

中身のない小さなS3なら、ほとんどかかりません。サーバー、データベース、NATゲートウェイは、置くだけで料金がかかります。

### フォルダはいつ分けますか？

本番と開発は、最初から分けます。同じコードを3回書くようになったら、モジュールを考えます。

## まとめ

- 鍵はコードに書かない
- 小さなS3で、`plan`、`apply`、`destroy` を練習する
- バージョンを決め、`.terraform.lock.hcl` をGitに入れる
- チームではS3と `use_lockfile` を使う

## 参考にした資料

- [AWSプロバイダーの説明](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform公式：S3バックエンド](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform公式：import](https://developer.hashicorp.com/terraform/language/import)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
