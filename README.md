# Streamlit勉強会 基本からSnowflake連携まで

古川 格 / HAGAKURE PROGRAMMING塾 の 90 分ハンズオン用 **お手本リポジトリ** です。  
スライドで示したコードと同じものを、番号付きファイルでそのまま動かせます。

対象: Python 環境（venv / pip）の準備ができる方。  
前半（01〜06）は Snowflake なしで動きます。後半（07〜08）だけ接続設定が必要です。

---

## 事前準備

### 1. 仮想環境

リポジトリのルートで:

```bash
cd streamlit-snowflake-workshop
python3 -m venv .venv
source .venv/bin/activate
```

有効化できているかは、次で確認します。

```bash
which python
# → .../streamlit-snowflake-workshop/.venv/bin/python であること
```

### 2. ライブラリ

```bash
pip install streamlit snowflake-snowpark-python pandas
```

または:

```bash
pip install -r requirements.txt
```

> メモ: 公式チュートリアルの現在の書き方は `streamlit[snowflake]>=1.66.0` です。  
> スライドでは教えるコードをカバーできるシンプルなコマンドを使っています。どちらでもこのリポジトリのコードは動かせます。

### 3. （後半のみ）Snowflake

無料トライアル（メールで作成・30 日間・カード登録不要）と、サンプル表・接続設定が必要です。  
手順の本体は [`snowflake/setup.md`](snowflake/setup.md) にまとめています。

---

## 動かし方

**必ず仮想環境の streamlit で起動してください。**  
Mac に別途入れた `streamlit` だと、`snowflake.connector` が入っていないエラーになります。

安全な起動例:

```bash
source .venv/bin/activate
which streamlit
# → .../.venv/bin/streamlit であること

streamlit run 01_hello.py
```

迷ったらパス指定でも同じです。

```bash
.venv/bin/streamlit run 01_hello.py
```

ブラウザが開いたら成功です。

| ファイル | 内容（対応スライド） |
|----------|----------------------|
| `01_hello.py` | はじめての Streamlit（スライド 6） |
| `02_display.py` | title / write / markdown（スライド 7） |
| `03_widgets.py` | text_input / slider / selectbox / button（スライド 8） |
| `04_tables_charts.py` | DataFrame + 表 + 棒グラフ（スライド 10） |
| `05_sidebar.py` | サイドバー（スライド 11） |
| `06_filter_local.py` | 演習1: ローカル表の絞り込み（スライド 12） |
| `07_snowflake_query.py` | Snowflake 接続とクエリ（スライド 16） |
| `08_snowflake_filter.py` | params で安全に絞り込み（スライド 17 / 18） |
| `09_snowflake_insert.py` | おまけ: Streamlit から INSERT |

---

## 操作するたび、上から下へ（スライド 9）

ウィジェットを操作すると、スクリプト全体が最初から再実行されます。これはバグではなく、Streamlit の基本のしくみです。

再実行をまたいで値を残したいときは `st.session_state` を使いますが、この勉強会では深追いしません。まずは「上から下へ」の流れを体感しましょう。

---

## Snowflake 連携（07〜09）概要

詳細手順・つまずきどころは [`snowflake/setup.md`](snowflake/setup.md) を見てください。流れだけ先に書きます。

1. Snowflake の Workspaces（SQL Worksheet）で `PETS.PUBLIC.MYTABLE` を作る（完全修飾名の SQL を使う）
2. Google ログインのトライアルではパスワードが無いので、**キーペア認証**にする
3. `.streamlit/secrets.toml.example` をコピーして `.streamlit/secrets.toml` を作り、接続情報を書く
4. `.venv/bin/streamlit run 07_snowflake_query.py` で表が出るか確認する
5. `08_snowflake_filter.py` では `params=[pet]` で値を渡す。**SQL 文字列にウィジェットの値を埋め込まない**
6. （おまけ）`09_snowflake_insert.py` でフォームから `INSERT` できる

接続情報や秘密鍵は共有・コミットしないでください。`secrets.toml` は `.gitignore` 済みです。

---

## よくあるつまずき

| 症状 | よくある原因 | 対処 |
|------|--------------|------|
| `No module named 'snowflake.connector'` | システムの `streamlit` で起動している | `source .venv/bin/activate` のあと `which streamlit` が `.venv` 配下か確認。だめなら `.venv/bin/streamlit run ...` |
| `Object 'MYTABLE' does not exist` | `CREATE DATABASE` 後もカレント DB が切り替わっていない | `PETS.PUBLIC.MYTABLE` の完全修飾名で CREATE / INSERT / SELECT |
| `SAML Identity Provider`（`externalbrowser`） | Web の Google ログインはクライアント用 SAML ではない | キーペア認証にする（`setup.md` 参照）。`authenticator = "externalbrowser"` は使わない |
| `JWT token is invalid` | 公開鍵未登録、または `user` が違う | Worksheet で公開鍵を `ALTER USER`。Google ログイン時は `user` に **メールアドレス**（例: `YOU@GMAIL.COM`）を書く。`CURRENT_USER()` の短い名前だけでは足りないことがある |
| Role / Warehouse が画面で見つからない | 新 UI だと見えにくい | `SELECT CURRENT_ROLE(), CURRENT_WAREHOUSE(), CURRENT_USER();` で確認 |

---

## ファイル構成

```text
.
├── 01_hello.py
├── 02_display.py
├── 03_widgets.py
├── 04_tables_charts.py
├── 05_sidebar.py
├── 06_filter_local.py
├── 07_snowflake_query.py
├── 08_snowflake_filter.py
├── 09_snowflake_insert.py
├── .streamlit/
│   └── secrets.toml.example
├── snowflake/
│   └── setup.md
├── requirements.txt
├── LICENSE
└── README.md
```

---

## ライセンス

MIT License — Copyright (c) 2026 古川 格 / HAGAKURE PROGRAMMING塾
