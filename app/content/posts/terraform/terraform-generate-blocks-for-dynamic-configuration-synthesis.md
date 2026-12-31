---
title: Terraformのコードを自動で作る方法｜dynamic・import・query
date: 2026-10-01
category: terraform
slug: terraform-generate-blocks-for-dynamic-configuration-synthesis
summary: Terraformにgenerateブロックはありません。dynamic、for_each、-generate-config-out、terraform queryの使い分けを説明します。
lang: ja
cover: /static/images/covers/terraform-generate.png
seo_title: Terraformのコードを自動で作る方法｜dynamic・import・query
description: Terraform本体にgenerateブロックはなく、TerragruntやTerramateの機能です。同じ設定をくり返すfor_eachとdynamic、今ある資源からコードを作るimportとterraform query、終わったCDKTFの代わりまで、公式資料をもとに説明します。
seo_description: Terraform本体にgenerateブロックはなく、TerragruntやTerramateの機能です。同じ設定をくり返すfor_eachとdynamic、今ある資源からコードを作るimportとterraform query、終わったCDKTFの代わりまで、公式資料をもとに説明します。
---

最初に、大切なことを書きます。**Terraform本体に `generate` というブロックはありません。** これは、TerragruntやTerramateという別のツールの機能です。

Terraformだけでも、くり返しを減らしたり、今あるものからコードを作ったりできます。この記事では、どれを使えばよいかを説明します。

## したいことから選ぶ

| したいこと | 使うもの |
| :--- | :--- |
| 同じ資源をいくつか作る | `for_each` |
| 資源の中の設定をくり返す | `dynamic` |
| 今ある1つの資源をコードにする | `import` と `-generate-config-out` |
| 今あるたくさんの資源を探す | `terraform query` |
| いくつものフォルダに同じファイルを作る | Terragrunt、Terramate |

まず `for_each` とモジュールで足りないか考えましょう。ツールを増やすのは、その後です。

## for_each：同じ資源をいくつか作る

```hcl
variable "buckets" {
  type = map(object({
    owner = string
  }))
}

resource "aws_s3_bucket" "team" {
  for_each = var.buckets

  bucket = each.key
  tags = {
    Owner = each.value.owner
  }
}
```

`count` は番号で覚えます。真ん中の1つを消すと、後ろの番号がずれて、作り直しになることがあります。名前で覚える `for_each` のほうが安全です。

`for_each` のキーに、作ってみないと分からない値（新しい資源のIDなど）は使えません。

## dynamic：中の設定をくり返す

資源の中に、同じ形のブロックがいくつも必要なときに使います。

```hcl
variable "lifecycle_rules" {
  type = map(object({
    prefix = string
    days   = number
  }))
}

resource "aws_s3_bucket_lifecycle_configuration" "logs" {
  bucket = aws_s3_bucket.team["example-logs"].id

  dynamic "rule" {
    for_each = var.lifecycle_rules

    content {
      id     = rule.key
      status = "Enabled"

      filter {
        prefix = rule.value.prefix
      }

      expiration {
        days = rule.value.days
      }
    }
  }
}
```

`dynamic "rule"` の中では、`rule.key` と `rule.value` で値を取ります。

**使いすぎると、読みにくくなります。** 公式も、使いすぎに注意しています。2つか3つなら、そのまま書くほうが分かりやすいです。

`lifecycle` や `provisioner` は、`dynamic` では作れません。

## 今ある資源からコードを作る

画面で作った資源を、Terraformで管理したいときです。Terraform 1.5から使えます。

`import.tf` を作ります。

```hcl
import {
  to = aws_s3_bucket.photos
  id = "example-photos"
}
```

```sh
terraform plan -generate-config-out=generated.tf
```

`generated.tf` に、`resource` のコードができます。

1. 同じ名前のファイルがあるとエラーになる。新しい名前を使う
2. いらない設定や、決まっている値を消す
3. パスワードなどが入っていないか見る
4. もう一度 `terraform plan` をして、**作り直しや削除がないこと**を見る
5. `terraform apply` で取り込む

