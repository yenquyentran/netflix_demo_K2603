import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import squarify
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import nltk
from nltk.corpus import stopwords
nltk.download("stopwords")

st.set_page_config(page_title="Data Analysis", page_icon="📊", layout="wide")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica']

# =========================
# Colors
# =========================
netflix_red = "#E50914"
light_red = "#FF6B6B"
dark_red = "#B20710"
palette = {
    "Movie": netflix_red,
    "TV Show": light_red
}

# =========================
# Title
# =========================
st.title("📊 Data Analysis")
st.info("Use the filters on the left to explore Netflix titles by type, country, genre, rating, and release year.")

# =========================
# Load and clean data
# =========================
@st.cache_data
def load_data():
    netflix_data = pd.read_csv("data/netflix_titles.csv")

    # Transform
    netflix_data["date_added"] = pd.to_datetime(netflix_data["date_added"], errors="coerce")
    netflix_data["year_added"] = netflix_data["date_added"].dt.year
    netflix_data["month_added"] = netflix_data["date_added"].dt.month

    netflix_data[["duration_number", "unit"]] = netflix_data["duration"].str.split(" ", expand=True)
    netflix_data["duration_number"] = pd.to_numeric(netflix_data["duration_number"], errors="coerce")
    netflix_data["unit"] = netflix_data["unit"].replace({"Season": "season", "Seasons": "season"})

    # Missing values
    netflix_data["director"] = netflix_data["director"].fillna("Unknown")
    netflix_data["cast"] = netflix_data["cast"].fillna("Unknown")
    netflix_data["country"] = netflix_data["country"].fillna("Unknown")
    netflix_data["rating"] = netflix_data["rating"].fillna(netflix_data["rating"].mode()[0])

    # Duplicate rows
    netflix_data = netflix_data.drop_duplicates(subset=["title", "release_year", "director"])

    # Maturity level
    def classify_maturity(rating):
        if rating in ['TV-Y', 'TV-Y7', 'TV-G', 'G']:
            return 'Kids'
        elif rating in ['PG', 'TV-PG']:
            return 'Family'
        elif rating in ['PG-13', 'TV-14']:
            return 'Teen'
        else:
            return 'Mature'

    netflix_data["maturity_level"] = netflix_data["rating"].apply(classify_maturity)

    return netflix_data

netflix_data = load_data()

# =========================
# Sidebar filters
# =========================
with st.sidebar:
    st.header("🎛️ Filters")

    type_options = sorted(netflix_data["type"].dropna().unique())
    selected_type = st.multiselect("Type", type_options, default=type_options)

    rating_options = sorted(netflix_data["rating"].dropna().unique())
    selected_rating = st.multiselect("Rating", rating_options, default=rating_options)

    country_options = sorted(
        netflix_data["country"].dropna().str.split(",").explode().str.strip().unique()
    )
    selected_countries = st.multiselect("Country", country_options)

    genre_options = sorted(
        netflix_data["listed_in"].dropna().str.split(",").explode().str.strip().unique()
    )
    selected_genres = st.multiselect("Genre", genre_options)

    min_year = int(netflix_data["release_year"].min())
    max_year = int(netflix_data["release_year"].max())
    selected_years = st.slider(
        "Release Year",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

# =========================
# Apply filters
# =========================
filtered_data = netflix_data[
    (netflix_data["type"].isin(selected_type)) &
    (netflix_data["rating"].isin(selected_rating)) &
    (netflix_data["release_year"].between(selected_years[0], selected_years[1]))
].copy()

if selected_countries:
    filtered_data = filtered_data[
        filtered_data["country"].apply(
            lambda x: any(c in [i.strip() for i in str(x).split(",")] for c in selected_countries)
        )
    ]

if selected_genres:
    filtered_data = filtered_data[
        filtered_data["listed_in"].apply(
            lambda x: any(g in [i.strip() for i in str(x).split(",")] for g in selected_genres)
        )
    ]


# =========================
# Tabs
# =========================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "1. Overview",
    "2. Content Analysis",
    "3. Geographic Analysis",
    "4. Rating & Maturity",
    "5. Duration Insights",
    "6. Word Cloud"
])

