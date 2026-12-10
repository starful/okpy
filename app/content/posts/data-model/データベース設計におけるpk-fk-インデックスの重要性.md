---
category: data-model
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250525155154.png
date: 2025-06-02
hatena_path: /entry/2025/06/02/073635
slug: データベース設計におけるpk-fk-インデックスの重要性
summary: 主キー（PK）・外部キー（FK）・インデックスの違いと使い分けを、注文管理のテーブルとSQL例で解説。複合インデックスの順番、FK列のインデックス、よくある設計ミスまで。
title: PK・FK・インデックスの違いとは？DB設計の基本をSQL例で解説
description: DB設計の重要要素PK・FK・インデックスの役割と実装方法を完全解説。整合性を保ちつつ高速化するコツを学べます。
seo_title: PK・FK・インデックスの違いとは？DB設計の基本をSQL例で解説
seo_description: 主キー・外部キー・インデックスの違いを表で整理し、SQL例で解説。PostgreSQLでFK列に必要なインデックス、複合インデックスの順番、よくある設計ミスも。
---

データベース設計の基本になるのが、**主キー（PK）・外部キー（FK）・インデックス**の 3 つです。どれもよく聞く言葉ですが、「PK とインデックスは何が違う？」「FK を張ると遅くなる？」「インデックスはどこに付ければいい？」と聞かれると、意外と説明しにくいものです。

この記事では、注文管理の小さなデータベースを例に、3 つの役割の違いと、実際の SQL での書き方、設計でよくある失敗までをまとめます。SQL の例は PostgreSQL で書いていますが、考え方は MySQL などほかのデータベースでも同じです。

## 3 つの違いをひと目で

| | 主キー（PK） | 外部キー（FK） | インデックス |
| :--- | :--- | :--- | :--- |
| 目的 | 行を一意に特定する | テーブル間の関係を守る | 検索を速くする |
| 守るもの | 重複と NULL を許さない | 存在しない相手を参照させない | （データの正しさは守らない） |
| 1 テーブルにいくつ | 1 つだけ | いくつでも | いくつでも |
| インデックスは自動で作られるか | 作られる | データベースによる（後述） | 自分で作る |

ポイントは、**PK と FK は「データの正しさ」のための制約、インデックスは「速さ」のための仕組み**だということです。PK を作ると、重複チェックのためにインデックスも自動で作られるので混同されやすいのですが、役割は別物です。

## 例にするテーブル

顧客（customers）、注文（orders）、注文明細（order_items）の 3 つのテーブルを使います。

```sql
CREATE TABLE customers (
    customer_id  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email        TEXT NOT NULL UNIQUE,
    name         TEXT NOT NULL
);

CREATE TABLE orders (
    order_id     BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  BIGINT NOT NULL REFERENCES customers (customer_id),
    ordered_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    status       TEXT NOT NULL
);

CREATE TABLE order_items (
    order_id     BIGINT NOT NULL REFERENCES orders (order_id) ON DELETE CASCADE,
    line_no      INT    NOT NULL,
    product_code TEXT   NOT NULL,
    quantity     INT    NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, line_no)
);
```

## 主キー（PK）：行を一意に決める

主キーは、テーブルの中で 1 行を必ず特定できる列（または列の組み合わせ）です。**重複も NULL も許されません**。

主キーの決め方には、大きく 2 つの考え方があります。

| | サロゲートキー（代理キー） | ナチュラルキー（自然キー） |
| :--- | :--- | :--- |
| 例 | 自動採番の `customer_id` | メールアドレス、社員番号 |
| 長所 | 値が変わらない、短く結合が速い | 意味が分かりやすい、追加の列がいらない |
| 短所 | 値に意味がない | 値が変わると関連テーブルすべてに影響する |

メールアドレスのように**あとで変わる可能性がある値は、主キーにしない**のが基本です。上の例のように、主キーは自動採番にして、メールアドレスには `UNIQUE` 制約を付けて重複を防ぎます。

`order_items` のように、「注文番号 + 行番号」の組み合わせで決まるテーブルでは、**複合主キー**を使うのも自然な設計です。

外部に公開する ID や、複数のシステムで ID を発行する場合は UUID を使うこともあります。ランダムな UUID（v4）はインデックスの並びがばらばらになり書き込みが遅くなりやすいため、時刻順に並ぶ UUID v7 を選ぶケースが増えています（PostgreSQL 18 以降は `uuidv7()` 関数が使えます）。

## 外部キー（FK）：存在しない相手を参照させない

外部キーは、「この注文の顧客は、customers テーブルに実在する」ことをデータベースに保証させる制約です。

```sql
-- 存在しない顧客 ID の注文はエラーになる
INSERT INTO orders (customer_id, status) VALUES (999999, 'new');
-- ERROR: insert or update on table "orders" violates foreign key constraint
```

アプリケーション側でチェックしていても、バグや手作業の更新で不整合なデータは入り込みます。FK を張っておけば、**データベースが最後の砦**になってくれます。