この機能は、公式ではまだ「実験的」と書かれています。できたコードを、そのまま使わないでください。

## terraform query：たくさんの資源を探す

Terraform 1.14からの機能です。まだTerraformで管理していない資源を探せます。

`search.tfquery.hcl` を作ります。

```hcl
list "aws_instance" "running" {
  provider = aws
  limit    = 50

  config {
    region = "ap-northeast-1"

    filter {
      name   = "instance-state-name"
      values = ["running"]
    }
  }
}
```

```sh
terraform query
terraform query -generate-config-out=found.tf
```

1つ目は、見つけたものを見せるだけです。2つ目は、`resource` と `import` のコードも作ります。必要なものだけを自分のファイルに移してから、`plan` で確かめます。

どの資源を探せるかは、プロバイダーと版で違います。

## Terragruntのgenerate

Terragruntの `generate` は、**動かす前にファイルを書く**機能です。`provider` の設定を、たくさんのフォルダに同じように入れるときに使います。

```hcl
generate "provider" {
  path      = "provider.tf"
  if_exists = "overwrite_terragrunt"
  contents  = <<EOF
provider "aws" {
  region = "ap-northeast-1"
}
EOF
}
```

これは `terragrunt.hcl` に書きます。`.tf` ファイルに書くとエラーです。

`overwrite_terragrunt` は、Terragruntが作ったファイルだけを上書きします。`overwrite` にすると、自分で書いたファイルも消えることがあります。

Terramateにも、`generate_hcl` という似た機能があります。できたファイルをGitに入れ、変わった所をレビューする使い方です。

## CDKTFは、もう使わない

PythonやTypeScriptからTerraformの設定を作る「CDK for Terraform（CDKTF）」は、2025年12月10日に終わりました。GitHubも、読むだけの状態です。

- AWSだけなら、AWS CDK
- いくつかのクラウドなら、Pulumi
- Terraformを続けるなら、HCLに直す

CDKTFには、`cdktf synth --hcl` でHCLを出す機能があります。今のコードがある人は、これを使って移す方法を先に調べてください。

## stateを一緒に見る

名前を変えたり、`count` から `for_each` に変えたりすると、Terraformは「消して作る」と考えることがあります。`moved` で、同じものだと伝えます。

```hcl
moved {
  from = aws_s3_bucket.logs
  to   = aws_s3_bucket.team["example-logs"]
}
```

S3にstateを置くときのロックは、今は `use_lockfile = true` を使います。DynamoDBを使う方法は、これからなくなる予定です。詳しくは[stateとバックエンドの説明](/blog/terraform-state-and-remote-backend)を見てください。

## よくある質問

### 自動で作ったコードをGitに入れますか？

`-generate-config-out` で作ったものは、直してからGitに入れます。Terragruntが毎回作るファイルは、普通は入れません。チームで1つに決めましょう。

### dynamicで、設定を付けないこともできますか？

できます。`for_each = var.enabled ? [1] : []` と書くと、必要なときだけ付きます。

### AIにTerraformを書いてもらうのと、どう違いますか？

`-generate-config-out` は、本当にある資源の設定を読みます。AIは、ない設定を書くことがあります。どちらも、最後は `terraform plan` と人の確認が必要です。

## まとめ

- `generate` は、Terraform本体の機能ではない
- くり返しは、まず `for_each` とモジュール
- 今ある資源は、`import` か `terraform query` でコードにする
- 作った後は、`plan` で作り直しがないか見る

## 参考にした資料

- [Terraform公式：dynamic](https://developer.hashicorp.com/terraform/language/expressions/dynamic-blocks)
- [Terraform公式：コードを作る](https://developer.hashicorp.com/terraform/language/import/generating-configuration)
- [Terraform公式：まとめて取り込む](https://developer.hashicorp.com/terraform/language/import/bulk)
- [Terragrunt公式：ブロック](https://docs.terragrunt.com/reference/hcl/blocks/)
- [Terramate公式：コードを作る](https://terramate.io/docs/cli/code-generation)
- [CDK for Terraform（終了のお知らせ）](https://github.com/hashicorp/terraform-cdk)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
