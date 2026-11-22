# Snowflake セットアップ（後半レッスン用）

`07_snowflake_query.py` と `08_snowflake_filter.py` は、
サンプル表 `PETS.PUBLIC.MYTABLE` を読みます。
**この表も接続設定も自動では入りません。** 自分の Snowflake アカウントで用意してください。

## 公式チュートリアル

- [Connect Streamlit to Snowflake](https://docs.streamlit.io/develop/tutorials/databases/snowflake)

## 無料トライアル

- Snowflake の 30 日間トライアルを、メールアドレスで作成できます。
- 申込ページでは無料クレジットの案内があります。クレジットカードの登録は不要です（追加も不要です）。
- 参考: [Trial accounts](https://docs.snowflake.com/en/user-guide/admin-trial-account)
- ログインが **Google など** の場合、Snowflake 用パスワードはありません。この勉強会では **キーペア認証** を使います（後述）。

## 1. サンプル表の作成

Snowflake の **Workspaces** を開き、SQL ファイル（Worksheet）を用意します。  
Home の Welcome 画面には接続情報はありません。SQL を実行する画面へ進んでください。

実行前に **Warehouse** が選ばれていることを確認します（未選択だと後続が失敗しやすいです）。  
Role / Warehouse が UI で見つからないときは、次で確認できます。

```sql
SELECT
  CURRENT_ROLE() AS role,
  CURRENT_WAREHOUSE() AS warehouse,
  CURRENT_USER() AS user_name,
  CURRENT_DATABASE() AS database,
  CURRENT_SCHEMA() AS schema;
```

公式チュートリアルの SQL は、スキーマ未指定のため環境によって失敗することがあります。  
`CREATE DATABASE` だけではカレント DB が切り替わらず、`Object 'MYTABLE' does not exist or not authorized` になることがあります。  
そのため **完全修飾名** で実行します。

```sql
CREATE DATABASE IF NOT EXISTS PETS;

CREATE TABLE IF NOT EXISTS PETS.PUBLIC.MYTABLE (
  NAME varchar(80),
  PET varchar(80)
);

INSERT INTO PETS.PUBLIC.MYTABLE
VALUES ('Mary', 'dog'), ('John', 'cat'), ('Robert', 'bird');

SELECT * FROM PETS.PUBLIC.MYTABLE;
```

期待するサンプル行:

| NAME   | PET  |
|--------|------|
| Mary   | dog  |
| John   | cat  |
| Robert | bird |

## 2. キーペア認証（Google ログイン向け）

### なぜキーペアか

- Web の Google ログインは、Python コネクタの `authenticator = "externalbrowser"`（SAML SSO）とは別物です。
- `externalbrowser` を使うと `SAML Identity Provider account parameter` 系のエラーになりがちです。
- パスワードも無いので、ローカルからは **キーペア** が確実です。

### 鍵の作成

`openssl` が必要です（Mac は標準で入っていることが多いです。Windows は [Git for Windows](https://git-scm.com/download/win) 付属の Git Bash、または OpenSSL を入れた PowerShell で実行します）。

**Mac / Linux（ターミナル）**

```bash
mkdir -p ~/.snowflake
cd ~/.snowflake
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
```

ファイルの場所:

- 秘密鍵: `~/.snowflake/rsa_key.p8`（外に出さない）
- 公開鍵: `~/.snowflake/rsa_key.pub`

**Windows（Git Bash）**

Git Bash なら Mac と同じコマンドで大丈夫です。

```bash
mkdir -p ~/.snowflake
cd ~/.snowflake
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
```

Git Bash での実体パス例: `/c/Users/あなたの名前/.snowflake/`  
Explorer で見るなら: `C:\Users\あなたの名前\.snowflake\`

**Windows（PowerShell）**

OpenSSL が PATH に入っている前提です。

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.snowflake" | Out-Null
Set-Location "$env:USERPROFILE\.snowflake"
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
```

ファイルの場所:

- 秘密鍵: `C:\Users\あなたの名前\.snowflake\rsa_key.p8`（外に出さない）
- 公開鍵: `C:\Users\あなたの名前\.snowflake\rsa_key.pub`

### 公開鍵を Snowflake ユーザーに登録

1. Worksheet でログイン名を確認します。

```sql
SELECT CURRENT_USER();
```

2. `rsa_key.pub` を開き、`-----BEGIN PUBLIC KEY-----` / `-----END PUBLIC KEY-----` を除いた中身を **1 行** にします。
3. 次を **1 行の SQL** として実行します（ユーザー名は環境に合わせて変える）。

```sql
ALTER USER YOUR_USER SET RSA_PUBLIC_KEY='（公開鍵の中身を1行で）';
```

ポイント:

- SQL を複数行に分けたり、公開鍵ファイルに SQL を追記したりしない。
- `Statement executed successfully.` が出れば登録成功。
- Google ログインの場合、後述の `secrets.toml` の `user` には **メールアドレス形式** が必要になることが多いです（例: `YOU@GMAIL.COM`）。`CURRENT_USER()` が短い名前（例: `you`）でも、接続時の `user` はメールのことがあります。

## 3. 接続情報の場所

Welcome 画面には出ません。だいたい次の場所です。

| 項目 | 取り方 |
|------|--------|
| `account` | 左下のプロフィール → アカウントをコピー。**ピリオドをハイフンに変える**（`org.account` → `org-account`） |
| `user` | キーペア接続では、Google ログイン時は **メールアドレス**（大文字でも可）を試す。短い `CURRENT_USER()` だけでは `JWT token is invalid` になることがある |
| `role` / `warehouse` | Worksheet のコンテキスト、または上記の `SELECT CURRENT_ROLE(), CURRENT_WAREHOUSE()` |
| `database` / `schema` | 表どおり `PETS` / `PUBLIC` |
| `private_key_file` | 秘密鍵の絶対パス。Mac 例: `/Users/あなたの名前/.snowflake/rsa_key.p8` / Windows 例: `C:/Users/あなたの名前/.snowflake/rsa_key.p8`（TOML ではバックスラッシュより `/` が無難） |

## 4. secrets.toml

1. 例ファイルをコピーします。

Mac / Linux / Git Bash:

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Windows（PowerShell）:

```powershell
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

2. `YOUR_...` を自分の値に置き換えます。キーペア利用時の形:

```toml
[connections.snowflake]
account = "YOUR_ORG-YOUR_ACCOUNT"
user = "YOUR_EMAIL@EXAMPLE.COM"
private_key_file = "/Users/YOUR_NAME/.snowflake/rsa_key.p8"
role = "ACCOUNTADMIN"
warehouse = "COMPUTE_WH"
database = "PETS"
schema = "PUBLIC"
```

Windows の `private_key_file` 例:

```toml
private_key_file = "C:/Users/YOUR_NAME/.snowflake/rsa_key.p8"
```

3. `authenticator = "externalbrowser"` は **書かない**（キーペアと混ぜない）。
4. `secrets.toml` は **コミットしない**（`.gitignore` 済み）。

## 5. アプリで確認

仮想環境の streamlit で起動します。

```bash
source .venv/bin/activate
which streamlit   # .venv 配下であること
streamlit run 07_snowflake_query.py
```

または:

```bash
.venv/bin/streamlit run 07_snowflake_query.py
```

Mary / John / Robert の表が出れば成功です。続けて:

```bash
.venv/bin/streamlit run 08_snowflake_filter.py
```

## トラブルシュート

| 症状 | 対処 |
|------|------|
| `No module named 'snowflake.connector'` | システムの streamlit を使っている。`.venv/bin/streamlit` で起動する |
| `Object 'MYTABLE' does not exist` | 完全修飾名の SQL で表を作り直す。Warehouse も確認 |
| `SAML Identity Provider` | `externalbrowser` をやめてキーペアにする |
| `User '...' does not exist`（ALTER USER） | `SELECT CURRENT_USER();` の名前で `ALTER USER` する |
| `JWT token is invalid` | (1) 公開鍵が登録済みか (2) `user` をメール形式にする (3) `private_key_file` が今の `.p8` を指しているか (4) `authenticator` 行が残っていないか |
| Role の人型アイコンが見えない | 新 UI では省略されることがある。`SELECT CURRENT_ROLE();` で確認 |
