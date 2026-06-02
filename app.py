import streamlit as st
import pandas as pd

st.set_page_config(page_title="Customer Retention Dashboard",
                   layout="wide")

st.title("🏦 Customer Engagement & Retention Analytics Dashboard")
st.markdown(
    "Behavioral Analytics for Customer Retention Strategy"
)

df = pd.read_excel("data.xlsx")

df["IsActiveMember"] = df["IsActiveMember"].replace({
    1: "ACTIVE",
    0: "INACTIVE"
})

# Sidebar Filters
st.sidebar.header("🎯 Customer Filters")

balance_threshold = st.sidebar.slider(
    "Balance Threshold",
    0,
    int(df["Balance"].max()),
    100000
)

salary_threshold = st.sidebar.slider(
    "Salary Threshold",
    0,
    int(df["EstimatedSalary"].max()),
    100000
)

selected_geo = st.sidebar.multiselect(
    "Select Geography",
    df["Geography"].unique(),
    default=df["Geography"].unique()
)

selected_products = st.sidebar.slider(
    "Number of Products",
    int(df["NumOfProducts"].min()),
    int(df["NumOfProducts"].max()),
    (
        int(df["NumOfProducts"].min()),
        int(df["NumOfProducts"].max())
    )
)

# Apply Filters
df = df[df["Geography"].isin(selected_geo)]

df = df[
    (df["NumOfProducts"] >= selected_products[0])
    &
    (df["NumOfProducts"] <= selected_products[1])
]

# KPI Calculations
total_customers = len(df)
avg_balance = df["Balance"].mean()
avg_age = df["Age"].mean()

churn_rate = (df["Exited"].mean()) * 100

# KPI Cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", total_customers)
col2.metric("Churn Rate", f"{churn_rate:.2f}%")
col3.metric("Average Balance", f"₹{avg_balance:,.0f}")
col4.metric("Average Age", f"{avg_age:.0f}")

import plotly.express as px

st.subheader("📊 Engagement vs Churn")

engagement_churn = (
    df.groupby("IsActiveMember")["Exited"]
    .mean()
    .reset_index()
)

engagement_churn["Exited"] = engagement_churn["Exited"] * 100

fig = px.bar(
    engagement_churn,
    x="IsActiveMember",
    y="Exited",
    title="Churn Rate by Activity Status",
    text="Exited"
)

st.plotly_chart(fig, use_container_width=True)
st.subheader("📈 Product Utilization Analysis")

product_churn = (
    df.groupby("NumOfProducts")["Exited"]
    .mean()
    .reset_index()
)

product_churn["Exited"] = round(product_churn["Exited"] * 100, 2)

fig2 = px.bar(
    product_churn,
    x="NumOfProducts",
    y="Exited",
    text="Exited",
    title="Churn Rate by Number of Products"
)

st.plotly_chart(fig2, use_container_width=True)
st.subheader("⭐ High-Value Disengaged Customer Detector")

high_risk = df[
    (df["Balance"] >= balance_threshold)
    & (df["EstimatedSalary"] >= salary_threshold)
    & (
        (df["IsActiveMember"] == 0)
        | (df["IsActiveMember"] == "INACTIVE")
    )
]

st.metric(
    "At-Risk Premium Customers",
    len(high_risk)
)

st.dataframe(
    high_risk[
        [
            "CustomerId",
            "Geography",
            "Balance",
            "EstimatedSalary",
            "NumOfProducts"
        ]
    ]
)
st.subheader("🏆 Relationship Strength Analysis")

relationship_churn = (
    df.groupby("RelationshipScore")["Exited"]
    .mean()
    .reset_index()
)

relationship_churn["Exited"] = round(
    relationship_churn["Exited"] * 100,
    2
)

fig3 = px.line(
    relationship_churn,
    x="RelationshipScore",
    y="Exited",
    markers=True,
    title="Relationship Score vs Churn Rate"
)

st.plotly_chart(fig3, use_container_width=True)

st.subheader("💳 Credit Card Stickiness Analysis")

card_churn = (
    df.groupby("HasCrCard")["Exited"]
    .mean()
    .reset_index()
)

card_churn["Exited"] = round(
    card_churn["Exited"] * 100,
    2
)

card_churn["HasCrCard"] = card_churn["HasCrCard"].replace({
    0: "No Credit Card",
    1: "Has Credit Card"
})

fig4 = px.bar(
    card_churn,
    x="HasCrCard",
    y="Exited",
    text="Exited",
    title="Credit Card Ownership vs Churn"
)

st.plotly_chart(fig4, use_container_width=True)

st.subheader("🌍 Geography-wise Churn")

geo_churn = (
    df.groupby("Geography")["Exited"]
    .mean()
    .reset_index()
)

geo_churn["Exited"] = round(
    geo_churn["Exited"] * 100,
    2
)

fig5 = px.bar(
    geo_churn,
    x="Geography",
    y="Exited",
    text="Exited",
    title="Churn Rate by Geography"
)

st.plotly_chart(fig5, use_container_width=True)

st.subheader("🤝 Sticky Customer Profiles")

df["RelationshipCategory"] = df["RelationshipScore"].replace({
    0: "Weak",
    1: "Moderate",
    2: "Strong",
    3: "Very Strong"
})

sticky_churn = (
    df.groupby("RelationshipCategory")["Exited"]
    .mean()
    .reset_index()
)

sticky_churn["Exited"] = round(
    sticky_churn["Exited"] * 100,
    2
)

fig6 = px.bar(
    sticky_churn,
    x="RelationshipCategory",
    y="Exited",
    text="Exited",
    title="Churn Rate by Relationship Strength"
)

st.plotly_chart(fig6, use_container_width=True)

st.subheader("📌 Engagement Retention Ratio")

active_churn = df[df["IsActiveMember"] == "ACTIVE"]["Exited"].mean() * 100
inactive_churn = df[df["IsActiveMember"] == "INACTIVE"]["Exited"].mean() * 100

col1, col2 = st.columns(2)

col1.metric(
    "Active Customer Churn %",
    f"{active_churn:.2f}%"
)

col2.metric(
    "Inactive Customer Churn %",
    f"{inactive_churn:.2f}%"
)

st.subheader("📋 Executive Recommendations")

st.success("""
1. Focus retention campaigns on inactive customers.
2. Promote multi-product adoption to improve loyalty.
3. Monitor high-value disengaged customers regularly.
4. Strengthen customer relationships through engagement programs.
5. Prioritize retention efforts in high-churn geographies.
""")

active_pct = (df["IsActiveMember"] == "ACTIVE").mean() * 100
avg_salary = df["EstimatedSalary"].mean()
avg_products = df["NumOfProducts"].mean()

df = df[df["Geography"].isin(selected_geo)]

df = df[
    (df["NumOfProducts"] >= selected_products[0])
    &
    (df["NumOfProducts"] <= selected_products[1])
]

st.divider()

st.caption(
    "Developed by Aastha Jadhav | Customer Engagement & Product Utilization Analytics for Retention Strategy"
)