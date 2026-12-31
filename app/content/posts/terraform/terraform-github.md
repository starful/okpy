---
title: 'Terraform と GitHub を連携させる実践ガイド'
date: 2026-10-12
category: terraform
slug: terraform-github
summary: 'Terraform はクラウドリソースだけでなく、GitHub のリポジトリ、ブランチ保護、Webhook、チーム権限などもコードとして管理できます。公式の `integrations/github` プロバイダーを使うことで、GitHub 上の設定を Infrastructure as Code（IaC）として…'
lang: ja
cover: /static/images/covers/terraform-github.png
---

Terraformを使うと、GitHubのリポジトリ、ブランチの決まり、チームの権限をコードで管理できます。

**リポジトリが10個以上ある、または同じ決まりを何度も手で入れているチーム**に向いています。1つか2つなら、画面で設定するほうが簡単です。

## できること

| 管理するもの | リソース |
| :--- | :--- |
| リポジトリ | `github_repository` |
| ブランチの決まり | `github_repository_ruleset` |
| チームの権限 | `github_team_repository` |
| Actionsの秘密の値 | `github_actions_secret` |

ファイルの中身や、Issue、プルリクエストは、普通のGitHubの使い方で管理しましょう。

## ログインの方法

| 方法 | 合う場面 |
| :--- | :--- |
| GitHub CLI | 自分のパソコンで試す |
| Fine-grained token | 小さなチーム |
| GitHub App | 会社のCI |

自分のパソコンでは、`gh auth login` をしておけば動きます。tokenを `.tf` に書かないでください。

GitHub Actionsが自分で作る `GITHUB_TOKEN` は、動いているリポジトリだけのものです。組織のほかのリポジトリを管理するなら、GitHub Appを使います。

## 最初のコード

```hcl
terraform {
  required_providers {
    github = {
      source  = "integrations/github"
      version = "~> 6.0"
    }
  }
}

provider "github" {
  owner = "example-org"
}

resource "github_repository" "app" {
  name                   = "sample-app"
  description            = "練習用のアプリ"
  visibility             = "private"
  auto_init              = true
  has_issues             = true
  delete_branch_on_merge = true
  archive_on_destroy     = true

  lifecycle {
    prevent_destroy = true
  }
}

resource "github_repository_vulnerability_alerts" "app" {
  repository = github_repository.app.name
}
```

**リポジトリを消すと、コードもIssueも消えます。** そのため、2つの守りを入れました。

- `prevent_destroy`：Terraformで消そうとすると止まる
- `archive_on_destroy`：消す代わりに、アーカイブする

新しい書き方では `visibility` を使います。`private = true` は古い書き方です。

## mainブランチを守る

```hcl
resource "github_repository_ruleset" "main" {
  name        = "protect-main"
  repository  = github_repository.app.name
  target      = "branch"
  enforcement = "active"

  conditions {
    ref_name {
      include = ["~DEFAULT_BRANCH"]
      exclude = []
    }
  }

  rules {
    deletion         = true
    non_fast_forward = true

    pull_request {
      required_approving_review_count   = 1
      dismiss_stale_reviews_on_push     = true
      required_review_thread_resolution = true
    }

    required_status_checks {
      strict_required_status_checks_policy = true

      required_check {
        context = "test"
      }
    }
  }
}
```

この決まりでは、次のようになります。

- mainを消せない
- 強いpush（force push）ができない
- 1人の確認が必要
- `test` というチェックが通らないと、マージできない

`context` には、GitHubの画面に出るチェックの名前を、そのまま書きます。名前が違うと、**ずっと待ったままでマージできません。**

無料のプランでは、公開リポジトリだけで使えます。privateで使うなら、GitHub ProやTeamなどが必要です。

## チームに権限を出す

```hcl
resource "github_team" "backend" {
  name    = "backend"
  privacy = "closed"
}

resource "github_team_repository" "backend_app" {
  team_id    = github_team.backend.id
  repository = github_repository.app.name
  permission = "push"
}
```

1人ずつではなく、チームに権限を出します。人が入ったり辞めたりしたとき、チームだけを直せば済みます。

## 同じ決まりをたくさんのリポジトリに使う

`for_each` で、リポジトリの表を作れます。

```hcl
locals {
  repositories = {
    api = { description = "APIサーバー" }
    web = { description = "画面" }
  }
}

resource "github_repository" "service" {
  for_each = local.repositories

  name               = each.key
  description        = each.value.description
  visibility         = "private"
  auto_init          = true
  archive_on_destroy = true
}
```

表の名前（`api` など）を変えると、Terraformは別のものだと思います。名前を変えるときは、`moved` を使って同じものだと教えます。

## 今あるリポジトリを入れる

新しく作り直す必要はありません。

```hcl
import {
  to = github_repository.app
  id = "sample-app"
}
```

`terraform plan` を見て、変わる所がなくなるまでコードを直します。それから `apply` します。

一度に全部入れず、1つのリポジトリで試しましょう。

## Actionsの秘密の値に注意

`github_actions_secret` に入れた値は、画面では隠れますが、**stateには残ります。**

- できれば、秘密の値はTerraformに入れない
- AWSやGoogle Cloudへのログインは、OIDCで鍵をなくす
- 使うなら、stateを読める人を少なくする

AWSのOIDCでは、信じる相手を細かく決めます。2026年7月15日より後に作ったリポジトリは、確認に使う `sub` の形に番号が入ります。古い記事の形をそのまま使うと、ログインできないことがあります。

## チームで動かす流れ

1. 変えたい人がプルリクエストを出す
2. CIが `terraform plan` の結果を見せる
3. 別の人が確認する
4. マージの後に `apply` する

**TerraformのコードがあるリポジトリのmainもTerraformで守れます。** ただし、決まりを間違えると、自分たちも直せなくなります。組織の管理者が画面から直せるようにしておきます。

## よくあるエラー

| エラー | 見る所 |
| :--- | :--- |
| `404 Not Found` | 名前だけでなく、権限も見る |
| `403` | tokenの権限、APIの回数 |
| `name already exists` | `import` を使う |
| 毎回同じ差が出る | 画面で直した人がいないか |

GitHubは、権限がないときも404を返すことがあります。

## よくある質問

### 個人のアカウントでも使えますか？

リポジトリなどは使えます。チームは、組織のアカウントが必要です。

### 画面で変えたらどうなりますか？

次の `apply` で、コードの形に戻ります。変えたいことは、コードに書きます。

### stateはどこに置きますか？

S3、Google Cloud Storage、Azureなどに置きます。GitHubのリポジトリには入れません。

## まとめ

- リポジトリが多いチームに向いている
- 消す事故を、`prevent_destroy` と `archive_on_destroy` で防ぐ
- mainの決まりは、rulesetで書く
- 秘密の値はstateに残るので、できれば入れない

## 参考にした資料

- [GitHubプロバイダー](https://registry.terraform.io/providers/integrations/github/latest/docs)
- [github_repository_ruleset](https://registry.terraform.io/providers/integrations/github/latest/docs/resources/repository_ruleset)
- [GitHub公式：ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
- [GitHub公式：AWSのOIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

※内容は2026年12月に、公式の資料と比べて確認しました。この記事のコードとコマンドは、実際には動かしていません。使う前に、練習用の環境と `terraform plan` で確かめてください。
