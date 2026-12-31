---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250814113826.png
date: 2025-08-15
hatena_path: /entry/2025/08/15/105016
slug: flaskライブラリの完全ガイド
summary: Flaskは、小さなWebアプリを少ないコードで作れるPythonの道具です。やることリストを作り、テストし、公開する前の注意まで説明します。
title: Flaskの使い方｜PythonでWebアプリとAPIを作る入門
seo_title: Flaskの使い方｜PythonでWebアプリとAPIを作る入門
description: Flaskの使い方を、やることリストのWebアプリを作りながら解説。画面の表示、フォーム、JSONのAPI、テスト、秘密の鍵、ファイルを受け取るときの注意、公開の方法まで動かしたコードで説明します。
seo_description: Flaskの使い方を、やることリストのWebアプリを作りながら解説。画面の表示、フォーム、JSONのAPI、テスト、秘密の鍵、ファイルを受け取るときの注意、公開の方法まで動かしたコードで説明します。
---

Flask（フラスク）は、**小さなWebアプリやAPIを少ないコードで作れる**Pythonの道具です。

この記事では、「やることリスト」を作ります。画面、フォーム、API、テストまで、1つの例で進めます。

## Flask・FastAPI・Djangoの違い

| 作りたいもの | おすすめ |
| :--- | :--- |
| 小さなWebアプリ | Flask |
| APIが中心のサービス | FastAPI |
| ログインや管理画面もあるサイト | Django |

Flaskは、必要なものを後から足す作りです。自由ですが、データベースやログインは自分で選びます。

## インストール

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install flask
```

Windowsでは、2行目を `.venv\Scripts\activate` に変えます。この記事ではFlask 3.1.3を使いました。

## まず1ページ出す

`hello.py` を作ります。

```python
from flask import Flask

app = Flask(__name__)


@app.get("/")
def hello():
    return "こんにちは"
```

```sh
flask --app hello run --debug
```

ブラウザで `http://127.0.0.1:5000` を開きます。Macで「使われている」と出たら、最後に `--port 5001` を足し、5001を開きましょう。

`--debug` は、コードを変えるとすぐ新しくなる設定です。**公開するサーバーでは絶対に使わないでください。** ほかの人が、画面から命令を動かせることがあります。

## やることリストを作る

ファイルは次の形に置きます。

```text
todo/
├── app.py
├── test_app.py
└── templates/
    └── index.html
```

### app.py

```python
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
tasks = [{"id": 1, "title": "牛乳を買う"}]


@app.get("/")
def index():
    return render_template("index.html", tasks=tasks)


@app.post("/tasks")
def add_task():
    title = request.form.get("title", "").strip()
    if not title:
        abort(400, "内容を入れてください")
    tasks.append({"id": len(tasks) + 1, "title": title})
    return redirect(url_for("index"))


@app.get("/api/tasks/<int:task_id>")
def show_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return jsonify(task)
    return jsonify(error="見つかりません"), 404
```

- `@app.get`：ページを見るとき
- `@app.post`：データを送るとき
- `<int:task_id>`：住所の中の数字を受け取る
- `redirect`：保存した後、一覧に戻す

### templates/index.html

```html
<!doctype html>
<html lang="ja">
<meta charset="utf-8">
<title>やること</title>
<h1>やること</h1>
<ul>
  {% for task in tasks %}
    <li>{{ task.title }}</li>
  {% endfor %}
</ul>
<form method="post" action="{{ url_for('add_task') }}">
  <input name="title" required>
  <button>追加</button>
</form>
</html>
```

`{{ }}` は値を出し、`{% %}` はくり返しや条件を書きます。

`.html` のファイルでは、入力された `<b>` などはただの文字として出ます。危ないプログラムを入れられるのを防ぐためです。`|safe` を付けるとこの守りが消えるので、入力された文字には使いません。

### 動かす

```sh
flask --app app run --debug
```

このリストは練習用です。アプリを止めると消えます。残したいときは、SQLiteなどのデータベースに保存します。

## テストする

サーバーを動かさなくても、テストできます。

```python
from app import app


def test_add_task():
    client = app.test_client()
    client.post("/tasks", data={"title": "<b>本を返す</b>"})

    page = client.get("/").text
    assert "&lt;b&gt;本を返す&lt;/b&gt;" in page


def test_not_found():
    client = app.test_client()
    assert client.get("/api/tasks/999").status_code == 404
```

```sh
pip install pytest
python -m pytest
```

2つのテストが通りました。1つ目は、入力した `<b>` がそのままHTMLとして動かないことも確かめています。

## ログインなどで使うsession

`session` は、同じ人の情報を次のページでも使う仕組みです。秘密の鍵が必要です。

```python
import os

app.secret_key = os.environ["SECRET_KEY"]
```

鍵は、次のように作れます。

```sh
python -c 'import secrets; print(secrets.token_hex())'
```

- 鍵をコードやGitに書かない
- `session` の中身は変えられないが、**本人には読める**。パスワードなどを入れない

## ファイルを受け取るとき

送られたファイルの名前を、そのまま使うのは危険です。別の場所のファイルを書き換えられることがあります。

```python
from uuid import uuid4

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MBまで
ALLOWED = {"png", "jpg", "jpeg"}


@app.post("/upload")
def upload():
    file = request.files["file"]
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED:
        abort(400, "PNGかJPEGを選んでください")
    file.save(f"uploads/{uuid4().hex}.{ext}")
    return "保存しました"
```

名前を自分で付け、大きさと種類を決めます。`uploads` のフォルダは先に作ってください。名前の最後だけでは本物の画像か分からないので、公開するサービスでは中身も調べます。

## 公開する前に

`flask run` は、作るときだけのサーバーです。公開には、Gunicorn（Linux・Mac）やWaitress（Windowsでも可）を使います。

```sh
pip install waitress
waitress-serve --host 127.0.0.1 app:app
```

- `--debug` を外す
- HTTPSを使う
- 秘密の鍵を環境変数から読む
- フォームに、別のサイトから送られるのを防ぐCSRF対策を入れる（Flask-WTFなど）
- データはデータベースに保存する

## よくある質問

### 「Address already in use」と出ます

5000番をほかのアプリが使っています。`--port 5001` で変えます。Macでは、AirPlayレシーバーが使っていることもあります。

### TemplateNotFoundと出ます

フォルダの名前が `templates` か、`app.py` と同じ場所にあるかを確かめます。

### ページが増えて、app.pyが長くなりました

`Blueprint` で、機能ごとにファイルを分けられます。最初から分けず、読みにくくなってからで十分です。

## まとめ

- 小さなWebアプリならFlaskが始めやすい
- 画面は `templates`、処理は `app.py` に書く
- 入力をそのまま信じない
- `--debug` と `flask run` は公開に使わない

## 参考にした資料

- [Flask公式：クイックスタート](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Flask公式：テスト](https://flask.palletsprojects.com/en/stable/testing/)
- [Flask公式：ファイルを受け取る](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/)
- [Flask公式：公開の方法](https://flask.palletsprojects.com/en/stable/deploying/)

※Python 3.14で確認しました（2026年12月）。
