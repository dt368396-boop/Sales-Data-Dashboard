import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Chocolate Sales Dashboard", layout="wide")
st.header("Chocolate Sales Dashboard🍫")

@st.cache_data
def load_data():
    df=pd.read_csv("Chocolate Sales.csv")
    df["Date"]=pd.to_datetime(df["Date"],errors="coerce")
    df["Amount"]=df["Amount"].astype(str).str.replace(r"[$,]","",regex=True)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Boxes Shipped"] = pd.to_numeric(df["Boxes Shipped"], errors="coerce")
    return df
df=load_data()

st.sidebar.header("Dashboard Filters")
prd_sel=st.sidebar.multiselect(label="Product",options=df["Product"].dropna().unique())
salesperson_sel=st.sidebar.selectbox("Sales Person",options=["All"] + list(df["Sales Person"].dropna().unique()))
cnt_sel=st.sidebar.multiselect(label="Country",options=df["Country"].dropna().unique())
date_sel= st.sidebar.date_input("Select Date", value=None)

#Filtering Data
fil_df = df.copy()
if prd_sel:
    fil_df = fil_df[fil_df["Product"].isin(prd_sel)]
if salesperson_sel != "All":
    fil_df = fil_df[fil_df["Sales Person"] == salesperson_sel]
if cnt_sel:
    fil_df = fil_df[fil_df["Country"].isin(cnt_sel)]
if date_sel:
    fil_df = fil_df[fil_df["Date"].dt.date == date_sel]

col1,col2,col3,col4=st.columns(4)

total_amount = fil_df["Amount"].sum()
total_boxes = fil_df["Boxes Shipped"].sum()

if total_boxes > 0:
    revenue_per_box = total_amount / total_boxes
else:
    revenue_per_box = 0
if not fil_df.empty:
    avg_sale = fil_df["Amount"].mean()
else:
    avg_sale = 0

col1.metric("Total Amount",total_amount)
col2.metric("Total Sales",total_boxes)
col3.metric("Total Revenue Generated",revenue_per_box)
col4.metric("Average Sale",avg_sale)

st.markdown("---")

col1, col2 = st.columns(2)

# Sales by Product (Bar chart)
with col1:
    prod_sales = fil_df.groupby("Product")["Amount"].sum().sort_values(ascending=False).reset_index()
    fig_prod = px.bar(prod_sales, x="Product", y="Amount", title="Sales by Product", color="Product")
    st.plotly_chart(fig_prod, use_container_width=True)

# Sales by Country (Pie chart)
with col2:
    country_sales = fil_df.groupby("Country")["Amount"].sum().reset_index()
    fig_country = px.pie(country_sales, names="Country", values="Amount", title="Sales Distribution by Country")
    st.plotly_chart(fig_country, use_container_width=True)

col3, col4 = st.columns(2)

# Sales Trend Over Time (Line chart)
with col3:
    trend = fil_df.groupby(fil_df["Date"].dt.to_period("M"))["Amount"].sum().reset_index()
    trend["Date"] = trend["Date"].astype(str)
    fig_trend = px.line(trend, x="Date", y="Amount", title="Monthly Sales Trend", markers=True)
    st.plotly_chart(fig_trend, use_container_width=True)

# Top Sales Persons (Horizontal Bar)
with col4:
    top_sales = fil_df.groupby("Sales Person")["Amount"].sum().sort_values(ascending=False).head(10).reset_index()
    fig_sales = px.bar(top_sales, x="Amount", y="Sales Person", orientation="h", title="Top 10 Sales Persons")
    st.plotly_chart(fig_sales, use_container_width=True)

# Boxes Shipped vs Amount (Scatter)
fig_scatter = px.scatter(fil_df, x="Boxes Shipped", y="Amount", color="Product",
                          title="Boxes Shipped vs Revenue", hover_data=["Sales Person", "Country"])
st.plotly_chart(fig_scatter, use_container_width=True)

