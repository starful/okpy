---
title: Terraformの安全チェック｜tfsecの後継TrivyとCheckovの使い方
date: 2026-08-26
category: terraform
slug: terraform-security-scanning-with-tfsec-and-checkov
summary: tfsecはTrivyにまとまりました。危ない設定のTerraformをCheckovで調べた結果と、Trivyへの移り方、CIで安全に使う方法を説明します。
lang: ja
seo_title: Terraformの安全チェック｜tfsecの後継TrivyとCheckovの使い方
description: Terraformの危ない設定を見つけるTrivyとCheckovを解説。tfsecからの移り方、実際に調べて直した例、例外の書き方、CIへの入れ方、2026年のTrivyの事件から学ぶ版の固定まで説明します。
seo_description: Terraformの危ない設定を見つけるTrivyとCheckovを解説。tfsecからの移り方、実際に調べて直した例、例外の書き方、CIへの入れ方、2026年のTrivyの事件から学ぶ版の固定まで説明します。
cover: /static/images/covers/terraform-security-scan.png
---

Terraformのコードを `apply` する前に調べると、「だれでも入れるサーバー」や「公開されたS3」を早く見つけられます。

**tfsecは、Trivyにまとまりました。** 今から始めるなら、**Trivy**か**Checkov**を選びましょう。

## どの道具を使う？

| 道具 | 特徴 | 今から使う |
| :--- | :--- | :--- |
| Trivy | コンテナなども1つで調べる | おすすめ |
| Checkov | Pythonで入る。IaCの検査が多い | おすすめ |
| tfsec | 開発の中心がTrivyに移った | おすすめしない |

最初は1つで十分です。2つを使うと見つかるものは増えますが、同じ注意を2回読むことになります。

## 危ない例

次のコードを `main.tf` に書きました。S3の公開を止める設定がオフで、SSHはだれでも接続できます。**調べるためのコードなので、`apply` しないでください。**

```hcl
resource "aws_s3_bucket" "logs" {
  bucket = "example-logs-20261231"
}

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_security_group" "web" {
  name        = "web"
  description = "Web server"

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

## Checkovで調べる

専用の仮想環境に入れます。

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install checkov
checkov -d . --framework terraform --compact --quiet
```

Checkov 3.4.20で調べると、13個の注意が出ました。特に急ぐのは次の5個です。

| 番号 | 内容 |
| :--- | :--- |
| `CKV_AWS_24` | SSHがだれにでも開いている |
| `CKV_AWS_53` | 新しい公開ACLを止めていない |
| `CKV_AWS_54` | 公開するポリシーを止めていない |
| `CKV_AWS_55` | 公開ACLを無視しない |
| `CKV_AWS_56` | 公開バケットへのアクセスを制限しない |

### 直す

公開を止める4つの設定を `true` にし、SSHは会社の住所だけにします。

```hcl
resource "aws_s3_bucket" "logs" {
  bucket = "example-logs-20261231"
}

resource "aws_s3_bucket_public_access_block" "logs" {
  bucket                  = aws_s3_bucket.logs.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_security_group" "web" {
  name        = "web"
  description = "Web server"

  ingress {
    description = "SSH from office"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["203.0.113.10/32"]
  }
}
```

`203.0.113.10` は説明用の住所です。自分のものに変えてください。SSHを開けず、AWSのSession Managerを使う方法もあります。

直した後は、急ぐ5個がすべて消え、注意は7個になりました。

### 残った7個はどうする？

別の地域へのコピー、アクセスの記録、KMSでの暗号化などです。**全部を必ず直す必要はありません。** 料金が増えるものもあります。

データの大切さを見て、「直す」「今は受け入れる」を決め、理由を残しましょう。

## Trivyで調べる