# =========================
# TAB 1: OVERVIEW
# =========================

with tab1:
    st.subheader("KPI Overview & Trend")
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Titles", len(filtered_data))

    with col2:
        st.metric("Movies", len(filtered_data[filtered_data["type"] == "Movie"]))

    with col3:
        st.metric("TV Shows", len(filtered_data[filtered_data["type"] == "TV Show"]))

    with col4:
        total_genres = filtered_data["listed_in"].str.split(",").explode().str.strip().nunique() if len(filtered_data) > 0 else 0
        st.metric("#. Genres", total_genres)

    with col5:
        total_countries = filtered_data["country"].str.split(",").explode().str.strip().nunique() if len(filtered_data) > 0 else 0
        st.metric("#. Countries", total_countries)

    if filtered_data.empty:
        st.warning("No data matches the selected filters.")
        st.stop()
    
   
    import time
    col1, col2 = st.columns(2)
    ## dùng plotly để rê chuột được
    with col1:
        count_by_year = filtered_data["release_year"].value_counts().sort_index().reset_index()
        count_by_year.columns = ["release_year", "count"]

        fig_year = px.line(
            count_by_year,
            x="release_year",
            y="count",
            markers=True,
            title="Trend by Release Year"
        )
        fig_year.update_traces(line_color=netflix_red)
        fig_year.update_layout(xaxis_title="Year", yaxis_title="Number of Releases")
        st.plotly_chart(fig_year, use_container_width=True)
    
    ##khi không làm animation cho biểu đồ 1
    with col2:
        heatmap_data = pd.pivot_table(
            filtered_data,
            index="month_added",
            columns="year_added",
            values="show_id",
            aggfunc="count",
            fill_value=0
        )

        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        heatmap_data = heatmap_data.reindex(range(1, 13))

        fig_heatmap = px.imshow(
            heatmap_data,
            aspect="auto",
            color_continuous_scale="Reds",
            labels=dict(x="Year Added", y="Month Added", color="Count"),
            title="Netflix Content Added by Year and Month"
        )
        fig_heatmap.update_yaxes(
            tickmode="array",
            tickvals=list(range(1, 13)),
            ticktext=month_labels
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)

