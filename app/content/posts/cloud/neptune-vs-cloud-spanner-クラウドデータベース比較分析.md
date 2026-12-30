---
category: cloud
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250225142423.png
date: 2025-02-25
hatena_path: /entry/2025/02/25/142508
slug: neptune-vs-cloud-spanner-クラウドデータベース比較分析
summary: AWS Neptuneは、Amazonが提供するフルマネージド型のグラフデータベースであり、ソーシャルネットワーク分析、レコメンドシステム、詐欺検出などの用途に適しています。
title: 'Neptune vs Cloud Spanner: クラウドデータベース比較分析'
---

Amazon Neptune と Google Cloud の Spanner は、名前を並べて比べられることがありますが、もともとの役割が違います。**Neptune はつながりをたどるためのグラフデータベース**、**Spanner は大規模でも正確さを保つリレーショナルデータベース**です。ただし、Spanner にもグラフを扱う機能（Spanner Graph）が加わったので、今は「つながりのデータをどちらで扱うか」という比較に意味があります。

料金と仕様は 2026 年 12 月に両社の公式ページで確認したものです。

## 結論：どう選ぶか

- **人、口座、機器などのつながりをたどるのが主な目的**なら **Neptune**。
- **注文や残高などの取引が主で、つながりも少し調べたい**なら **Spanner**。
- **Gremlin、openCypher、SPARQL で書いた処理がすでにある**なら **Neptune**。
- **ふつうの業務システムのデータベースを探している**なら、どちらでもなく RDS や Cloud SQL から始めるのが現実的です。

## 基本の違い

| 項目 | Amazon Neptune | Google Cloud Spanner |
| :--- | :--- | :--- |
| 種類 | グラフデータベース | リレーショナル（グラフ、検索も扱える） |
| 問い合わせの言葉 | Gremlin、openCypher、SPARQL | SQL、グラフは GQL |
| 書き込みの広げ方 | 書き込みは 1 台が担当 | 台数を増やして分散する |
| 読み取りの広げ方 | 読み取り用を最大 15 台 | 台数を増やして分散する |
| 自動の増減 | Neptune Serverless | Enterprise 以上でマネージドの自動増減 |
| 複数リージョン | Global Database | Enterprise Plus で複数リージョンの構成 |
| SLA | 複数ゾーンで 99.99% | リージョン 99.99%、複数リージョン 99.999% |

## グラフデータベースが向いている場面

「友だちの友だち」や「同じ電話番号を使っている口座」のように、**何段階もつながりをたどる**調べ方が得意です。

ふつうのデータベースでも同じことはできますが、1 段階たどるごとに表の結合が増え、SQL が長く、遅くなります。次のような用途なら、グラフを使う価値があります。

- 不正な取引で、同じ端末や住所を使う口座のまとまりを見つける
- 商品と人のつながりから、おすすめを出す
- 社内の文書、人、製品の関係をたどって探す
- ネットワーク機器の障害が、どこまで影響するかを調べる

反対に、たどるのが 1〜2 段階だけなら、ふつうのデータベースで十分です。

## Neptune と Spanner Graph の違い

**Neptune** は、グラフ専用に作られています。Gremlin や openCypher など、広く使われている言葉で書けるので、ほかのグラフデータベースから移りやすいのが利点です。全体を一度に分析したいときは、データをメモリに載せて計算する **Neptune Analytics** を組み合わせます。

**Spanner Graph** は、表のデータを移さずに、グラフとして見る方法です。注文や顧客の表をそのまま使い、同じデータを SQL でも GQL でも調べられます。取引のデータとグラフを別々に持ち、同期する手間がなくなります。使うには **Enterprise 以上のエディション**が必要です。

選ぶときの分かれ目は、**元のデータがどこにあるか**です。すでに Spanner に業務のデータがあるなら Spanner Graph、グラフを独立したシステムとして作るなら Neptune が合います。

## 料金の比較

いちばん小さい構成に近いものを、米国リージョンで 1 か月（730 時間）動かしたときの目安です。

