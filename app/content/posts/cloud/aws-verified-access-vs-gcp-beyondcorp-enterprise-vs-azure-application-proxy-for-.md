---
title: AWS Verified Access vs Google IAP vs Entra アプリケーションプロキシ
date: 2026-11-23
category: cloud
slug: aws-verified-access-vs-gcp-beyondcorp-enterprise-vs-azure-application-proxy-for-
summary: VPNなしで社内アプリを守る、AWS Verified Access、Google IAP（前のBeyondCorp Enterprise）、Microsoft Entra アプリケーションプロキシを比べます。
cover: /static/images/covers/zero-trust-access.png
lang: ja
seo_title: AWS Verified Access vs Google IAP vs Entra アプリケーションプロキシ
description: AWS Verified Access、Google IAPとChrome Enterprise Premium（前のBeyondCorp Enterprise）、Microsoft Entra アプリケーションプロキシを比較。料金の数え方、使えるアプリ、選び方、始める手順を公式資料で説明します。
seo_description: AWS Verified Access、Google IAPとChrome Enterprise Premium（前のBeyondCorp Enterprise）、Microsoft Entra アプリケーションプロキシを比較。料金の数え方、使えるアプリ、選び方、始める手順を公式資料で説明します。
---

この3つは、社内のアプリを**VPNなしで、人と状態を確かめてから見せる**ためのものです。

選び方は、アプリと社員のIDがある場所で決まります。

- **アプリがAWSにある**：AWS Verified Access
- **アプリがGoogle Cloudにある**：GoogleのIAP
- **社内のWindowsサーバーにWebアプリがあり、Microsoft 365を使っている**：Entra アプリケーションプロキシ

## 名前が変わったもの

| 前の名前 | 今の名前 |
| :--- | :--- |
| BeyondCorp Enterprise | Chrome Enterprise Premium |
| Azure AD アプリケーションプロキシ | Microsoft Entra アプリケーションプロキシ |

Google Cloudのアプリの前で人を確かめる部分は、**IAP（Identity-Aware Proxy）** です。IAPの基本の機能だけなら、Chrome Enterprise Premiumを買わなくても使えます。

## 違いの一覧

| サービス | 主に守るもの | 料金の数え方 |
| :--- | :--- | :--- |
| AWS Verified Access | AWSのWebアプリ、TCPのサーバー | アプリの数と時間、データの量 |
| Google IAP | Google Cloudのアプリ、仮想マシンのSSHなど | 基本は無料。追加の機能は有料 |
| Entra アプリケーションプロキシ | 社内のWebアプリ | Entra ID P1かP2のライセンス |

### AWSの料金の例

AWSの公式の例（オハイオ）では、1つのアプリが1時間0.27ドル、データが1GB0.02ドルです。1つのアプリを730時間置くと、データを除いて約197ドルになります。

**小さなアプリを1つだけ守るなら、高く感じるかもしれません。** 同じ会社のALBでログインを求める方法なども比べましょう。

Googleは、IAPの基本が無料でも、ロードバランサーやサーバーの料金はかかります。

## どうやって守る？

1. 人がアプリのURLを開く
2. 会社のIDでログインする
3. サービスが、人、グループ、端末、場所などを確かめる
4. 許されたアプリだけにつなぐ

普通のVPNでは、1回入ると広いネットワークが見えることがあります。この方法では、アプリごとに決められます。

ただし、アプリの中の権限は別です。「見るだけの人」と「消せる人」は、アプリでも分けてください。

## それぞれの使い方

### AWS Verified Access

IAM Identity Centerか、OIDCのID、会社の端末管理の情報を使えます。決まりは「Cedar」という言葉で書きます。

例えば、「開発チームで、管理された端末の人だけ」と決められます。ログは必ず保存しましょう。

### Google IAP

ロードバランサーやCloud Runなどの前で、Googleアカウントやグループを確かめます。仮想マシンに外のIPを付けずに、SSHでつなぐこともできます。

端末の状態など、細かい条件まで使うなら、Chrome Enterprise Premiumが必要な機能を確かめてください。

### Entra アプリケーションプロキシ

社内のWindows Serverに「コネクタ」を入れます。コネクタが外に向けてつなぐので、**ファイアウォールで外から入る口を開けません。**

コネクタは2台以上置くと、1台が止まっても続けられます。Web以外のアプリも守りたいなら、Microsoft Entra Private Accessを調べます。

## 始める手順

1. 社内だけのアプリを1つ選ぶ
2. 使う人をグループにする
3. 多要素認証をオンにする
4. 数人だけで1〜2週間試す
5. ログを見て、必要な人が止められていないか確かめる
6. 前の入口を閉じる

**最後の6を忘れると、守ったことになりません。** 前の公開IPやVPNから、今までと同じように入れるからです。

管理する人が全員入れなくなることもあります。急ぐときに入る方法を、1つ別に用意してください。

## よくある失敗

- 「会社の全員」を許し、アプリごとに分けない
- 退職した人をグループから外さない
- WebSocketや大きなファイルを試さない
- 人が使う入口と、プログラムが使うAPIを同じ決まりにする
- ログを取るだけで、だれも見ない

## よくある質問

### VPNを全部やめられますか？

すぐには難しいことが多いです。Webアプリから始め、残るものを調べます。サーバーどうしの通信には、VPNや専用の線が残ることもあります。

### 3つを一緒に使えますか？

使えます。でも、社員のIDは1か所にまとめましょう。AWSのアプリでEntra IDを使うように、別の会社のIDをつなぐ方法があります。

### 小さなチームにも必要ですか？

SaaSだけを使っているなら、先に多要素認証と、退職した人のアカウントを消す手順を作るほうが大切です。

## まとめ

- アプリがある場所と、会社のIDで選ぶ
- BeyondCorp Enterpriseは、今はChrome Enterprise Premium
- GoogleのIAPは、基本の機能だけなら無料
- 新しい入口を作ったら、前の入口を閉じる

## 参考にした資料

- [AWS公式：Verified Accessとは](https://docs.aws.amazon.com/verified-access/latest/ug/what-is-verified-access.html)
- [AWS公式：Verified Accessの料金](https://aws.amazon.com/verified-access/pricing/)
- [Google Cloud公式：IAPの料金](https://cloud.google.com/iap/pricing)
- [Google Cloud公式：Chrome Enterprise Premium](https://docs.cloud.google.com/chrome-enterprise-premium/docs/overview)
- [Microsoft公式：アプリケーションプロキシ](https://learn.microsoft.com/en-us/entra/identity/app-proxy/overview-what-is-app-proxy)
- [Microsoft公式：Entra Private Access](https://learn.microsoft.com/en-us/entra/global-secure-access/concept-private-access)

※内容は2026年12月に確認しました。料金と機能は変わることがあるので、使う前に公式ページで確かめてください。
