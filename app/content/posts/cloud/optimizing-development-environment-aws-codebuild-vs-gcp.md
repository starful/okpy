---
category: cloud
cover: /static/images/covers/codebuild-cloud-build.png
date: 2025-03-19
hatena_path: /entry/2025/03/19/103842
slug: optimizing-development-environment-aws-codebuild-vs-gcp
summary: AWS CodeBuildとGoogle Cloud Buildを比べます。無料の時間、料金の計算、設定ファイル、権限の注意、GitHub Actionsとの選び方を説明します。
title: AWS CodeBuild vs Google Cloud Build｜違い・料金・設定ファイルの例
seo_title: AWS CodeBuild vs Google Cloud Build｜違い・料金・設定ファイルの例
description: AWS CodeBuildとGoogle Cloud Buildの違いを公式資料で比較。無料枠と料金の計算、buildspec.ymlとcloudbuild.yamlの例、2024年に変わった権限、CodeCommitの今、GitHub Actionsとの選び方まで説明します。
seo_description: AWS CodeBuildとGoogle Cloud Buildの違いを公式資料で比較。無料枠と料金の計算、buildspec.ymlとcloudbuild.yamlの例、2024年に変わった権限、CodeCommitの今、GitHub Actionsとの選び方まで説明します。
---

CodeBuildとCloud Buildは、コードを置くと、**クラウドの中でテストやビルドをしてくれる**サービスです。

選び方は簡単です。**AWSに出すならCodeBuild、Google Cloudに出すならCloud Build**が合います。GitHubを使っていて、特別な理由がないなら、GitHub Actionsも先に考えましょう。

## 違いの一覧

| 項目 | CodeBuild | Cloud Build |
| :--- | :--- | :--- |
| 設定ファイル | `buildspec.yml` | `cloudbuild.yaml` |
| 進め方 | 1つの環境で命令を順番に動かす | 手順ごとに、別のコンテナを使う |
| 無料の時間 | 1か月100分（小さい環境） | 1か月2,500分（標準の環境） |
| 出しやすい所 | ECS、Lambda、EKS | Cloud Run、GKE |
| GitHub Actionsの中身を動かす | できる（専用のランナー） | `cloudbuild.yaml` に書き直す |

無料の時間は、決まった大きさの環境だけです。大きい環境を使うと料金がかかります。

## 料金の計算例

1回5分のビルドで比べます。料金はアメリカのリージョンです。

| 1か月の回数 | CodeBuild（小） | Cloud Build（標準） |
| :--- | :--- | :--- |
| 100回（500分） | 400分 × 0.005ドル = 2ドル | 無料の中 |
| 600回（3,000分） | 2,900分 × 0.005ドル = 14.5ドル | 500分 × 0.006ドル = 3ドル |

環境の大きさが違うので、同じ5分で終わるとは限りません。**両方で同じコードを動かし、時間も比べましょう。** ログやコンテナの保存、外に出るデータの料金は別です。

## 設定ファイルの例

どちらも、Pythonのテストをしてから、コンテナを作る例です。

### CodeBuild：buildspec.yml

```yaml
version: 0.2

phases:
  install:
    commands:
      - pip install -r requirements.txt
  pre_build:
    commands:
      - python -m pytest
      - aws ecr get-login-password | docker login --username AWS --password-stdin "$ECR_REGISTRY"
  build:
    commands:
      - docker build -t "$ECR_REGISTRY/app:$CODEBUILD_RESOLVED_SOURCE_VERSION" .
      - docker push "$ECR_REGISTRY/app:$CODEBUILD_RESOLVED_SOURCE_VERSION"
```

`ECR_REGISTRY` は、CodeBuildの環境変数に入れます。コンテナを作るには、「特権付与」の設定をオンにします。

### Cloud Build：cloudbuild.yaml

