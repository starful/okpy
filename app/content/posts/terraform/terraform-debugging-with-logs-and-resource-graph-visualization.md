---
title: 'Terraform デバッグ実践ガイド：ログと依存関係グラフで問題を可視化する'
date: 2026-10-12
category: terraform
slug: terraform-debugging-with-logs-and-resource-graph-visualization
summary: Terraformのエラーを、init・plan・applyのどこで起きたかから切り分ける方法を紹介します。よくあるエラーの直し方、TF_LOGのログ、依存関係のグラフ、stateのロックの扱いを説明します。
lang: ja
description: Terraformのエラーを、init・plan・applyのどこで起きたかから切り分ける方法を紹介します。よくあるエラーの直し方、TF_LOGのログ、依存関係のグラフ、stateのロックの扱いを説明します。
seo_description: Terraformのエラーを、init・plan・applyのどこで起きたかから切り分ける方法を紹介します。よくあるエラーの直し方、TF_LOGのログ、依存関係のグラフ、stateのロックの扱いを説明します。
cover: /static/images/covers/terraform-debugging.png
---

Terraform でエラーが出たときは、いきなり細かいログを見るより、**どの段階で止まったか**を先に確かめるほうが早く直せます。この記事では、よくあるエラーの直し方と、ログ、依存関係のグラフ、state を使った調べ方を順番に説明します。

コマンドと設定は、2026 年 12 月に公式ドキュメントで確認しました。

## 最初に見るところ

| 止まった段階 | よくある原因 | 最初にすること |
| :--- | :--- | :--- |
| `init` | プロバイダーのバージョン、保存先の設定 | エラーに出たバージョンの条件を見る |
| `validate`、`plan` | 書き間違い、型の違い、循環する参照 | エラーに出たファイルと行を見る |
| `apply` | 権限不足、クラウド側の制限、名前の重複 | クラウドが返したメッセージを読む |

エラーの文章には、ファイル名、行番号、リソースの名前が出ます。まずそこを読み、次の順番で確かめます。

```bash
terraform fmt -check
terraform validate
terraform plan
```

`fmt` は書き方、`validate` は設定の中身の矛盾、`plan` は実際に何が変わるかを確認します。`validate` はクラウドの状態までは見ないので、通っても `apply` で失敗することがあります。

## よくあるエラーと直し方

### プロバイダーのバージョンが合わない

使っているモジュールと自分の設定で、バージョンの条件が合わないときに起きます。どこがどのプロバイダーを求めているかは、次のコマンドで見られます。

```bash
terraform providers
```

条件を直したら、`terraform init -upgrade` を実行します。`.terraform.lock.hcl` が変わるので、**変更を確認してから Git に入れて**ください。メジャーバージョンが上がるときは、先にプロバイダーの移行ガイドを読みます。

### 型が合わない

数字を求める変数に、文字を渡したときなどに起きます。変数に条件を付けておくと、早い段階で気づけます。

```hcl
variable "environment" {
  type = string

  validation {
    condition     = contains(["dev", "stg", "prod"], var.environment)
    error_message = "environment は dev、stg、prod のどれかにしてください。"
  }
}
```

### 循環している（Error: Cycle）

A が B を、B が A を参照していると、どちらを先に作るか決められません。セキュリティグループどうしの参照でよく起きます。AWS なら、グループを先に 2 つ作り、ルールを別のリソースに分けると解決できます。

```hcl
resource "aws_security_group" "app" {
  name   = "app"
  vpc_id = var.vpc_id
}

resource "aws_security_group" "db" {
  name   = "db"
  vpc_id = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "db_from_app" {
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.app.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}
```

### 権限が足りない

`AccessDenied` や `403` は、多くの場合、Terraform ではなくクラウドの権限の問題です。エラーに出た操作の名前を、実行しているロールに許可します。急いで管理者の権限を付けないでください。Google Cloud では、API が有効になっていないときにも `403` が出ます。

### 作り直しになってしまう

`plan` に `-/+` や `forces replacement` と出たら、**いまのリソースを消して作り直す**という意味です。データベースやストレージなら、データが消えるおそれがあります。`apply` の前に、どの項目が原因かを確認してください。名前を変えただけなら、`moved` ブロックで作り直しを避けられます。

```hcl
moved {
  from = aws_instance.web
  to   = aws_instance.app
}
```

## TF_LOG でくわしいログを見る

メッセージだけで原因が分からないときに使います。

```bash
export TF_LOG=DEBUG
export TF_LOG_PATH=./terraform-debug.log
terraform plan
```

ログの細かさは、`TRACE`、`DEBUG`、`INFO`、`WARN`、`ERROR` の順に少なくなります。`TF_LOG_PATH` だけを設定しても、`TF_LOG` がなければログは出ません。

本体とプロバイダーのログは、分けて出せます。

| 変数 | 出るログ | 使う場面 |
| :--- | :--- | :--- |
| `TF_LOG` | 全部 | どちらの問題か分からない |
| `TF_LOG_CORE` | Terraform 本体 | 依存関係や計画の作り方を調べる |
| `TF_LOG_PROVIDER` | プロバイダー | クラウドとのやり取りを調べる |

