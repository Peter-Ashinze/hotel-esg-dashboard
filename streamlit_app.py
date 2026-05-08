
import streamlit as st
import pandas as pd
import plotly.express as px
#import requests


# Page settings
st.set_page_config(
    page_title="Hotel ESG Dashboard",
    page_icon="🌱",
    layout="wide"
)

# Load dataset
df = pd.read_csv("hotel_esg_final.csv")
#Load from Postgresql
#import requests

#API_URL = "http://127.0.0.1:8000"

#response = requests.get(f"{API_URL}/hotels")
#data = response.json()

#df = pd.DataFrame(data)

# Page title
st.title("🌱 Hotel ESG Performance Dashboard")
st.write(
    "This dashboard ranks hotels using ESG performance, carbon performance, "
    "and recommendation score to support sustainable hotel selection."
)

st.divider()

# KPI cards
col1, col2, col3 = st.columns(3)

col1.metric("Total Hotels", len(df))

col2.metric(
    "Average ESG Score",
    round(df["esg_score"].mean(), 2)
)

top_hotel = df.sort_values(
    by="trusted_recommendation_score",
    ascending=False
).iloc[0]

col3.metric(
    "Top Sustainable Hotel",
    top_hotel["name"]
)

st.divider()

# Sidebar filters
st.sidebar.header("Filter Hotels")

city_options = ["All"] + sorted(df["city"].unique().tolist())
selected_city = st.sidebar.selectbox("Select City", city_options)

esg_options = ["All"] + sorted(df["esg_class"].unique().tolist())
selected_esg_class = st.sidebar.selectbox("Select ESG Class", esg_options)

filtered_df = df.copy()

if selected_city != "All":
    filtered_df = filtered_df[filtered_df["city"] == selected_city]

if selected_esg_class != "All":
    filtered_df = filtered_df[filtered_df["esg_class"] == selected_esg_class]

# Main dataset
st.subheader("Hotel ESG Dataset")
st.dataframe(filtered_df, use_container_width=True)

st.divider()

# Top sustainable hotels
st.subheader("Top Sustainable Hotels")

top_hotels = filtered_df.sort_values(
    by="trusted_recommendation_score",
    ascending=False
).head(3)

st.dataframe(top_hotels, use_container_width=True)

fig1 = px.bar(
    top_hotels,
    x="name",
    y="trusted_recommendation_score",
    color="esg_class",
    title="Top Hotels by trusted_Recommendation Score"
)

st.plotly_chart(fig1, use_container_width=True)

st.divider()

# Carbon emissions chart
st.subheader("Lowest Carbon Hotels")

lowest_carbon = filtered_df.sort_values(
    by="co2_per_room",
    ascending=True
).head(10)

fig2 = px.bar(
    lowest_carbon,
    x="name",
    y="co2_per_room",
    color="esg_class",
    title="Lowest CO₂ Hotels per Occupied Room"
)

st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ESG class distribution
st.subheader("ESG Class Distribution")

fig3 = px.pie(
    filtered_df,
    names="esg_class",
    title="Distribution of Hotels by ESG Class"
)

st.plotly_chart(fig3, use_container_width=True)

st.divider()

# AI Trust Layer
st.subheader("AI Trust Layer")

st.dataframe(
    filtered_df[[
        "name",
        "validation_score",
        "confidence_score",
        "confidence_class",
        "anomaly_status",
        "trusted_recommendation_score",
        "trusted_rank"
    ]],
    use_container_width=True
)

st.divider()
# Sustainability nudge
st.subheader("Sustainability Recommendation Nudge")

hotel_names = filtered_df["name"].tolist()

selected_hotel_name = st.selectbox(
    "Select a hotel to find a better sustainable alternative",
    hotel_names
)

selected_hotel = filtered_df[
    filtered_df["name"] == selected_hotel_name
].iloc[0]

selected_city = selected_hotel["city"]

better_options = filtered_df[
    (filtered_df["city"] == selected_city) &
    (filtered_df["name"] != selected_hotel_name) &
    (filtered_df["trusted_recommendation_score"] > selected_hotel["trusted_recommendation_score"])
].copy()

if better_options.empty:
    st.info(
        f"No better sustainable alternative found for {selected_hotel_name} "
        f"in {selected_city}."
    )
else:
    best_alternative = better_options.sort_values(
        by="trusted_recommendation_score",
        ascending=False
    ).iloc[0]

    co2_saving = (
        selected_hotel["co2_per_room"] -
        best_alternative["co2_per_room"]
    )

    esg_improvement = (
        best_alternative["esg_score"] -
        selected_hotel["esg_score"]
    )

    st.success(
        f"Instead of **{selected_hotel['name']}**, choose "
        f"**{best_alternative['name']}** in **{selected_city}**. "
        f"You save **{co2_saving:.2f} kg CO₂e per occupied room** "
        f"and improve ESG score by **{esg_improvement:.2f} points**."
    )