参照先の行が削除・更新されたときの動きは、`ON DELETE` / `ON UPDATE` で決めます。

| 指定 | 参照先を削除したとき | 向いている例 |
| :--- | :--- | :--- |
| `RESTRICT` / `NO ACTION`（既定） | 参照している行があると削除できない | 注文がある顧客は消させない |
| `CASCADE` | 参照している行も一緒に削除する | 注文を消したら明細も消す |
| `SET NULL` | 参照している列を NULL にする | 担当者が退職したら担当を空にする |

`CASCADE` は便利ですが、1 行の削除で大量のデータが連鎖して消えることがあります。**親子関係が明確なもの（注文と明細など）に限って使う**のが安全です。

## インデックス：検索を速くする

インデックスは、本の索引のようなものです。インデックスがないと、データベースはテーブルを最初から最後まで読んで（フルスキャン）目的の行を探します。

```sql
-- 顧客ごとの注文を、新しい順に取りたい
CREATE INDEX idx_orders_customer_ordered
    ON orders (customer_id, ordered_at DESC);
```

インデックスが使われているかは、`EXPLAIN`（実際に実行するなら `EXPLAIN ANALYZE`）で確認できます。

```sql
EXPLAIN ANALYZE
SELECT * FROM orders
WHERE customer_id = 42
ORDER BY ordered_at DESC
LIMIT 20;
```

結果に `Index Scan using idx_orders_customer_ordered` と出ていればインデックスが使われています。`Seq Scan`（フルスキャン）になっていたら、インデックスの列の並びや条件を見直します。

### 複合インデックスは「左から順に」使われる

`(customer_id, ordered_at)` のような複合インデックスは、**左側の列から順に**使われます。

| 検索条件 | このインデックスが使えるか |
| :--- | :--- |
| `WHERE customer_id = 42` | 使える |
| `WHERE customer_id = 42 AND ordered_at >= '2026-01-01'` | 使える |
| `WHERE ordered_at >= '2026-01-01'` だけ | 基本的に使えない |

よく使う検索条件に合わせて、**絞り込みに使う列を左に**置くのが基本です。

### インデックスを付けすぎない

インデックスは検索を速くする代わりに、**INSERT・UPDATE・DELETE のたびに更新が必要**になり、ディスクも使います。「念のため全部の列に付ける」のは逆効果です。実際に遅いクエリを `EXPLAIN` で確認してから追加しましょう。

## 3 つを組み合わせる：FK の列にはインデックスを

見落とされやすいのが、**外部キーの列のインデックス**です。

- **PostgreSQL**：FK を張っても、参照する側の列（`orders.customer_id`）にインデックスは**自動では作られません**。
- **MySQL（InnoDB）**：FK の列にインデックスが必要で、なければ自動で作られます。

PostgreSQL で FK の列にインデックスがないと、「顧客ごとの注文一覧」が遅くなるだけでなく、**親の行を削除・更新するたびに子テーブルをフルスキャン**して参照を確認することになり、テーブルが大きくなるとロックが長引く原因になります。

```sql
-- PostgreSQL では FK の列にインデックスを付けておく
CREATE INDEX idx_orders_customer_id ON orders (customer_id);
```

上で作った `(customer_id, ordered_at DESC)` の複合インデックスは、左端が `customer_id` なので、この役割も兼ねられます。

## よくある設計の失敗

| 失敗 | 何が起きるか | 対策 |
| :--- | :--- | :--- |
| 変わる値（メールなど）を主キーにした | 変更時に関連テーブルをすべて更新する必要がある | 主キーは自動採番、変わる値は UNIQUE 制約 |
| 「速くなるから」と FK を張らない | 存在しない顧客の注文など、不整合なデータが増える | FK は張り、性能はインデックスで解決する |
| FK の列にインデックスがない（PostgreSQL） | 一覧が遅い、親の削除でロックが長引く | 参照する側の列にインデックスを作る |
| とりあえず全列にインデックス | 書き込みが遅くなり、容量も増える | `EXPLAIN` で遅いクエリを確認してから追加 |
| 複合インデックスの列の順番が逆 | インデックスが使われずフルスキャンになる | 絞り込みに使う列を左に置く |

## まとめ

- **主キー**：行を一意に決める。変わらない値（自動採番など）を使う
- **外部キー**：テーブル間の関係を守る。データの正しさのために張っておく
- **インデックス**：検索を速くする。FK の列とよく使う検索条件に付ける
- 迷ったら `EXPLAIN ANALYZE` で、実際にインデックスが使われているかを確かめる

Python から PostgreSQL を操作する方法は、[psycopg2 の使い方](/blog/pythonでpostgresqlを操作するならこれ-psycopg2-まだ難しく考えていませんか)や、非同期で速く扱える [asyncpg の使い方](/blog/pythonpostgresql最速構成-asyncpgの使い方・導入メリット・高速化の秘訣を徹底解説)で紹介しています。クラウドのマネージド DB を選ぶときは、[AWS・Google Cloud・Azure サービス対応表](/cloud-map#database)も参考にしてください。