調べ終わったら、元に戻します。

```bash
unset TF_LOG TF_LOG_PATH TF_LOG_CORE TF_LOG_PROVIDER
```

**ログには、パスワードやトークンなどの秘密の情報が入ることがあります**。Git に入れず、人に渡す前に中身を確認し、使い終わったら消してください。

## 依存関係をグラフで見る

リソースの順番やつながりが分からないときは、`terraform graph` を使います。画像にするには、Graphviz の `dot` コマンドが必要です。

```bash
terraform graph | dot -Tsvg > graph.svg
```

何も付けないと、リソースの依存関係だけを簡単にしたグラフが出ます。実際の操作に近いグラフが必要なら、`-type` を付けます。

```bash
terraform graph -type=plan | dot -Tsvg > plan.svg
```

循環を探すときは、`-type` と一緒に `-draw-cycles` を使います。循環している線に色が付きます。

```bash
terraform graph -type=plan -draw-cycles | dot -Tsvg > cycle.svg
```

グラフで分かるのは、**設定の中のつながり**です。権限不足や通信の失敗は、グラフには出ません。

## 式の結果を確かめる

`for_each` や関数の結果が思ったものと違うときは、`terraform console` で試せます。

```bash
terraform console
```

```text
> toset(["dev", "stg", "prod"])
> cidrsubnet("10.0.0.0/16", 8, 1)
```

ここで式を試すだけなら、クラウドのリソースは変わりません。

## state の問題を調べる

state は、設定と実際のリソースを結びつける記録です。次のコマンドは、見るだけなので安全に使えます。

```bash
terraform state list
terraform state show 'aws_instance.web'
```

### 実際の状態とずれている

クラウドの画面で直接変更すると、記録とずれます。次のコマンドで、ずれだけを確認できます。

```bash
terraform plan -refresh-only
```

残したい変更なら、設定ファイルにも書きます。残したくない変更なら、ふつうの `plan` で元に戻る内容を確認してから `apply` します。

### すでにあるリソースを管理に入れる

`import` ブロックを使うと、`plan` で内容を確認してから取り込めます。

```hcl
import {
  to = aws_s3_bucket.logs
  id = "my-existing-log-bucket"
}
```

取り込んだあとに `plan` で差が出るなら、設定ファイルが実際の状態と合っていません。

### ロックが外れない

`Error acquiring the state lock` は、ほかの人や CI が同じ state を使っているときに出ます。まず、エラーに出た実行者と時刻を見て、**本当に終わっているか**を確認します。止まったままだと分かったときだけ、ロックを外します。

```bash
terraform force-unlock LOCK_ID
```

動いている途中で外すと、2 つの作業が同時に state を書き換え、記録が壊れるおそれがあります。

S3 に state を置いている場合、**DynamoDB を使うロックは非推奨**になりました。今は、S3 だけでロックできます。

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "prod/terraform.tfstate"
    region       = "ap-northeast-1"
    use_lockfile = true
  }
}
```

設定を変えたら、`terraform init -reconfigure` が必要です。保存先そのものを移すときは `terraform init -migrate-state` を使います。どちらも、先に state のバックアップを取ってください。

## -target は一時的にだけ使う

`-target` を付けると、一部のリソースだけを計画できます。

```bash
terraform plan -target=module.network
```

大きな構成で原因をしぼるときに便利ですが、**ふだんの作業には使いません**。一部だけを変えると、残りとのずれに気づきにくくなります。使ったあとは、必ず何も付けない `plan` で全体を確認します。毎回必要になるなら、構成を分けることを考えてください。

## よくある質問

### 前は動いていたのに、急にエラーになりました

`.terraform.lock.hcl` の変更、クラウドの権限、画面での直接の変更を順番に確認します。ロックファイルを Git に入れておくと、プロバイダーが変わったかどうかがすぐに分かります。

### apply が途中で失敗しました。元に戻りますか

自動では戻りません。成功した分は作られたまま、state にも記録されます。原因を直してから、もう一度 `plan` で残りの内容を確認し、`apply` します。

### HCP Terraform で動かしている場合、ログはどこですか

手元の環境変数は、HCP Terraform 側の実行には効きません。ワークスペースの環境変数に `TF_LOG` を設定し、実行画面のログで確認します。

## まとめ

**どの段階で止まったかを見る、エラーの文章を読む、必要ならログとグラフを見る**。この順番で調べます。state を変える操作と `force-unlock` は、最後の手段にしてください。

## 参考にした公式資料

- [Terraform のデバッグ（ログ）](https://developer.hashicorp.com/terraform/internals/debugging)
- [terraform graph](https://developer.hashicorp.com/terraform/cli/commands/graph)
- [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
- [S3 バックエンドとロック](https://developer.hashicorp.com/terraform/language/backend/s3)
- [terraform force-unlock](https://developer.hashicorp.com/terraform/cli/commands/force-unlock)
- [トラブルシューティングの手順](https://developer.hashicorp.com/terraform/tutorials/configuration-language/troubleshooting-workflow)
