import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="داشبورد المبيعات", layout="wide")


@st.cache_data
def sample_data():
    rng = np.random.default_rng(42)
    products = {"قهوة": 60, "شاي": 30, "عصير": 45, "ساندوتش": 80, "حلويات": 70}
    n = 2000
    df = pd.DataFrame({
        "date": rng.choice(pd.date_range("2026-01-01", "2026-06-30"), n),
        "product": rng.choice(list(products), n),
        "quantity": rng.integers(1, 6, n),
    })
    df["price"] = df["product"].map(products)
    return df


st.title("داشبورد المبيعات")
file = st.sidebar.file_uploader("ارفعي ملف CSV", type="csv")
st.sidebar.caption("الأعمدة المطلوبة: date, product, quantity, price")

df = pd.read_csv(file) if file else sample_data()
missing = {"date", "product", "quantity", "price"} - set(df.columns)
if missing:
    st.error(f"الملف ناقصه الأعمدة دي: {', '.join(missing)}")
    st.stop()

df["date"] = pd.to_datetime(df["date"])
df["sales"] = df["quantity"] * df["price"]

options = sorted(df["product"].unique())
chosen = st.sidebar.multiselect("المنتجات", options, default=options)
df = df[df["product"].isin(chosen)]
if df.empty:
    st.info("اختاري منتج واحد على الأقل.")
    st.stop()

a, b, c = st.columns(3)
a.metric("إجمالي المبيعات (جنيه)", f"{df['sales'].sum():,.0f}")
b.metric("عدد العمليات", f"{len(df):,}")
c.metric("متوسط العملية (جنيه)", f"{df['sales'].mean():,.0f}")

st.subheader("المبيعات كل شهر")
st.line_chart(df.groupby(df["date"].dt.strftime("%Y-%m"))["sales"].sum())

st.subheader("المبيعات حسب المنتج")
st.bar_chart(df.groupby("product")["sales"].sum())
