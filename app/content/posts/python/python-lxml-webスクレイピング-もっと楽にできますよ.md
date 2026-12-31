---
category: python
cover: /static/images/covers/lxml-guide.png
date: 2026-01-14
hatena_path: /entry/2026/01/14/090000
slug: python-lxml-webスクレイピング-もっと楽にできますよ
summary: lxmlで、HTMLから名前・値段・リンクを取り出し、XMLを読む方法を説明します。XPathの書き方と、空の結果になる原因も分かります。
title: Python lxmlの使い方｜HTMLとXMLから必要な情報を取り出す
seo_title: Python lxmlの使い方｜HTMLとXMLから必要な情報を取り出す
description: Python lxmlの使い方を、動かしたコードで説明します。XPathの書き方、HTMLの一覧から値を取る例、名前空間のあるXML、大きなXMLを少しずつ読む方法、BeautifulSoupとの違い、よくあるエラーも分かります。
seo_description: Python lxmlの使い方を、動かしたコードで説明します。XPathの書き方、HTMLの一覧から値を取る例、名前空間のあるXML、大きなXMLを少しずつ読む方法、BeautifulSoupとの違い、よくあるエラーも分かります。
---

lxmlは、HTMLやXMLから、必要な文字やリンクを取り出すPythonライブラリです。

ページを取ってくる機能ではありません。**取ってきたHTMLを読み、欲しい所を選ぶ**のが仕事です。

## BeautifulSoupとの違い

| 比べること | lxml | BeautifulSoup |
| :--- | :--- | :--- |
| 探し方 | XPathが使える | `find` やCSS |
| 始めやすさ | XPathを覚える | 簡単 |
| 大きなXML | 少しずつ読める | 向いていない |
| 速さ | 速い | 選ぶ部品で変わる |

小さなHTMLを初めて読むなら、BeautifulSoupが簡単です。XML、細かい条件、たくさんのページならlxmlが向いています。

## インストール

```sh
pip install lxml
```

普通は、これだけで入ります。

## HTMLから本の一覧を取る

インターネットを使わず、コードの中のHTMLで試します。

```python
from lxml import html

PAGE = """
<html><body>
  <h1>本の一覧</h1>
  <ul>
    <li class="book"><a href="/books/1">Python入門</a> <span class="price">2,200円</span></li>
    <li class="book"><a href="/books/2">Web入門</a> <span class="price">1,980円</span></li>
    <li class="book"><a href="/books/3">準備中の本</a></li>
  </ul>
</body></html>
"""

tree = html.fromstring(PAGE, base_url="https://books.example/")
tree.make_links_absolute()

for book in tree.xpath('//li[@class="book"]'):
    title = book.xpath("string(./a)").strip()
    link = book.xpath("string(./a/@href)")
    price = book.xpath('string(.//span[@class="price"])').strip() or "なし"
    print(title, price, link)
```

```text
Python入門 2,200円 https://books.example/books/1
Web入門 1,980円 https://books.example/books/2
準備中の本 なし https://books.example/books/3
```

3冊目には値段がありません。`string(...)` を使うと、ないときは空の文字になるので、エラーで止まりません。

**名前だけの一覧と、値段だけの一覧を別々に取らないでください。** 値段がない本があると、その後がずれます。本の箱を1つずつ選び、その中から取ります。

`make_links_absolute()` は、`/books/1` を全部のURLに変えます。

## XPathの書き方

| 書き方 | 選ぶもの |
| :--- | :--- |
| `//h1` | どこかにある `h1` |
| `//li[@class="book"]` | `class` が `book` の `li` |
| `./a` | 今の場所のすぐ下の `a` |
| `.//span` | 今の場所の中の `span` |
| `./a/@href` | リンクの先 |
| `./a/text()` | 直接ある文字 |
| `string(./a)` | 中の文字を全部つなげたもの |

### 先頭の点を忘れない

箱の中を探すとき、`//span` と書くと、**ページ全体を探します。** `.//span` と点を付けます。いつも同じ値になるときは、ここを見てください。

### classがいくつかあるとき

`class="book new"` は、`@class="book"` では見つかりません。次のように書きます。

