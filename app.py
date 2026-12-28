
import streamlit as st
import pandas as pd
import preprocessor
import helper
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Olympics Analysis",
    page_icon="🏅",
    layout="wide"
)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    df = pd.read_csv("athlete_events.csv")
    region_df = pd.read_csv("noc_regions.csv")

    df = preprocessor.preprocess(df, region_df)

    return df


df = load_data()


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🏅 Olympics Analysis")

st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/5/5c/Olympic_rings_without_rims.svg",
    width=150
)

user_menu = st.sidebar.radio(
    "Select an Option",
    [
        "Medal Tally",
        "Overall Analysis",
        "Country-wise Analysis",
        "Athlete wise Analysis"
    ]
)


# ==========================================
# 1. MEDAL TALLY
# ==========================================

if user_menu == "Medal Tally":

    st.title("🏅 Olympic Medal Tally")

    years, country = helper.country_year_list(df)

    col1, col2 = st.columns(2)

    with col1:
        selected_year = st.selectbox(
            "Select Year",
            years
        )

    with col2:
        selected_country = st.selectbox(
            "Select Country",
            country
        )

    medal_tally = helper.fetch_medal_tally(
        df,
        selected_year,
        selected_country
    )

    if selected_year == "Overall" and selected_country == "Overall":

        st.header("Overall Olympic Medal Tally")

    elif selected_year != "Overall" and selected_country == "Overall":

        st.header(f"Medal Tally in {selected_year} Olympics")

    elif selected_year == "Overall" and selected_country != "Overall":

        st.header(f"{selected_country} Overall Performance")

    else:

        st.header(
            f"{selected_country} Performance in {selected_year} Olympics"
        )

    st.dataframe(
        medal_tally,
        use_container_width=True,
        hide_index=True
    )

    if not medal_tally.empty:

        st.subheader("Medal Distribution")

        fig = px.bar(
            medal_tally.head(15),
            x="region",
            y=["Gold", "Silver", "Bronze"],
            title="Top 15 Countries by Medal Count",
            barmode="group"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ==========================================
# 2. OVERALL ANALYSIS
# ==========================================

elif user_menu == "Overall Analysis":

    st.title("📊 Overall Olympic Analysis")

    editions = df["Year"].nunique()
    cities = df["City"].nunique()
    sports = df["Sport"].nunique()
    events = df["Event"].nunique()
    athletes = df["Name"].nunique()
    nations = df["region"].nunique()

    st.subheader("Top Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Olympic Editions", editions)
    col2.metric("Host Cities", cities)
    col3.metric("Sports", sports)

    col4, col5, col6 = st.columns(3)

    col4.metric("Events", events)
    col5.metric("Nations", nations)
    col6.metric("Athletes", athletes)

    # --------------------------------------
    # Nations over time
    # --------------------------------------

    st.subheader("Participating Nations Over the Years")

    nations_over_time = helper.data_over_time(
        df, "region"
    )

    fig = px.line(
        nations_over_time,
        x="Edition",
        y="region",
        markers=True,
        title="Participating Nations Over the Years"
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------
    # Events over time
    # --------------------------------------

    st.subheader("Events Over the Years")

    events_over_time = helper.data_over_time(
        df, "Event"
    )

    fig = px.line(
        events_over_time,
        x="Edition",
        y="Event",
        markers=True,
        title="Olympic Events Over the Years"
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------
    # Athletes over time
    # --------------------------------------

    st.subheader("Athletes Over the Years")

    athlete_over_time = helper.data_over_time(
        df, "Name"
    )

    fig = px.line(
        athlete_over_time,
        x="Edition",
        y="Name",
        markers=True,
        title="Athlete Participation Over the Years"
    )

    st.plotly_chart(fig, use_container_width=True)

    # --------------------------------------
    # Events heatmap
    # --------------------------------------

    st.subheader("Number of Events Over Time (Every Sport)")

    x = df.drop_duplicates(
        ["Year", "Sport", "Event"]
    )

    pivot = x.pivot_table(
        index="Sport",
        columns="Year",
        values="Event",
        aggfunc="count"
    ).fillna(0).astype(int)

    fig, ax = plt.subplots(figsize=(20, 12))

    sns.heatmap(
        pivot,
        annot=True,
        fmt="d",
        cmap="viridis",
        ax=ax
    )

    ax.set_title("Events by Sport and Year")

    st.pyplot(fig)
    plt.close(fig)

    # --------------------------------------
    # Most successful athletes
    # --------------------------------------

    st.subheader("Most Successful Athletes")

    sport_list = sorted(
        df["Sport"].dropna().unique().tolist()
    )

    sport_list.insert(0, "Overall")

    selected_sport = st.selectbox(
        "Select a Sport",
        sport_list
    )

    successful_athletes = helper.most_successful(
        df,
        selected_sport
    )

    st.dataframe(
        successful_athletes,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 3. COUNTRY-WISE ANALYSIS
# ==========================================

elif user_menu == "Country-wise Analysis":

    st.title("🌍 Country-wise Analysis")

    country_list = sorted(
        df["region"].dropna().unique().tolist()
    )

    selected_country = st.selectbox(
        "Select a Country",
        country_list
    )

    # --------------------------------------
    # Medal tally
    # --------------------------------------

    st.subheader(
        f"{selected_country} Medal Tally Over the Years"
    )

    country_df = helper.yearwise_medal_tally(
        df,
        selected_country
    )

    fig = px.line(
        country_df,
        x="Year",
        y="Medal",
        markers=True,
        title=f"{selected_country} Medal Tally"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------
    # Country sports heatmap
    # --------------------------------------

    st.subheader(
        f"{selected_country} Performance in Different Sports"
    )

    pt = helper.country_event_heatmap(
        df,
        selected_country
    )

    if not pt.empty:

        fig, ax = plt.subplots(figsize=(12, 8))

        sns.heatmap(
            pt,
            annot=True,
            fmt="d",
            cmap="YlGnBu",
            ax=ax
        )

        st.pyplot(fig)
        plt.close(fig)

    else:

        st.info("No medal data available for this country.")

    # --------------------------------------
    # Top athletes
    # --------------------------------------

    st.subheader(
        f"Top 10 Athletes of {selected_country}"
    )

    top10_df = helper.most_successful_countrywise(
        df,
        selected_country
    )

    st.dataframe(
        top10_df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 4. ATHLETE-WISE ANALYSIS
# ==========================================

elif user_menu == "Athlete wise Analysis":

    st.title("🏃 Athlete-wise Analysis")

    # --------------------------------------
    # Age distribution
    # --------------------------------------

    st.subheader("Distribution of Age")

    # Overall athlete ages
    overall_age = df.dropna(
        subset=["Age"]
    )[["Age"]].copy()

    overall_age["Category"] = "Overall Age"

    # Medalist ages
    medal_age = df[
        df["Medal"].notna()
    ].dropna(
        subset=["Age"]
    )[["Age", "Medal"]].copy()

    medal_age["Category"] = medal_age["Medal"].map({
        "Gold": "Gold Medalist",
        "Silver": "Silver Medalist",
        "Bronze": "Bronze Medalist"
    })

    medal_age = medal_age.dropna(
        subset=["Category"]
    )

    # Combine data
    age_data = pd.concat(
        [
            overall_age,
            medal_age[["Age", "Category"]]
        ],
        ignore_index=True
    )

    if not age_data.empty:

        fig = px.histogram(
            age_data,
            x="Age",
            color="Category",
            marginal="box",
            histnorm="probability density",
            nbins=30,
            barmode="overlay",
            opacity=0.5,
            title="Age Distribution of Olympic Athletes"
        )

        fig.update_layout(
            width=1000,
            height=600,
            xaxis_title="Age",
            yaxis_title="Probability Density"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("Age data is not available.")

    # --------------------------------------
    # Height vs Weight
    # --------------------------------------

    st.subheader("Height vs Weight")

    sport_list = sorted(
        df["Sport"].dropna().unique().tolist()
    )

    sport_list.insert(0, "Overall")

    selected_sport = st.selectbox(
        "Select a Sport",
        sport_list
    )

    temp_df = helper.weight_v_height(
        df,
        selected_sport
    )

    if not temp_df.empty:

        fig = px.scatter(
            temp_df,
            x="Weight",
            y="Height",
            color="Medal",
            symbol="Sex",
            hover_name="Name",
            title="Height vs Weight of Athletes"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("Height and weight data is not available.")

    # --------------------------------------
    # Men vs Women participation
    # --------------------------------------

    st.subheader("Men vs Women Participation Over the Years")

    final = helper.men_vs_women(df)

    fig = px.line(
        final,
        x="Year",
        y=["Male", "Female"],
        markers=True,
        title="Male vs Female Participation"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# FOOTER
# ==========================================

st.sidebar.markdown("---")

st.sidebar.caption(
    "Olympics Data Analysis Project"
)

st.sidebar.caption(
    "Built with Python and Streamlit"
)