Trivyは、[公式のインストール方法](https://trivy.dev/docs/latest/getting-started/installation/)で入れます。

```sh
trivy config .
trivy config --severity HIGH,CRITICAL .
```

変数のファイルも渡せます。

```sh
trivy config --tf-vars dev.tfvars .
```

### tfsecから移る

1. `tfsec .` を `trivy config .` に変える
2. 両方の結果を1回だけ比べる
3. 例外の設定を見直す
4. CIからtfsecを消す

検査の番号や結果が同じとは限りません。古い例外をそのまま信じず、1つずつ確かめてください。

## 例外は理由と期限を書く

広告用の画像のように、わざと公開するものもあります。Checkovでは、部品の中に書きます。

```hcl
resource "aws_s3_bucket" "site" {
  # checkov:skip=CKV_AWS_18:公開画像だけなので記録しない。2027年6月に見直す
  bucket = "example-public-images"
}
```

Trivyでは、`.trivyignore` に番号を書き、期限も付けられます。すべての検査を止めるのではなく、**1つの番号だけ**を外しましょう。

## planも調べる

変数や `for_each` を使うと、コードだけでは最後の値が分からないことがあります。planをJSONにして調べます。

```sh
terraform plan -out=tfplan
terraform show -json tfplan > tfplan.json
checkov -f tfplan.json
trivy config tfplan.json
```

`tfplan.json` には秘密の値が入ることがあります。Gitに入れず、調べた後に消します。

planにも限界があります。Trivyの公式は、`for_each` や `count` を使うとつながりが分からないことがあると説明しています。コードとplanの両方を調べると安心です。

## CIに入れる

Checkovを使うGitHub Actionsの例です。

```yaml
name: terraform-check
on: pull_request

permissions:
  contents: read

jobs:
  checkov:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install checkov==3.4.20
      - run: checkov -d . --framework terraform --compact --quiet
```

問題が見つかると、Checkovは失敗で終わるので、プルリクエストで気づけます。

最初から全部を失敗にすると、古い注意が多くて作業が止まることがあります。`--check` で急ぐ番号だけを選び、少しずつ増やしましょう。

## 検査の道具も狙われる

2026年3月、Trivyの公開に使う権限が盗まれ、**悪いプログラムが入ったTrivy 0.69.4などが配られました**。GitHub Actions用の `trivy-action` では、多くのタグが悪い内容に書き換えられました。悪いものはもう消されています。

3月19日から23日ごろにTrivyをCIで動かした場合は、[公式の案内](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)で影響を確かめ、必要なら秘密の鍵をすべて変えてください。

これから使うときは、次を守りましょう。

- `latest` を使わず、版を決める
- GitHub Actionsは、タグではなく**コミットの番号（SHA）**で決める
- 調べるだけの仕事に、`apply` の権限を渡さない
- 新しい版は、少し様子を見てから使う

上のCIの例も、本番ではActionsをSHAに変えるとより安全です。

## よくある質問

### 検査に通れば安全ですか？

いいえ。知られている危ない書き方を見つける道具です。アプリの問題や、画面で直接変えた設定は分かりません。

### stateも調べるべきですか？

まず、stateを見られる人を減らし、暗号化します。stateには秘密の値が入ることがあるので、検査のために別の場所へ送らないでください。

### 外のモジュールも調べますか？

調べましょう。Trivyは、ダウンロードしたモジュールも最初から調べます。外のモジュールで見つかった問題は、版を上げるか、設定できる変数がないか確かめます。

## まとめ

- tfsecからTrivyへ移る。Checkovも選べる
- 「だれでも入れる」「公開されている」から直す
- 例外には理由と期限を書く
- 検査の道具も、版を決めて使う

## 参考にした資料

- [tfsec：Trivyへの移行のお知らせ](https://github.com/aquasecurity/tfsec)
- [Trivy公式：Terraformの検査](https://trivy.dev/docs/latest/coverage/iac/terraform/)
- [Trivy公式：例外の書き方](https://trivy.dev/docs/latest/configuration/filtering/)
- [Trivy公式：2026年3月の事件](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)
- [Checkov公式：例外の書き方](https://www.checkov.io/2.Basics/Suppressing%20and%20Skipping%20Policies.html)
- [Checkov公式：planの検査](https://www.checkov.io/7.Scan%20Examples/Terraform%20Plan%20Scanning.html)

※内容は2026年12月に確認しました。バージョンで機能が変わることがあるので、使う前に公式ページで確かめてください。
