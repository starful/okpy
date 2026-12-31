---
category: cloud
cover: /static/images/covers/memory-optimized-vm.png
date: 2025-12-26
hatena_path: /entry/2025/12/26/093000
slug: aws-ec2-vs-gcp-compute-engine-vs-azure-メモリ集約型ワークロードの王者は
summary: メモリーを多く使うサーバーを、AWS・Google Cloud・Azureで比べます。種類の選び方、32GBの料金、必要な量の測り方を説明します。
title: メモリ最適化インスタンス比較｜AWS EC2・Google Cloud・Azure
seo_title: メモリ最適化インスタンス比較｜AWS EC2・Google Cloud・Azure
description: AWS EC2、Google Cloud、Azureのメモリ最適化インスタンスを比較。R・X・U、highmem・M・X、E・Mシリーズの選び方、4vCPU・32GBの料金、必要なメモリーの測り方、費用を減らす方法を説明します。
seo_description: AWS EC2、Google Cloud、Azureのメモリ最適化インスタンスを比較。R・X・U、highmem・M・X、E・Mシリーズの選び方、4vCPU・32GBの料金、必要なメモリーの測り方、費用を減らす方法を説明します。
---

メモリーを多く使うサーバーに、いつも一番のクラウドはありません。**必要なメモリーの量と、今データがある場所**で選びます。

多くの人は、とても大きな特別なサーバーはいりません。まず「1vCPUに8GBくらい」の種類から試しましょう。

## 大きさごとの選び方

| クラウド | 普通に多い | とても多い |
| :--- | :--- | :--- |
| AWS | Rシリーズ | Xシリーズ、Uシリーズ |
| Google Cloud | N4やC4の `highmem` | Mシリーズ、Xシリーズ |
| Azure | Eシリーズ | Mシリーズ |

「普通に多い」は、データベース、キャッシュ、大きなデータの処理に使います。「とても多い」は、SAP HANAのように、何TBも使うものです。

## 1vCPUあたりのメモリー

AWSの4vCPUの例です。

| 種類 | メモリー | 合う場面 |
| :--- | :--- | :--- |
| `m8i.xlarge` | 16GiB | 普通のアプリ |
| `r8i.xlarge` | 32GiB | データベースなど |
| `x8i.xlarge` | 64GiB | CPUは少なく、メモリーは多い |

名前の `8` は世代、`i` はIntelです。`g` はAWSのGraviton（Arm）、`a` はAMDです。Armに変えるときは、使うソフトが動くか先に試します。

## 料金の例

アメリカのリージョンで、Linuxの4vCPU・約32GBを使う料金です。

| サーバー | 1時間 | 730時間 |
| :--- | :--- | :--- |
| AWS `r8i.xlarge` | 0.27784ドル | 約203ドル |
| Google `c4-highmem-4`（31GiB） | 0.260678ドル | 約190ドル |
| Azure `E4s_v6` | 0.265ドル | 約193ドル |

ディスク、通信、外向きのIPは入っていません。CPUも同じ速さではありません。**1時間の料金だけでなく、同じ仕事が終わるまでの料金**を比べてください。

地域によって料金は変わります。東京で使うなら、東京で計算し直しましょう。

## 何TBも必要なとき

| クラウド | 公式ページにある大きさの例 |
| :--- | :--- |
| AWS | `u7inh-32tb` は32TiB、`u8inh-48tb` は48TiB |
| Google Cloud | X4は最大32TB、X5は最大48TB |
| Azure | Mdsv3 Very High Memoryは約30〜32TB |

このような機械は、使える地域が少なく、すぐに借りられないことがあります。会社の担当に、早めに相談します。

SAP HANAは、メモリーが足りるだけでは選べません。**SAPが認めた種類か**を必ず確かめます。

古いAWSの `u-9tb1`、`u-12tb1`、`u-18tb1`、`u-24tb1` は、もう新しく作れません。AWSはU7iをすすめています。

## 本当に必要なメモリーを測る

大きなサーバーを借りる前に、今の使い方を見ます。Linuxなら次のコマンドを使えます。

```sh
free -h
vmstat 5 12
ps aux --sort=-%mem | head -n 11
```

`free` が少ないだけでは、足りないとは言えません。Linuxは、空いたメモリーをファイルのキャッシュに使います。`available` と、`vmstat` の `si`・`so` を見てください。`si` と `so` がずっと大きいなら、ディスクも使っていて、足りない可能性があります。

忙しい時間も入れて、1週間くらい記録します。

- 一番多く使った量に、20〜30%くらいの余りを足す
- 1年でデータがどれくらい増えるか考える
- CPUも、いつも高くないか見る

余りの割合は、始めるときの目安です。止められない仕事なら、実際の試験で決めます。

## サーバーを大きくする前に

- 遅いSQLを直し、索引を付ける
- データを全部読まず、少しずつ処理する
- 使わない列を読まない
- 使い終わったメモリーを返さないバグがないか調べる

Pythonで大きなCSVを読むなら、少しずつ読む方法もあります。

```python
import pandas as pd

total = 0
for part in pd.read_csv("sales.csv", usecols=["amount"], chunksize=100_000):
    total += part["amount"].sum()
print(total)
```

これなら、10万行ずつしかメモリーに置きません。

## 費用を減らす

| 使い方 | 選ぶもの |
| :--- | :--- |
| 1年以上、いつも動かす | 1年や3年の約束をする割引 |
| 途中で止まってもよい | スポット |
| 昼だけ使う | 夜は自動で止める |
| CPUがいつも空いている | メモリーが多く、CPUが少ない種類 |

約束をする割引は、最初に使わないでください。数週間動かし、大きさが決まってからにします。スポットには、1台だけの大切なデータベースを置かないでください。

## よくある質問

### メモリーだけを後から増やせますか？

多くは、サーバーを止めて種類を変えます。Google CloudのN4などは、CPUとメモリーの数を自分で決められる種類もあります。

### メモリーが2倍なら、2倍速くなりますか？

いいえ。足りなかったときは大きく速くなりますが、足りているなら、ほとんど変わりません。

### データベースなら、自分で作るほうがよいですか？

普通のPostgreSQLやMySQLなら、RDS、Cloud SQL、Azure Databaseも比べましょう。更新やバックアップを任せられます。

## まとめ

- 最初は、Rシリーズ、`highmem`、Eシリーズを試す
- 何TBも使うときだけ、特別な種類を調べる
- 1週間測り、余りを足して決める
- 同じ仕事が終わるまでの料金で比べる

## 参考にした資料

- [AWS公式：メモリ最適化インスタンス](https://docs.aws.amazon.com/ec2/latest/instancetypes/mo.html)
- [AWS公式：EC2の料金](https://aws.amazon.com/ec2/pricing/on-demand/)
- [Google Cloud公式：メモリ最適化マシン](https://docs.cloud.google.com/compute/docs/memory-optimized-machines)
- [Google Cloud公式：Compute Engineの料金](https://cloud.google.com/products/compute/pricing/general-purpose)
- [Microsoft公式：仮想マシンの大きさ](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/overview)
- [Microsoft公式：Azureの料金API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
