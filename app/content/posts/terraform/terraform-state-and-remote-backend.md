---
category: terraform
cover: /static/images/covers/terraform-state.png
date: 2026-07-25
lang: ja
slug: terraform-state-and-remote-backend
summary: Terraformのstateとは何か、チームで安全に置く方法を説明します。S3のuse_lockfile、GCS、Azureの設定、移し方、ロックの直し方も分かります。
title: Terraformのstate管理入門｜S3・GCS・Azureの設定とロック
seo_title: Terraformのstate管理入門｜S3・GCS・Azureの設定とロック
description: Terraformのstate管理入門。S3はDynamoDBを使わないuse_lockfile、Google Cloud Storage、Azure Blobの設定例、stateの分け方、移行の手順、ロックが外れないときの直し方を説明します。
seo_description: Terraformのstate管理入門。S3はDynamoDBを使わないuse_lockfile、Google Cloud Storage、Azure Blobの設定例、stateの分け方、移行の手順、ロックが外れないときの直し方を説明します。
---

stateは、Terraformが「何を作ったか」を覚えておくファイルです。

1人の練習なら、パソコンの中で大丈夫です。**2人以上で使うなら、S3などに置き、同時に変えられないようにロックします。**

AWSの古い記事では、ロックにDynamoDBを使っています。今はS3だけでできます。

## stateは何をしている？

コードに `aws_s3_bucket.app` と書いても、それがAWSのどのバケットかは、コードだけでは分かりません。stateが、この2つをつなぎます。

| あるもの | 役割 |
| :--- | :--- |
| コード | こうしたい、という形 |
| state | 前に作ったものの記録 |
| クラウド | 今、本当にあるもの |

`terraform plan` は、この3つを比べます。stateがなくなると、Terraformは「まだ何も作っていない」と思い、もう一度作ろうとします。

## パソコンに置くと困ること

- ほかの人が同じstateを使えない
- 2人が同時に変えると、記録が壊れる
- パソコンが壊れると、なくなる
- **パスワードなどが、読める形で入ることがある**

Gitに入れるのも危険です。履歴に秘密の値が残り、ロックもできません。

`.gitignore` に入れておきます。

```text
.terraform/
*.tfstate
*.tfstate.*
*.tfvars
tfplan
```

`.terraform.lock.hcl` は消さず、Gitに入れてください。

## AWS：S3に置く

```hcl
terraform {
  required_version = ">= 1.11"

  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "app/production/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

`use_lockfile = true` にすると、作業中だけ `terraform.tfstate.tflock` というファイルができます。これがあると、ほかの人は変えられません。

必要な権限は次の通りです。

| 相手 | 権限 |
| :--- | :--- |
| バケット | `s3:ListBucket` |
| stateのファイル | `s3:GetObject`、`s3:PutObject` |
| `.tflock` のファイル | 上の2つと `s3:DeleteObject` |

### DynamoDBから変える

`dynamodb_table` は古い方法で、これからなくなる予定です。次の順番で変えます。

1. 全員のTerraformを1.11以上にする
2. `use_lockfile = true` を足し、`dynamodb_table` も残す
3. `terraform init -reconfigure` をして、`plan` を確かめる
4. 全員とCIが新しい設定になったら、`dynamodb_table` を消す
5. もう一度 `init` し、使わないテーブルを片付ける

2つを一緒に使える間に、全員を移すのが安全です。

## Google Cloud：Cloud Storageに置く

```hcl
terraform {
  backend "gcs" {
    bucket = "example-terraform-state"
    prefix = "app/production"
  }
}
```

ロックは最初から使えます。別のテーブルはいりません。

## Azure：Blob Storageに置く

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "terraform-state"
    storage_account_name = "examplestate001"
    container_name       = "tfstate"
    key                  = "app/production.tfstate"
    use_azuread_auth     = true
  }
}
```

こちらも、Blobの機能でロックします。`use_azuread_auth` を使うと、長いアクセスキーの代わりに、Microsoft Entra IDでログインできます。

## 置き場所は先に作る

stateを置くバケットを、同じstateで管理しようとすると、順番に困ります。まだない場所には置けないからです。

小さなチームなら、**バケットだけは別の小さなコードで作る**のが簡単です。作るときは、次の4つをします。

