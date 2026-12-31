---
title: Terraform stateのバックアップと戻し方｜消えたときの復旧手順
date: 2026-11-16
category: terraform
slug: terraform-state-backup-as-your-plan-b-disaster-recovery-strategies-for-multi-clo
summary: Terraformのstateが消えた、壊れたときに戻す方法を説明します。S3のバージョニング、別リージョンへのコピー、importで作り直す手順が分かります。
cover: /static/images/covers/terraform-state-recovery.png
lang: ja
seo_title: Terraform stateのバックアップと戻し方｜消えたときの復旧手順
description: Terraform stateのバックアップと復旧の手順。S3のバージョニングで前の版に戻す方法、別リージョンや別クラウドへのコピー、バックアップがないときにimportで作り直す方法、練習のしかたを説明します。
seo_description: Terraform stateのバックアップと復旧の手順。S3のバージョニングで前の版に戻す方法、別リージョンや別クラウドへのコピー、バックアップがないときにimportで作り直す方法、練習のしかたを説明します。
---

Terraformのstateが消えても、**クラウドのサーバーやデータベースは消えません。** 消えたのは、Terraformの記録だけです。

だから、あわてて `apply` しないでください。同じものをもう一度作ろうとします。まず全員の作業を止め、記録を戻します。

## 今すぐ困っている人へ

1. `apply` とCIを止める
2. 今のstateのコピーを取る（壊れていても取る）
3. 前のバージョンを探す
4. 前のバージョンを戻す
5. `terraform plan` で、変わるものがないか見る

バージョニングをオンにしていれば、多くの場合は前の版に戻せます。

## 用意するバックアップ

| 守る方法 | 防げること |
| :--- | :--- |
| バージョニング | 間違えて消した、上書きした |
| 別のリージョンにコピー | 1つのリージョンが止まった |
| 別のアカウントにコピー | アカウントを取られた、大きな間違い |
| コードをGitに置く | 何を作ったか分からなくなる |

**最初の1つは、必ずします。** ほかは、止まると困る大きさで決めます。

## S3でバージョニングをオンにする

```hcl
resource "aws_s3_bucket" "state" {
  bucket = "example-terraform-state"

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "state" {
  bucket = aws_s3_bucket.state.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "state" {
  bucket                  = aws_s3_bucket.state.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

オンにする前の版は、残っていません。早めにオンにしましょう。

使う側では、ロックも入れます。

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

DynamoDBのロックは古い方法です。今は `use_lockfile` を使います。

Google Cloud Storageにも、同じようなバージョンの機能があります。Azure Blob Storageでは、バージョニングと「論理的な削除」をオンにします。

## 前の版に戻す

### 版の一覧を見る

```sh
aws s3api list-object-versions \
  --bucket example-terraform-state \
  --prefix app/terraform.tfstate \
  --query 'Versions[].[VersionId,LastModified,Size,IsLatest]' \
  --output table
```

急に小さくなった版があれば、その1つ前が正しいかもしれません。

### 取り出して中を確かめる

```sh
aws s3api get-object \
  --bucket example-terraform-state \
  --key app/terraform.tfstate \
  --version-id VERSION_ID \
  old.tfstate

terraform state list -state=old.tfstate
```

このファイルには、パスワードが入っていることがあります。使った後は消してください。

### 同じ場所にコピーする

```sh
aws s3api copy-object \
  --bucket example-terraform-state \
  --key app/terraform.tfstate \
  --copy-source 'example-terraform-state/app/terraform.tfstate?versionId=VERSION_ID'
```

前の版が、新しい版としてもう一度置かれます。壊れた版も残るので、後で調べられます。

### 確かめる

```sh
terraform init -reconfigure
terraform plan
```

戻した版より後に作ったものは、stateに入っていません。`plan` に「作る」と出たら、`apply` せず、次の `import` で入れます。

## state push を使うときの注意

`terraform state push` でも送れます。でも、2つの確認があります。

- `lineage` が違う：別のstateなので止まる
- `serial` が今のものより小さい：古いので止まる

これは、間違いを防ぐための確認です。**`-force` で通す前に、本当に正しいstateかをもう一度見ます。**

## バックアップがないとき

実物とコードが残っていれば、`import` で記録を作り直せます。

```hcl
import {
  to = aws_s3_bucket.app
  id = "example-app-files"
}

import {
  to = aws_db_instance.app
  id = "app-db"
}
```

1. コードの中のリソースを一覧にする
2. AWSの画面やCLIで、実物のIDを探す
3. `import` を書く
4. `terraform plan` を見る
5. 変わるものがなくなるまで直し、`apply` する

ネットワーク、データベース、サーバーの順に、少しずつ入れます。`random_password` のように、元の値を探せないものもあります。その場合は、値を新しくする作業が必要です。

コードもないなら、`terraform plan -generate-config-out=generated.tf` で、`import` からコードの下書きを作れます。

## 別のクラウドにもコピーする？

AWSのstateを、Google Cloudにも置く方法はあります。

```sh
umask 077
terraform state pull > app.tfstate
gcloud storage cp app.tfstate gs://example-state-backup/app/
rm app.tfstate
```

でも、多くのチームには**同じクラウドの別のリージョンと、別のアカウント**で十分です。

別のクラウドに置いても、AWSで作ったサーバーが、Google Cloudで動くわけではありません。stateには、AWSのIDが書いてあるだけです。別のクラウドで続けたいなら、そのためのコード、データ、stateを別に用意します。

また、コピーする場所が増えると、秘密を守る場所も増えます。

## 被害を小さくする

- 本番と開発のstateを分ける
- ネットワークとアプリも分ける
- `apply` はCIの1か所から行う
- データベースに `prevent_destroy` を付ける
- stateを消せる権限を、普通の人に出さない

1つのstateが小さいほど、戻す仕事も小さくなります。

## 年に2回、練習する

練習用のstateで、次のことを試します。

1. 小さなS3バケットをTerraformで作る
2. stateのファイルを消す
3. この記事の手順で戻す
4. `plan` で変わるものがないと確かめる
5. かかった時間と、困った所を書く

**戻したことがないバックアップは、使えるか分かりません。**

## よくある質問

### terraform.tfstate.backup があれば大丈夫ですか？

それは、パソコンに置くときにできる1つ前の版です。同じパソコンにあるので、パソコンが壊れると一緒になくなります。

### 何日分残せばよいですか？

決まった答えはありません。変わる回数と、間違いに気づくまでの時間で決めます。古い版にも秘密が入るので、ずっと残すのもよくありません。

### ロックのファイルも戻しますか？

いいえ。`.tflock` は作業中だけのものです。古いロックが残ったら、だれも作業していないと確かめて `terraform force-unlock` を使います。

## まとめ

- stateが消えても、実物は残っている。まず `apply` を止める
- バージョニングを必ずオンにする
- 前の版をコピーし、`plan` で確かめる
- バックアップがなければ、`import` で作り直す

## 参考にした資料

- [Terraform公式：S3バックエンド](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform公式：state push](https://developer.hashicorp.com/terraform/cli/commands/state/push)
- [Terraform公式：import](https://developer.hashicorp.com/terraform/language/import)
- [AWS公式：前の版に戻す](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RestoringPreviousVersions.html)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