```yaml
steps:
  - name: python:3.13-slim
    entrypoint: bash
    args:
      - -c
      - pip install -r requirements.txt && python -m pytest

  - name: gcr.io/cloud-builders/docker
    args:
      - build
      - -t
      - asia-northeast1-docker.pkg.dev/$PROJECT_ID/app/web:$BUILD_ID
      - .

images:
  - asia-northeast1-docker.pkg.dev/$PROJECT_ID/app/web:$BUILD_ID

options:
  logging: CLOUD_LOGGING_ONLY
```

`app` は、先に作ったArtifact Registryの名前です。`images` に書くと、最後に自動で保存します。

どちらも書き方の例です。自分の環境の名前に変えて、まず開発用で試してください。

## 権限は小さくする

ビルドは、コードを本番に出せる強い力を持ちます。

- ビルド専用の権限を作り、必要なものだけを許す
- 外の人のプルリクエストでは、本番の鍵を渡さない
- パスワードは、Secrets ManagerやSecret Managerに置く
- 秘密の値をログに出さない

**Cloud Buildは2024年に、新しいプロジェクトの最初の権限が変わりました。** 今は、Compute Engineのサービスアカウントを使います。古い記事の名前に権限を付けても、動かないことがあります。自分で専用のものを作り、指定するのが分かりやすいです。

## コードを置く場所

| サービス | 2026年12月の状態 |
| :--- | :--- |
| AWS CodeCommit | 使える。2024年に新しい人の受付を止めたが、2025年11月に戻った |
| Google Cloud Source Repositories | 2024年6月から、新しい人は使えない |
| GitHub・GitLab | どちらのビルドともつなげる |

新しく始めるなら、GitHubかGitLabが分かりやすいです。

## GitHub Actionsとどちらがよい？

| 場合 | おすすめ |
| :--- | :--- |
| 普通のテストと公開 | GitHub Actions |
| クラウドの中だけのデータベースを使う | CodeBuildかCloud Build |
| GitHub Actionsの設定を、AWSの中で動かしたい | CodeBuildのランナー |
| ビルドの記録も同じクラウドで見たい | CodeBuildかCloud Build |

GitHub Actionsからクラウドに出すときは、長く使える鍵を置かず、OIDCで短い時間だけの権限を受け取ります。

## ビルドを速くする

1. 時間がかかっている手順を、ログで見つける
2. ライブラリのファイルを先に入れ、コンテナの層を使い回す
3. いらないファイルを `.dockerignore` に書く
4. テストを分けて、同時に動かす
5. それでも遅いときだけ、環境を大きくする

## よくある質問

### CodeBuildだけで公開までできますか？

命令を書けばできます。人の確認や、順番のある公開が必要なら、CodePipelineと一緒に使います。

### 自分のパソコンで試せますか？

ビルドの多くはコンテナの中で動くので、同じコンテナをDockerで動かすと、間違いを早く見つけられます。

### Cloud Buildはいくつ同時に動かせますか？

普通の環境では、リージョンごとに同時に使えるCPUの数が決まっています。足りないときは順番を待ちます。最新の数は[割り当てのページ](https://docs.cloud.google.com/build/quotas)で確かめてください。

## まとめ

- 出す先と同じクラウドのビルドを選ぶ
- 小さく使うなら、無料の時間はCloud Buildが多い
- 専用の小さい権限を使う
- 普通のテストだけなら、GitHub Actionsも考える

## 参考にした資料

- [AWS公式：CodeBuildの料金](https://aws.amazon.com/codebuild/pricing/)
- [AWS公式：buildspecの書き方](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)
- [AWS公式：CodeBuildでGitHub Actionsを動かす](https://docs.aws.amazon.com/codebuild/latest/userguide/action-runner.html)
- [AWS公式：CodeCommitのこれから](https://aws.amazon.com/blogs/devops/aws-codecommit-returns-to-general-availability/)
- [Google Cloud公式：Cloud Buildの料金](https://cloud.google.com/build/pricing)
- [Google Cloud公式：サービスアカウントの変更](https://docs.cloud.google.com/build/docs/cloud-build-service-account-updates)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