- 公開をすべて止める
- バージョニングをオンにする
- 暗号化する
- 読める人とCIを少なくする

バージョニングがあれば、間違えたときに前のstateに戻せます。

## backendでは変数を使えない

`backend` の中に `var.bucket` とは書けません。変えたいときは、ファイルで渡します。

```hcl
# production.s3.tfbackend
bucket = "example-terraform-state"
key    = "app/production/terraform.tfstate"
region = "ap-northeast-1"
```

```sh
terraform init -backend-config=production.s3.tfbackend
```

秘密の値は、このファイルに書きません。

## stateを分ける

全部を1つのstateに入れると、`plan` が遅くなり、1回の間違いも大きくなります。

| 分け方 | 例 |
| :--- | :--- |
| 環境 | 開発、本番 |
| 変わる速さ | ネットワークはゆっくり、アプリは毎日 |
| 担当 | 共通のチーム、アプリのチーム |

最初から細かく分けすぎると、つなぐのが大変です。**まず本番と開発を分けましょう。**

### 別のstateの値を使う

ネットワークのIDをアプリで使うなら、2つの方法があります。

- SSM Parameter Storeなどに置き、アプリが読む
- `terraform_remote_state` で、別のstateの `output` を読む

2つ目は簡単ですが、stateのファイル全体を読む権限が必要です。秘密の値があるなら、1つ目が向いています。

## パソコンから移す

1. `terraform.tfstate` のコピーを安全な所に置く
2. `backend` を書く
3. 次のコマンドを実行する

```sh
terraform init -migrate-state
terraform state list
terraform plan
```

`plan` で「変わるものがない」なら成功です。前のファイルは、確かめた後に消します。

## stateを直すとき

JSONのファイルを、手で直さないでください。目的に合う方法があります。

| したいこと | 方法 |
| :--- | :--- |
| 名前を変えた | `moved` ブロック |
| 今あるものを入れる | `import` ブロック |
| 実物は残し、管理だけやめる | `removed` ブロック |
| 中を見る | `terraform state list`、`state show` |

ブロックで書けば、ほかの人がプルリクエストで確認できます。

```hcl
moved {
  from = aws_s3_bucket.old_name
  to   = aws_s3_bucket.app
}

removed {
  from = aws_s3_bucket.legacy

  lifecycle {
    destroy = false
  }
}
```

`moved` と `removed` は、別のリソースの例です。使うほうだけ書いてください。

## ロックが外れないとき

`Error acquiring the state lock` と出たら、エラーの中の `Who` と `Created` を見ます。

1. その人やCIが、今動いていないか聞く
2. 動いていれば、終わるまで待つ
3. 止まっていると確かめたら、エラーに出たIDで外す

```sh
terraform force-unlock LOCK_ID
```

**動いている間に外すと、stateが壊れることがあります。** `-lock=false` で進めるのも、普通は使いません。

## よくある質問

### stateは暗号化されますか？

S3などに置くときに暗号化できます。でも、読む権限がある人には中身が見えます。Terraformにはファイル全体を自分で暗号化する機能がなく、OpenTofuにはあります。

### ワークスペースで本番と開発を分けてもよいですか？

できますが、同じ場所と同じ権限を使います。本番を守りたいなら、フォルダもアカウントも分けるほうが安全です。

### stateをなくしたらどうなりますか？

クラウドのものは残っています。バージョンから戻すか、`import` で入れ直します。詳しくは[stateのバックアップと戻し方](/blog/terraform-state-backup-as-your-plan-b-disaster-recovery-strategies-for-multi-clo)を見てください。

## まとめ

- チームではstateをS3、GCS、Azureに置く
- S3では `use_lockfile = true` を使う
- バージョニングをオンにし、読める人を少なくする
- 手で直さず、`moved`、`import`、`removed` を使う

## 参考にした資料

- [Terraform公式：state](https://developer.hashicorp.com/terraform/language/state)
- [Terraform公式：S3バックエンド](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform公式：GCSバックエンド](https://developer.hashicorp.com/terraform/language/backend/gcs)
- [Terraform公式：Azureバックエンド](https://developer.hashicorp.com/terraform/language/backend/azurerm)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
