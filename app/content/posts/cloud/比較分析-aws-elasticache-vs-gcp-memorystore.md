---
category: cloud
cover: /static/images/covers/elasticache-memorystore.png
date: 2025-02-24
hatena_path: /entry/2025/02/24/194054
slug: 比較分析-aws-elasticache-vs-gcp-memorystore
summary: AWS ElastiCacheは、Amazonが提供するフルマネージド型のインメモリキャッシュサービスで、アプリケーションの高速化を目的としたキャッシュ機能を提供します。
title: 比較分析：AWS ElastiCache vs GCP Memorystore
---

ElastiCacheとMemorystoreは、よく使うデータを**メモリーに置いて、早く返す**サービスです。

**アプリと同じクラウドのものを選びましょう。** AWSのアプリならElastiCache、Google CloudならMemorystoreです。別のクラウドにキャッシュを置くと、通信で遅くなり、よさがなくなります。

新しく作るなら、どちらも**Valkey**を先に考えます。

## Valkeyとは？

Valkeyは、Redisから分かれて作られた、だれでも使えるソフトです。Redisの多くのコマンドをそのまま使えます。

| 種類 | ElastiCache | Memorystore |
| :--- | :--- | :--- |
| Valkey | 使える | 使える |
| Redis | 使える | 使える |
| Memcached | 使える | **2029年1月31日に終わる** |

MemorystoreのMemcachedは、2027年2月1日の後、まだ使っていないプロジェクトでは作れなくなります。今使っているなら、Valkeyなどへ移す計画を作りましょう。

## 違いの一覧

| 項目 | ElastiCache | Memorystore for Valkey |
| :--- | :--- | :--- |
| サーバーの大きさを決めない形 | ある（Serverless） | なし。ノードの大きさと数を選ぶ |
| 分けて大きくする | できる | できる |
| 別の場所にコピーを置く | できる | できる |
| データを保存する | バックアップなど | RDB、AOF、バックアップ |

どちらも、キャッシュだけに大切なデータを置かないのが安全です。元のデータは、データベースに残します。

## 料金の計算例

アメリカのリージョンで、Valkeyの1台を1か月（730時間）使う計算です。

| サービス | 大きさ | 1か月 |
| :--- | :--- | :--- |
| ElastiCache | `cache.t4g.micro` | 約9.34ドル |
| ElastiCache | `cache.m7g.large` | 約92.27ドル |
| Memorystore | `shared-core-nano` | 約23.21ドル |
| Memorystore | `standard-small`（6.5GB） | 約104.03ドル |

ノードの力は同じではないので、金額だけでは比べられません。**本番でコピーを1台置くと、だいたい2倍**になります。バックアップと通信も別です。

ElastiCacheでは、同じ `cache.m7g.large` でも、Redisは1時間0.158ドル、Valkeyは0.1264ドルです。Valkeyのほうが20%安くなります。

ElastiCacheの古いRedisには、追加の料金がかかることがあります。Redis 5の普通のサポートは、2026年1月31日に終わりました。バージョンを確かめてください。

## 基本の使い方

最初にキャッシュを見ます。なければデータベースから読み、時間を決めて保存します。これを「キャッシュアサイド」といいます。

```python
import json


def get_product(cache, db, product_id):
    key = f"product:v1:{product_id}"
    saved = cache.get(key)
    if saved is not None:
        return json.loads(saved)

    product = db.find_product(product_id)
    if product is not None:
        cache.set(key, json.dumps(product), ex=300)
    return product


def update_product(cache, db, product):
    db.save_product(product)
    cache.delete(f"product:v1:{product['id']}")
```

`ex=300` は、5分で消す設定です。商品を変えたときは、先にデータベースへ保存し、次にキャッシュを消します。

`cache` には、`valkey` や `redis` のPythonクライアントを使えます。どちらのクラウドでも、コードはほとんど同じです。

## 困りやすいこと

### 一度に全部が消える

同じ時間に多くのキャッシュが消えると、データベースに通信が集まります。300秒だけでなく、300〜360秒のように少しずらします。

### 1つの大きなデータ

とても大きなリストを1つに入れると、読むときにほかの処理も待たせます。小さく分けましょう。

### メモリーがいっぱいになる

使っている量を見て、70〜80%くらいで知らせるようにします。消し方の決まりも確かめます。

### キャッシュが止まる

キャッシュが止まっても、アプリがデータベースから読めるか試します。待つ時間を短くし、データベースに通信が集まりすぎないようにします。

## 安全のために

- インターネットから直接入れないようにする
- 通信を暗号化する
- だれが使えるかを、IAMなどで決める
- パスワードや個人の情報を、必要なく入れない

## キャッシュがいらない場合

次の場合は、キャッシュがいらないかもしれません。

- データベースの遅いSQLに、索引がない
- 毎回違うデータを読む
- いつも一番新しい値が必要
- 画像やCSSを早くしたいだけ

最後の場合は、CloudFrontやCloud CDNが合います。

## よくある質問

### RedisからValkeyへ移れますか？

ElastiCacheでは、いくつかのRedisからValkeyへ更新できます。使っているコマンドと追加機能を調べ、開発用で先に試してください。

### ログインの情報を置けますか？

置けます。ただし、消えるとみんながもう一度ログインすることになります。コピーを置くか、データベースにも残します。

### 自分のサーバーに入れるのとどちらがよいですか？

更新や、止まったときの切り替えを自分でできるなら選べます。小さなチームなら、任せるほうが楽です。

## まとめ

- アプリと同じクラウドのキャッシュを使う
- 新しく作るなら、Valkeyを先に考える
- MemorystoreのMemcachedは2029年1月31日に終わる
- 消えても困らないデータを、時間を決めて置く

## 参考にした資料

- [AWS公式：ElastiCacheの料金](https://aws.amazon.com/elasticache/pricing/)
- [AWS公式：ElastiCacheのバージョン](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/engine-versions.html)
- [Google Cloud公式：Memorystore for Valkey](https://docs.cloud.google.com/memorystore/docs/valkey/product-overview)
- [Google Cloud公式：Memorystore for Valkeyの料金](https://cloud.google.com/memorystore/valkey/pricing)
- [Google Cloud公式：Memcachedの終了](https://docs.cloud.google.com/memorystore/docs/memcached/memcached-overview)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