| 構成 | 1 か月の目安 |
| :--- | :--- |
| Neptune db.t4g.medium 1 台（開発向け） | 約 68 ドル |
| Neptune db.r6g.large 1 台 | 約 240 ドル |
| Neptune db.r6g.large 2 台（複数ゾーン） | 約 480 ドル |
| Spanner Enterprise 100 処理ユニット | 約 90 ドル |
| Spanner Enterprise 1 ノード | 約 898 ドル |

これに、保存したデータの料金が加わります。Neptune の標準の構成では 1 GB あたり月 0.10 ドルで、読み書きの回数にも 100 万回で 0.20 ドルかかります。Spanner は、複製の分も入れて 1 GiB あたり月 0.30 ドルです。

比べるときは、次の点に注意してください。

- Spanner は、100 処理ユニットの小さな構成でも、データを 3 つのゾーンに置きます。Neptune で同じように止まりにくくするには、2 台以上が必要です。
- 1 ノードは 1,000 処理ユニットです。小さく始めて、あとから増やせます。
- Neptune の読み書きが多いなら、回数の料金がかからない I/O 最適化の構成も計算してください。台数の単価は高くなります。
- Neptune Serverless は負荷に合わせて増減しますが、使わない間も最低の分の料金がかかります。

試すだけなら、Neptune には 30 日、Spanner には 90 日の無料の枠があります。

## 正確さと広がりの違い

**Spanner** は、台数を増やしても、どこから読んでも最新の値を返す強い整合性を保ちます。書き込みも分散できるので、世界中から大量の注文を受けるようなシステムに向いています。

**Neptune** の書き込みは 1 台が担当します。書き込みが増えたら、その 1 台を大きくします。読み取り用の台数は増やせますが、書いた直後のデータが読み取り用に届くまで、わずかな遅れがあります。直後に正確な値が必要なら、書き込み用の接続先から読んでください。

## 導入の前に試すこと

1. **実際の質問を 5 つ書き出す**：「この口座と 3 段階以内でつながる口座」のように、具体的に書きます。
2. **今のデータベースで SQL を書いてみる**：それで十分速ければ、新しいデータベースは要りません。
3. **本番に近い量のデータで試す**：グラフは、つながりの多い 1 点（有名な人、人気の商品）で急に遅くなることがあります。
4. **運用する人が言葉を覚えられるか**を確かめる：Gremlin や GQL は、SQL とは書き方が違います。

## Azure や Bigtable と比べるなら

Azure では **Cosmos DB for Apache Gremlin** がグラフを扱えます。Gremlin で書けるので、Neptune と近い使い方ができます。

Google Cloud の **Bigtable** もよく並べて紹介されますが、これはキーで大量のデータを高速に読み書きするデータベースです。時系列の記録や機器のデータに向いていて、つながりをたどる用途には向きません。グラフが目的なら、比べる相手は Bigtable ではなく Spanner Graph です。

## よくある質問

### Neptune を普通の業務データベースとして使えますか

おすすめしません。売上の集計や一覧表の表示は、リレーショナルデータベースのほうが簡単です。Neptune は、つながりを調べる部分だけに使うのが一般的です。

### 生成 AI の検索（GraphRAG）にはどちらが向いていますか

どちらも、グラフとベクトル検索を組み合わせられます。文書の関係を新しく作るなら Neptune Analytics、業務の表とつなげたいなら Spanner Graph から試すのが近道です。

## まとめ

**つながりが主役なら Neptune、取引が主役なら Spanner** です。迷ったら、まず今のデータベースで調べたい質問を SQL にしてみてください。何段階もたどる質問が多く、速さが足りないと分かってから選んでも遅くありません。

## 参考にした公式資料

- [Amazon Neptune の概要](https://docs.aws.amazon.com/neptune/latest/userguide/intro.html)
- [Amazon Neptune の料金](https://aws.amazon.com/neptune/pricing/)
- [Neptune Analytics の概要](https://docs.aws.amazon.com/neptune-analytics/latest/userguide/what-is-neptune-analytics.html)
- [Spanner Graph の概要](https://docs.cloud.google.com/spanner/docs/graph/overview)
- [Spanner のエディション](https://docs.cloud.google.com/spanner/docs/editions-overview)
- [Spanner の料金](https://cloud.google.com/spanner/pricing)
