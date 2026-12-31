---
category: python
cover: /static/images/covers/playwright-python.png
date: 2026-02-18
hatena_path: /entry/2026/02/18/090000
slug: webサイトを自動操作-pythonのpyppeteer-まだ手作業でやってますか
summary: Pyppeteerは今、手入れされていません。代わりのPlaywrightで、ボタンを押す、文字を入れる、画面を保存する方法を説明します。
title: Pyppeteerは終了？Playwrightへ移る方法｜Pythonでブラウザを自動操作
seo_title: Pyppeteerは終了？Playwrightへ移る方法｜Pythonでブラウザを自動操作
description: Pyppeteerは更新が止まり、公式ページもPlaywrightをすすめています。Playwrightのインストール、クリック・入力・スクリーンショット・PDFの動くコード、Pyppeteerからの書き換え表、よくあるエラーを説明します。
seo_description: Pyppeteerは更新が止まり、公式ページもPlaywrightをすすめています。Playwrightのインストール、クリック・入力・スクリーンショット・PDFの動くコード、Pyppeteerからの書き換え表、よくあるエラーを説明します。
---

Pyppeteer（パペティア）は、PythonからChromeを動かすライブラリです。でも、**今は手入れされていません。** 公式のページも、代わりにPlaywrightを使うようにすすめています。

これから始める人は、Playwright（プレイライト）を選びましょう。この記事では、Playwrightの使い方と、前のコードの直し方を説明します。

## 違い

| 比べること | Pyppeteer | Playwright |
| :--- | :--- | :--- |
| 今の状態 | 手入れされていない | 続けて更新されている |
| 最後の版 | 2.0.0（2024年2月） | 1.66.1（2026年12月） |
| ブラウザ | Chrome、Chromium | Chromium、Firefox、WebKit |
| 書き方 | `async` だけ | 普通の書き方と `async` |
| 待つ処理 | 自分で書くことが多い | 自動で待つ |

## インストール

```sh
pip install playwright
playwright install chromium
```

2行目で、Playwright用のブラウザを入れます。パソコンにあるGoogle Chromeを使うなら、2行目はなくても動きます。その場合は、コードに `channel="chrome"` と書きます。

## 文字を入れて、ボタンを押す

ほかの会社のサイトに迷惑をかけないように、コードの中に小さなページを作って試します。

```python
from playwright.sync_api import expect, sync_playwright

HTML = """
<h1>買い物リスト</h1>
<label>品名 <input id="item"></label>
<button onclick="add()">追加</button>
<ul></ul>
<script>
function add() {
  setTimeout(() => {
    const li = document.createElement("li");
    li.textContent = document.querySelector("#item").value;
    document.querySelector("ul").append(li);
  }, 500);
}
</script>
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page()
    page.set_content(HTML)

    page.get_by_label("品名").fill("りんご")
    page.get_by_role("button", name="追加").click()

    expect(page.get_by_role("listitem")).to_have_text("りんご")
    print(page.get_by_role("heading").inner_text())
    print(page.get_by_role("listitem").all_inner_texts())

    page.screenshot(path="list.png", full_page=True)
    page.pdf(path="list.pdf", format="A4")
    browser.close()
```

```text
買い物リスト
['りんご']
```

`list.png` と `list.pdf` もできました。

ボタンを押してから、りんごが出るまで0.5秒かかるページです。`sleep` は書いていません。`expect` が、出るまで待ってくれます。

`playwright install chromium` をした人は、`launch(channel="chrome")` を `launch()` に変えても動きます。

### 画面を見ながら動かす

```python
browser = p.chromium.launch(headless=False, slow_mo=500)
```

`slow_mo=500` は、1つの動きごとに0.5秒待ちます。どこで止まるか、目で見られます。

## ボタンや入力の場所を探す

| 探し方 | 例 |
| :--- | :--- |
| 役割と名前 | `get_by_role("button", name="追加")` |
| 入力の名前 | `get_by_label("品名")` |
| 見える文字 | `get_by_text("買い物")` |
| CSS | `locator(".item")` |

**上から順に使うのがおすすめです。** `.css-1a2b3c` のようなクラスの名前は、サイトが変わるとすぐ動かなくなります。

自分の操作からコードを作る方法もあります。

```sh
playwright codegen https://example.com
```

開いたブラウザで操作すると、Pythonのコードが出ます。

## Pyppeteerから書き換える

| Pyppeteer | Playwright |
| :--- | :--- |
| `launch()` | `p.chromium.launch()` |
| `newPage()` | `new_page()` |
| `page.type("#id", "文字")` | `page.fill("#id", "文字")` |
| `page.waitForSelector(".a")` | `page.locator(".a").wait_for()` |
| `page.evaluate(...)` | `page.evaluate(...)` |
| `setViewport(...)` | `set_viewport_size(...)` |
| `screenshot({"path": "a.png"})` | `screenshot(path="a.png")` |

`async` のコードをそのまま残したいなら、`playwright.async_api` を使います。初めてなら、普通の書き方のほうが簡単です。

一度に全部を変えず、1つのファイルずつ動かして確かめましょう。

## 使う前のきまり

- サイトの利用規約で、自動の操作が禁止されていないか見る
- APIがあるなら、APIを使う
- 短い時間に何回も開かない
- パスワードをコードに書かない
- 「ロボットではありません」の確認を、破ろうとしない

自分のサイトのテストや、自分の仕事の画面を保存することから始めるのが安心です。

動かない普通のページから文字を読むだけなら、ブラウザはいりません。[lxml](/blog/python-lxml-webスクレイピング-もっと楽にできますよ)などのほうが、軽くて速いです。

## よくあるエラー

| エラー | 直し方 |
| :--- | :--- |
| `Executable doesn't exist` | `playwright install chromium` |
| `Timeout 30000ms exceeded` | 探す名前が合っているか、`headless=False` で見る |
| `strict mode violation` | 同じものが2つ以上ある。もっと細かく選ぶ |
| Jupyterでエラーになる | `async_playwright` を使う |

`time.sleep(10)` を増やす前に、何を待てばよいか考えます。

## よくある質問

### Seleniumと、どちらがよいですか？

新しく作るなら、待つ処理が簡単なPlaywrightがおすすめです。今あるSeleniumのテストが問題なく動いているなら、急いで変える必要はありません。

### サーバーでも動きますか？

動きます。Linuxでは、`playwright install --with-deps chromium` で、足りない部品も一緒に入れられます。日本語が四角になるときは、日本語のフォントも必要です。

### ログインした状態を使えますか？

`context.storage_state(path="state.json")` で保存できます。このファイルがあると、ほかの人もログインできることがあります。Gitに入れないでください。

## まとめ

- Pyppeteerは手入れされていないので、新しく使わない
- Playwrightは、出るまで自動で待ってくれる
- 役割や名前でボタンを探すと、壊れにくい
- 相手のサイトの決まりを守る

## 参考にした資料

- [Pyppeteer（GitHub）](https://github.com/pyppeteer/pyppeteer)
- [Playwright公式：Python](https://playwright.dev/python/docs/intro)
- [Playwright公式：場所の探し方](https://playwright.dev/python/docs/locators)

※2026年12月に、Python 3.14で例を動かして確認しました。