# =========================
# TAB 2: CONTENT ANALYSIS
# =========================
with tab2:
    st.subheader("Content Type and Additions Over Time")

    col1, col2 = st.columns(2)

    with col1:
        type_value_count = filtered_data["type"].value_counts().reset_index()
        type_value_count.columns = ["type", "count"]

        fig_donut = px.pie(
            type_value_count,
            names="type",
            values="count",
            hole=0.5,
            title="Netflix Content Type Proportion",
            color="type",
            color_discrete_map=palette
        )
        fig_donut.update_traces(
            texttemplate="%{label},<br>%{value:,}<br>%{percent}",
            textposition="inside",
            insidetextorientation="horizontal" )  # 👈 FIX xéo)
        fig_donut.update_layout(showlegend=False)
        st.plotly_chart(fig_donut, use_container_width=True)

    with col2:
        pivot_content = pd.pivot_table(
            filtered_data,
            index="year_added",
            columns="type",
            values="show_id",
            aggfunc="count",
            fill_value=0
        )

        pivot_content = pivot_content[pivot_content.index > 2010].sort_index().reset_index()
        pivot_content["total"] = pivot_content.drop(columns="year_added").sum(axis=1)

        fig_bar = go.Figure()
        if "Movie" in pivot_content.columns:
            fig_bar.add_trace(go.Bar(
                x=pivot_content["year_added"],
                y=pivot_content["Movie"],
                name="Movie",
                marker_color=netflix_red
            ))
        if "TV Show" in pivot_content.columns:
            fig_bar.add_trace(go.Bar(
                x=pivot_content["year_added"],
                y=pivot_content["TV Show"],
                name="TV Show",
                marker_color=light_red
            ))
        for i, row in pivot_content.iterrows():
            fig_bar.add_annotation(
                x=row["year_added"],
                y=row["total"],
                text=f"{int(row['total']):,}",
                showarrow=False,
                yshift=10
            )

        fig_bar.update_layout(
            barmode="stack",
            title="Number of Movies and TV Shows Added to Netflix by Year",
            xaxis_title="Year Added",
            yaxis_title="Number of Titles"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# =========================
# TAB 3: GEOGRAPHIC ANALYSIS
# =========================
with tab3:
    st.subheader("Top Countries by Content Production")

    df_country_type = filtered_data[["country", "type"]].copy()
    df_country_type["country"] = df_country_type["country"].str.split(",")
    df_country_type = df_country_type.explode("country")
    df_country_type["country"] = df_country_type["country"].str.strip()

    total_titles_by_country = (
        df_country_type["country"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    total_titles_by_country.columns = ["country", "count"]

    top_10_countries = total_titles_by_country["country"].tolist()

    pivot = (
        df_country_type[df_country_type["country"].isin(top_10_countries)]
        .groupby(["country", "type"])
        .size()
        .reset_index(name="count")
    )

    col1, col2 = st.columns(2)

    with col1:
        fig, ax = plt.subplots(figsize=(6, 3))

        sizes = total_titles_by_country["count"]
        labels = total_titles_by_country["country"] + "\n" + total_titles_by_country["count"].astype(str)

        colors = sns.light_palette(netflix_red, n_colors=len(sizes), reverse=True)

        squarify.plot(
            sizes=sizes,
            label=labels,
            color=colors,
            alpha=0.95,
            edgecolor="white",
            linewidth=2,text_kwargs={'fontsize': 6,'fontweight': 'normal','family': 'Calibri', 'color': "black"}, 
            ax=ax
        )

        ax.set_title("Top 10 Countries by Total Titles", fontsize=8, fontweight="bold")
        ax.set_facecolor("white")
        fig.patch.set_facecolor("white")
        ax.axis("off")

        st.pyplot(fig, use_container_width=True)

    with col2:
        fig_country_type = px.bar(
            pivot,
            x="country",
            y="count",
            color="type",
            title="Movies vs TV Shows in Top 10 Countries",
            color_discrete_map=palette
        )
        fig_country_type.update_layout(barmode="stack", xaxis_tickangle=-45)
        st.plotly_chart(fig_country_type, use_container_width=True)

# =========================
# TAB 4: RATING & MATURITY
# =========================
with tab4:
    st.subheader("Audience Maturity Analysis")

    col1, col2 = st.columns(2)

    with col1:
        maturity_count = (
            filtered_data.groupby(["maturity_level", "type"])
            .size()
            .reset_index(name="count")
        )

        maturity_order = ["Kids", "Family", "Teen", "Mature"]

        fig_maturity = px.bar(
            maturity_count,
            x="maturity_level",
            y="count",
            color="type",
            barmode="group",
            category_orders={"maturity_level": maturity_order},
            color_discrete_map=palette,
            title="Maturity Level by Content Type"
        )
        st.plotly_chart(fig_maturity, use_container_width=True)

    with col2:
        df_maturity_country = filtered_data[["country", "maturity_level"]].copy()
        df_maturity_country["country"] = df_maturity_country["country"].str.split(",")
        df_maturity_country = df_maturity_country.explode("country")
        df_maturity_country["country"] = df_maturity_country["country"].str.strip()

        df_maturity_group = (
            df_maturity_country
            .groupby(["country", "maturity_level"])
            .size()
            .reset_index(name="count")
        )

        top_10_countries = (
            filtered_data["country"]
            .str.split(",")
            .explode()
            .str.strip()
            .value_counts()
            .head(10)
            .index
            .tolist()
        )

        df_maturity_group = df_maturity_group[
            df_maturity_group["country"].isin(top_10_countries)
        ]

        pivot_maturity = df_maturity_group.pivot(
            index="country",
            columns="maturity_level",
            values="count"
        ).fillna(0)

        for col in ["Kids", "Family", "Teen", "Mature"]:
            if col not in pivot_maturity.columns:
                pivot_maturity[col] = 0

        pivot_maturity = pivot_maturity[["Kids", "Family", "Teen", "Mature"]]

        fig_maturity_heat = px.imshow(
            pivot_maturity,
            aspect="auto",
            color_continuous_scale="Reds",
            labels=dict(x="Maturity Level", y="Country", color="Count"),
            title="Content Maturity by Country (Top 10 Countries)"
        )
        st.plotly_chart(fig_maturity_heat, use_container_width=True)

# =========================
# TAB 5: DURATION INSIGHTS
# =========================
movies = filtered_data[filtered_data["type"] == "Movie"].copy()
tv_shows = filtered_data[filtered_data["type"] == "TV Show"].copy()

avg_movie = round(movies["duration_number"].mean(), 2) if len(movies) > 0 else 0
med_movie = round(movies["duration_number"].median(), 2) if len(movies) > 0 else 0
avg_tv = round(tv_shows["duration_number"].mean(), 2) if len(tv_shows) > 0 else 0
med_tv = round(tv_shows["duration_number"].median(), 2) if len(tv_shows) > 0 else 0

with tab5:
    
    st.subheader("Duration Insights for Movies and TV Shows")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg Movie Duration", f"{avg_movie} min")
    with col2:
        st.metric("Median Movie Duration", f"{med_movie} min")
    with col3:
        st.metric("Avg TV Show Length", f"{avg_tv} seasons")
    with col4:
        st.metric("Median TV Show Length", f"{med_tv} seasons")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if len(movies) > 0:
            fig_movie_box = px.box(
                movies,
                y="duration_number",
                title="Distribution of Movie Duration"
            )
            fig_movie_box.update_traces(marker_color=light_red)
            st.plotly_chart(fig_movie_box, use_container_width=True)
    with col2:
        if len(tv_shows) > 0:
            fig_tv_box = px.box(
                tv_shows,
                y="duration_number",
                title="Distribution of TV Show Seasons"
            )
            fig_tv_box.update_traces(marker_color=netflix_red)
            st.plotly_chart(fig_tv_box, use_container_width=True)
    with col3:
        if len(tv_shows) > 0:
            top_tv = tv_shows.sort_values("duration_number", ascending=False).head(10)
            fig_top_tv = px.bar(
                top_tv.sort_values("duration_number"),
                x="duration_number",
                y="title",
                orientation="h",
                title="Top 10 TV Shows with Most Seasons",
                color_discrete_sequence=[light_red]
            )
            st.plotly_chart(fig_top_tv, use_container_width=True)
    with col4:
        if len(movies) > 0:
            top_movie = movies.sort_values("duration_number", ascending=False).head(10)
            fig_top_movie = px.bar(
                top_movie.sort_values("duration_number"),
                x="duration_number",
                y="title",
                orientation="h",
                title="Top 10 Longest Movies",
                color_discrete_sequence=[netflix_red]
            )
            st.plotly_chart(fig_top_movie, use_container_width=True)

# =========================
# TAB 6: WORD CLOUD
# =========================
with tab6:
    st.subheader("Description Word Cloud")

    try:
        stop_words_eng = set(stopwords.words("english"))
        all_description = " ".join(filtered_data["description"].astype(str))

        wordcloud_netflix = WordCloud(
            width=1200,
            height=600,
            stopwords=stop_words_eng,
            background_color="white",
            colormap="Reds",
            min_font_size=10
        ).generate(all_description)

        fig, ax = plt.subplots(figsize=(14, 6))
        ax.imshow(wordcloud_netflix, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig)

    except Exception:
        st.warning("Word cloud could not be generated. Make sure NLTK stopwords are available.")

# =========================
# Raw data preview
# =========================
with st.expander("📄 Raw data preview"):
    st.dataframe(filtered_data, use_container_width=True)