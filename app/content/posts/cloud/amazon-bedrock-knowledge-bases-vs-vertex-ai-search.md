---
title: 'Amazon Bedrock Knowledge Bases vs Vertex AI Search 徹底比較'
date: 2026-12-06
category: cloud
slug: amazon-bedrock-knowledge-bases-vs-vertex-ai-search
summary: '生成AIを活用した検索・RAG(Retrieval Augmented Generation)基盤の構築において、主要クラウドベンダーはそれぞれ独自のマネージドサービスを提供しています。本記事では、AWSの「Amazon Bedrock Knowledge Bases」とGoogle Cloudの「Vertex …'
cover: /static/images/covers/rag-bedrock-agent-search.png
lang: ja
---

会社の文書をAIに読ませ、答えを出してもらう。この仕組みを「RAG」といいます。AWSとGoogle Cloudには、RAGを簡単に作るサービスがあります。

**まず、文書が今どこにあるかで選びましょう。** AWSに多いならBedrock Knowledge Bases、Google Cloudに多いならGoogleのサービスです。

Vertex AI Searchは、今**「Agent Search」に名前が変わっている途中**です。この記事では、Agent Searchと書きます。

## 違い

| 比べること | Bedrock Knowledge Bases | Agent Search |
| :--- | :--- | :--- |
| 得意なこと | AIの答え、エージェント | 検索の画面、サイト内の検索 |
| 主なデータ | S3、SharePointなど | Cloud Storage、BigQueryなど |
| AIのモデル | Bedrockから選べる | GoogleのGemini中心 |
| 検索の部品 | 自動か、自分で選ぶ | 自動 |
| データの場所 | 東京も選べる（種類による） | 世界、米国、EU |

## Bedrock Knowledge Basesには2つある

2026年12月の公式ページには、2つの種類があります。

| 種類 | すること |
| :--- | :--- |
| Managed | 文書を読む、分ける、保存する、探すを全部任せる |
| 自分で管理 | OpenSearchやAuroraなどを自分で選ぶ |

初めてならManagedが簡単です。S3、SharePoint、Confluence、Google Drive、OneDrive、Webページとつなげられます。文書ごとの「見てよい人」も使えます。ただし、Webページでは使えません。

自分で管理する種類では、AIの料金のほかに、**ベクトルを入れるデータベースの料金**もかかります。使っていない時間も料金が出るものがあるので、先に確かめてください。

Managedが東京で使えるかは、作る前に公式の「対応するリージョン」で見てください。種類によって違います。

## Agent Searchでできること

- 文書、表、Webサイトを探す
- 探した結果から、AIの短い答えを作る
- 自分のサイトに入れる検索の部品を使う
- 商品や動画のおすすめを出す

データの場所は、世界（global）、米国、EUから選びます。**日本だけに置く設定は、公式の表にありません。** 会社の決まりで、データを日本に置く必要がある人は注意してください。公式は、決まりがなければ、全部の機能を使えるglobalをすすめています。

## 料金

2026年12月に、公式ページで見た値段です。

| 使うもの | Bedrock（Managed） | Agent Search |
| :--- | :--- | :--- |
| 文書の保存 | 1GBで月5ドル | 1GiBで月5ドル。10GiBまで無料 |
| 普通の検索 | 1,000回で1ドル | 1,000回で1.50ドル |
| 高い版の検索 | ― | 1,000回で4ドル |
| 難しい質問をAIが分けて探す | 1,000回で4ドルと、中の検索の料金 | 1,000回で4ドルを足す |
| 無料の回数 | 公式ページで確認 | 月10,000回 |

### 例：文書10GB、月に10万回の検索

| サービス | 計算 | 合計 |
| :--- | :--- | :--- |
| Bedrock（Managed） | 保存50ドル＋検索100ドル | 150ドル |
| Agent Search（Standard） | 検索9万回分 | 135ドル |
| Agent Search（Enterprise） | 検索9万回分 | 360ドル |

**同じことをする値段ではありません。** Bedrockは、見つけた文書から答えを作るとき、AIのモデルの料金が別にかかります。Agent SearchのEnterpriseには、基本のAIの答えが入っています。

税金、通信、ログの料金は入れていません。

## どちらを選ぶ？

| 場合 | おすすめ |
| :--- | :--- |
| 文書がS3にある | Bedrock |
| 答えを作るAIを自分で選びたい | Bedrock |
| データを東京に置きたい | Bedrock（種類を確かめる） |
| 文書がCloud StorageやBigQueryにある | Agent Search |
| 公開しているWebサイトの検索を作りたい | Agent Search |
| 商品のおすすめも必要 | Agent Search |

Azureを使っている会社なら、Azure AI Searchも比べましょう。

## 作る前に、小さく試す

1. よくある質問を30個集める
2. 正しい答えと、それが書いてある文書を決める
3. 新しい文書を20から50個だけ入れる
4. **正しい文書が見つかるか**を先に見る
5. 次に、答えが合っているかを見る
6. 答えがない質問で「分かりません」と言えるか見る

答えが悪いとき、AIのモデルを変える前に、探す所を見ます。正しい文書が見つかっていなければ、どのAIでも正しく答えられません。

## よくある失敗

### 古い文書で答える

新しい文書を入れても、すぐには検索に出ないことがあります。いつ取り込むかを決め、消した文書が検索から消えたかも確かめます。

### 見てはいけない文書が出る

給料や人事の文書を、全員が使う検索に入れないでください。「AIに言わないでと頼む」のは、守る方法になりません。文書を探す前に、見てよい人かを確かめる必要があります。

### 表や画像が読めない

PDFの表は、行と列がくずれることがあります。大切な表がある文書を、最初のテストに入れましょう。

### 使わないのに料金が続く

試した後は、検索の部品だけでなく、ベクトルのデータベースと、保存した文書も消します。

## よくある質問

### 自分でRAGを作るより、よいですか？

早く始めたいなら、こうしたサービスが便利です。探し方を細かく変えたいなら、自分で作るほうが合うこともあります。

### 日本語の文書でも使えますか？

使えますが、文書の形で結果が変わります。会社の言葉や短い略語を入れた質問で、必ず試してください。

### 後で別のクラウドに移せますか？

元の文書と、テストの質問を自分で持っていれば、移しやすくなります。検索のためのデータは、普通は作り直しです。

## まとめ

- 文書がある場所に近いサービスから試す
- Vertex AI Searchは、Agent Searchに名前が変わる途中
- 日本にデータを置く必要があるか、先に確かめる
- 値段の前に、正しい文書が見つかるかを比べる

## 参考にした資料

- [AWS公式：Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [AWS公式：Bedrockの料金](https://aws.amazon.com/bedrock/pricing/)
- [Google Cloud公式：Agent Search](https://docs.cloud.google.com/generative-ai-app-builder/docs)
- [Google Cloud公式：Agent Searchの料金](https://cloud.google.com/generative-ai-app-builder/pricing)
- [Google Cloud公式：データの場所](https://docs.cloud.google.com/generative-ai-app-builder/docs/locations)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