```python
tree.xpath('//li[contains(concat(" ", normalize-space(@class), " "), " book ")]')
```

長いので、CSSで書く方法もあります。`pip install cssselect` をすると、`tree.cssselect("li.book")` と書けます。

## XMLを読む

RSSやAtomなどのXMLには「名前空間」があることがあります。知らないと、結果が空になります。

```python
from lxml import etree

XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry><title>First</title></entry>
  <entry><title>Second</title></entry>
</feed>"""

parser = etree.XMLParser(resolve_entities=False, no_network=True)
root = etree.fromstring(XML, parser)

names = {"atom": "http://www.w3.org/2005/Atom"}
print(root.xpath("//entry/title/text()"))
print(root.xpath("//atom:entry/atom:title/text()", namespaces=names))
```

```text
[]
['First', 'Second']
```

1つ目は空、2つ目は取れました。`xmlns="..."` があるXMLでは、自分で短い名前（ここでは `atom`）を付けて探します。

知らない人からもらったXMLでは、`resolve_entities=False` を使い、外のファイルを読む機能を止めます。とても大きなファイルを送られることもあるので、大きさも先に見てください。

## 大きなXMLを少しずつ読む

全部をメモリに入れない方法です。

```python
from lxml import etree

with open("big.xml", "w", encoding="utf-8") as file:
    file.write("<items>")
    file.writelines(f"<item><price>{i}</price></item>" for i in range(100_000))
    file.write("</items>")

total = 0
for _, item in etree.iterparse("big.xml", events=("end",), tag="item"):
    total += int(item.findtext("price"))
    item.clear()
    while item.getprevious() is not None:
        del item.getparent()[0]

print(total)
```

```text
4999950000
```

`item.clear()` と、その下の2行で、読み終わった所をメモリから消しています。`clear()` だけでは、空の箱が残ります。

## 本当のページを読むとき

```python
import requests
from lxml import html

response = requests.get("https://example.com/", timeout=10)
response.raise_for_status()
tree = html.fromstring(response.content, base_url=response.url)
```

`response.text` ではなく、`response.content` を渡します。文字の種類をlxmlが見てくれるので、日本語が壊れにくくなります。

先に、サイトの利用規約と `robots.txt` を見ます。APIがあれば、そちらを使います。短い時間に何回も取りに行かないでください。

JavaScriptで後から出る内容は、HTMLの中にありません。その場合は[Playwright](/blog/webサイトを自動操作-pythonのpyppeteer-まだ手作業でやってますか)のように、ブラウザを動かす方法が必要です。

## よくあるエラー

| エラー | 直し方 |
| :--- | :--- |
| `ParserError: Document is empty` | 中身が空。取ってきた結果を先に見る |
| `Unicode strings with encoding declaration are not supported` | 文字ではなく、`response.content` を渡す |
| 結果が `[]` | 点、class、名前空間を見る |
| `cssselect does not seem to be installed` | `pip install cssselect` |

ブラウザの「検証」で見えるHTMLは、JavaScriptで変わった後の形です。lxmlが受け取るのは、変わる前の形です。`response.text[:500]` で、本当に欲しい所があるか見ましょう。

## よくある質問

### BeautifulSoupと一緒に使えますか？

使えます。`BeautifulSoup(text, "lxml")` と書くと、中でlxmlが読みます。

### findとxpathは、どちらを使いますか？

簡単な場所なら `find` や `findtext`、条件が必要なら `xpath` を使います。

### 書いたXMLを保存できますか？

`etree.ElementTree(root).write("out.xml", encoding="utf-8", xml_declaration=True)` で保存できます。

## まとめ

- lxmlは、HTMLやXMLから必要な所を選ぶ
- 箱を1つずつ選び、その中から値を取る
- 箱の中を探すときは、`.//` と点を付ける
- XMLで空になるなら、名前空間を見る

## 参考にした資料

- [lxml公式ドキュメント](https://lxml.de/)
- [lxml公式：HTMLの読み方](https://lxml.de/lxmlhtml.html)
- [lxml（PyPI）](https://pypi.org/project/lxml/)

※2026年12月に、Python 3.14で例を動かして確認しました。
