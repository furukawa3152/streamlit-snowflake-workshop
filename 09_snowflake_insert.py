# おまけ: Streamlit からレコードを追加する
# 起動: .venv/bin/streamlit run 09_snowflake_insert.py
# 前提: .streamlit/secrets.toml と PETS.PUBLIC.MYTABLE（snowflake/setup.md 参照）
# 注意: INSERT は conn.query ではなく session.sql（query は結果表を取る用）
# 注意: ウィジェットの値を SQL 文字列に埋め込まない（params で渡す）
import streamlit as st

conn = st.connection("snowflake", paramstyle="qmark")
session = conn.session()

st.title("ペットを追加")
name = st.text_input("名前")
pet = st.selectbox("ペット", ["dog", "cat", "bird"])

if st.button("追加") and name.strip():
    session.sql(
        """INSERT INTO PETS.PUBLIC.MYTABLE (NAME, PET)
        VALUES (?, ?)""",
        params=[name.strip(), pet],
    ).collect()
    st.success(f"{name.strip()} / {pet} を追加しました")

df = conn.query(
    """SELECT NAME, PET
    FROM PETS.PUBLIC.MYTABLE
    ORDER BY NAME""",
    ttl=0,
)
st.dataframe(df)
