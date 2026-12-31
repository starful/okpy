---
title: 'Terraformによるマルチリージョンデプロイ戦略と実践パターン'
date: 2026-08-05
category: terraform
slug: terraform-multi-region-deployment-strategies-and-patterns
summary: 'グローバルにサービスを展開する場合、単一リージョンでの運用は可用性・レイテンシ・コンプライアンスの観点で限界があります。Terraformはクラウドリソースをコードとして宣言的に管理できるため、マルチリージョン構成の再現性と保守性を大きく高めます。本記事では、Terraformでマルチリージョンデプロイを設計・実…'
cover: /static/images/covers/terraform-multi-region.png
lang: ja
---

マルチリージョンは、東京と大阪のように、2つ以上の場所に同じ仕組みを作ることです。

Terraformでは、**リージョンごとにstateを分け、同じモジュールを使う**形がおすすめです。1つのリージョンで問題が起きても、もう1つを動かせます。

AWSプロバイダーのバージョン6からは、リソースに `region` を書けます。前より短い書き方ができるようになりました。

## 本当に2つのリージョンが必要？

| 目的 | 必要なもの |
| :--- | :--- |
| 1台が止まっても続ける | 1つのリージョンの中で、2つのゾーン |
| 大きな災害でも続ける | 2つのリージョン |
| 世界の人に早く見せる | まずCDN。足りなければ2つのリージョン |
| 決まった国にデータを置く | その国のリージョン |

2つにすると、料金も作業も増えます。多くの小さなサービスは、2つのゾーンとバックアップから始めれば十分です。

## 書き方は2つ

### リソースに region を書く

AWSプロバイダー6以上で使えます。少しだけ別のリージョンに作るときに便利です。

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "ap-northeast-1"
}

resource "aws_s3_bucket" "tokyo" {
  bucket = "example-app-tokyo"
}

resource "aws_s3_bucket" "osaka" {
  region = "ap-northeast-3"
  bucket = "example-app-osaka"
}
```

注意が2つあります。

- **後から `region` を変えると、リソースを作り直します。** データが消えることがあります
- IAMなど、世界で1つのものには使えません

### プロバイダーに名前を付ける

`alias` を使う前からの書き方です。今も使えます。別のAWSアカウントにも作るとき、モジュールに渡すときに向いています。

```hcl
provider "aws" {
  region = "ap-northeast-1"
}

provider "aws" {
  alias  = "osaka"
  region = "ap-northeast-3"
}

module "app_osaka" {
  source = "./modules/app"

  providers = {
    aws = aws.osaka
  }

  environment = "production"
}
```

すでに `alias` で動いているなら、急いで変える必要はありません。

## おすすめのフォルダ

```text
modules/
  app/
    main.tf
    variables.tf
    outputs.tf
live/
  tokyo/
    main.tf
    backend.tf
  osaka/
    main.tf
    backend.tf
  global/
    main.tf
    backend.tf
```

- `modules/app`：どちらでも使う部品
- `tokyo`、`osaka`：場所ごとに違う値
- `global`：DNSやIAMなど、1つだけのもの

`tokyo` で `apply` しても、`osaka` は変わりません。一度に両方を壊す事故を防げます。

## stateを分ける

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "app/osaka/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

`use_lockfile = true` は、2人が同時に変えるのを防ぎます。前に使われていた `dynamodb_table` は古い方法で、これからなくなる予定です。

stateを置くリージョンも止まるかもしれません。**大切なstateは、別のリージョンにもコピーします。** 災害のときに、読む場所を決めておきましょう。

## データはTerraformだけでは同じにならない

Terraformは、サーバーやデータベースを作ります。中のデータをいつも同じにする仕事は、別の機能です。

| データ | 使う機能の例 |
| :--- | :--- |
| S3のファイル | レプリケーション |
| Auroraのデータ | Global Database |
| DynamoDBのデータ | グローバルテーブル |
| コンテナのイメージ | ECRのレプリケーション |

コピーには遅れがあります。止まったときに、何分前のデータまで戻ってよいかを決めます。

## どの形で動かす？

| 形 | 料金 | 戻る速さ |
| :--- | :--- | :--- |
| バックアップだけ | 安い | 遅い |
| 小さく動かして待つ | 中くらい | 速い |
| 両方でいつも動かす | 高い | とても速い |

最初から両方で書き込む形にすると、同じデータを同時に変えたときの処理が難しくなります。まず「小さく動かして待つ」を考えましょう。

## 変えるときの順番

1. 開発環境で試す
2. 使う人が少ないリージョンで `plan` と `apply`
3. 動きと数字を見る
4. もう1つのリージョンに同じ版を出す

2つを同時に変えないでください。同じ間違いで、両方が止まることがあります。

## 切り替えの練習

作っただけでは、災害のときに使えません。半年に1回くらい、次のことを試します。

- DNSを変えて、もう1つのリージョンに送る
- データが読めるか、書けるかを見る
- かかった時間を記録する
- 元に戻す

## よくある質問

### ワークスペースで分けてもよいですか？

小さなものならできます。でも、今どこを触っているか分かりにくくなります。本番のリージョンは、フォルダとstateを分けるほうが安全です。

### 東京と大阪で、同じものを全部使えますか？

使えないサービスやサーバーの種類があります。作る前に、大阪で使えるか確かめましょう。

### count や for_each で全部のリージョンを回せますか？

リソースの `region` を使えばできます。ただし、stateが1つになり、1回の間違いが広がります。大切なものでは分けてください。

## まとめ

- 2つのゾーンで足りないか、先に考える
- リージョンごとにstateを分ける
- AWSプロバイダー6では、リソースに `region` を書ける
- データのコピーと、切り替えの練習も用意する

## 参考にした資料

- [AWSプロバイダー：リソースのregion](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/enhanced-region-support)
- [Terraform公式：S3バックエンド](https://developer.hashicorp.com/terraform/language/backend/s3)
- [Terraform公式：プロバイダーの設定](https://developer.hashicorp.com/terraform/language/providers/configuration)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
