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

st.set_page_config(page_title="Data Analysis", layout="wide")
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
st.title("Netflix Titles Analysis")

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
# Sidebar
# =========================
st.markdown(
    """
    <style>
    [data-testid="stSidebarNav"] {
        display: none;
    }
    </style>
    """,
    unsafe_allow_html=True
)
with st.sidebar:
    st.page_link("Home.py", label="Home")
    st.page_link("pages/2_Data_Cleaning.py", label="Data Cleaning")
    st.page_link("pages/3_Data_Analysis.py", label="Data Analysis")
    st.page_link("pages/4_Data_Ana_MatSea.py", label="Data Analysis MatSea")
    st.page_link("pages/5_Data_Ana_no_tab.py", label="Data Analysis no tab")
    st.page_link("pages/6_Recommendation_system.py", label="Recommendation system")
    st.page_link("pages/7_About_Me.py", label="About Me")

    st.markdown("<hr style='border: 1px solid #444; margin: 20px 0;'>", unsafe_allow_html=True) ## thanh divider
    st.header("🎛️ Filters")

    type_options = sorted(netflix_data["type"].dropna().unique())
    selected_type = st.multiselect("Type", type_options)

    rating_options = sorted(netflix_data["rating"].dropna().unique())
    selected_rating = st.multiselect("Rating", rating_options)

    country_options = sorted(netflix_data["country"].dropna().str.split(",").explode().str.strip().unique())
    selected_countries = st.multiselect("Country", country_options)

    genre_options = sorted(netflix_data["listed_in"].dropna().str.split(",").explode().str.strip().unique())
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
    netflix_data["release_year"].between(selected_years[0], selected_years[1])
].copy()

if selected_type:
    filtered_data = filtered_data[filtered_data["type"].isin(selected_type)]

if selected_rating:
    filtered_data = filtered_data[filtered_data["rating"].isin(selected_rating)]

if selected_countries:
    filtered_data = filtered_data[
        filtered_data["country_list"].apply(lambda lst: any(c in lst for c in selected_countries))
    ]

if selected_genres:
    filtered_data = filtered_data[
        filtered_data["genre_list"].apply(lambda lst: any(g in lst for g in selected_genres))
    ]

if filtered_data.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# =========================
# Derived data
# =========================
movies = filtered_data[filtered_data["type"] == "Movie"].copy()
tv_shows = filtered_data[filtered_data["type"] == "TV Show"].copy()

df_country_type = filtered_data[["country", "type"]].copy()
df_country_type["country"] = df_country_type["country"].str.split(",")
df_country_type = df_country_type.explode("country")
df_country_type["country"] = df_country_type["country"].str.strip()

content_type_count = filtered_data["type"].value_counts().reset_index()
content_type_count.columns = ["type", "count"]

movie_by_year = (movies[movies["release_year"] >= 2000]["release_year"].value_counts().sort_index().reset_index())
movie_by_year.columns = ["release_year", "count"]

tv_by_year = (tv_shows[tv_shows["release_year"] >= 2000]["release_year"].value_counts().sort_index().reset_index())
tv_by_year.columns = ["release_year", "count"]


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
sns.set_style("whitegrid")

with tab1:
    st.subheader("KPI Overview & Trend")
    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        st.metric("Total Titles", len(filtered_data))
        
    with col2:
        total_countries = filtered_data["country"].str.split(",").explode().str.strip().nunique() if len(filtered_data) > 0 else 0
        st.metric("#. Countries", total_countries)

    with col3:
        st.metric("Movies", len(movies))

    with col4:
        st.metric("TV Shows", len(tv_shows))

    with col5:
        average_movie_duration = movies['duration_number'].mean()
        st.metric(label="Avg. Movies Duration",value=f"{average_movie_duration:.1f} min")

    with col6:
        average_tv_show_length = tv_shows['duration_number'].mean()
        st.metric(label="Avg. TV Shows Length",value=f"{average_tv_show_length:.1f} seasons")


    if filtered_data.empty:
        st.warning("No data matches the selected filters.")
        st.stop()
    
   
    import time
    col1, col2 = st.columns(2)
    with col1:
        count_by_year = filtered_data["release_year"].value_counts().sort_index().reset_index()
        count_by_year.columns = ["release_year", "count"]
        ## viết như lúc học cũng được nhưng sớm bị lỗi
        # sns.lineplot(data = count_by_year, x = 'release_year', y = 'count', marker='o',  color = netflix_red)
        # plt.xticks( rotation=90, fontsize=8)
        # plt.yticks( rotation=90, fontsize=8)
        # plt.xlabel("Year", fontsize=8)
        # plt.ylabel("Number of Releases", fontsize=8)
        # plt.title("Trend by released year", fontsize=10)
        # st.pyplot()
        
    ## viết như vầy sẽ tốt hơn
        fig, ax = plt.subplots(figsize = (8,6))
        sns.lineplot(data=count_by_year,x="release_year",y="count",marker="o",color=netflix_red,ax=ax)
        ax.set_title("Trend by released year", fontsize=10)
        ax.set_xlabel("Year", fontsize=8)
        ax.set_ylabel("Number of Releases", fontsize=8)
        ax.tick_params(axis='x', labelsize=8, rotation=90)
        ax.tick_params(axis='y', labelsize=8)
        st.pyplot(fig, use_container_width=True)

    with col2:
        fig, ax = plt.subplots(figsize = (8,6))
        pivot_date_added = pd.pivot_table(netflix_data, index = "month_added", columns = "year_added", values = "show_id", aggfunc= "count", fill_value= 0)
        sns.heatmap(pivot_date_added, cmap = "Reds", annot = True,annot_kws={"size": 8}, fmt = ".0f", ax = ax, cbar_kws={"shrink": 0.85})## cái thanh color bar bên phải tốn diện tích, thu nó lại cho cân hơn nên dùng cbar_kws={"shrink": 0.85}
        ax.set_title("Netflix Content Added by Year and Month", fontsize=10)
        ax.set_yticks([i + 0.5 for i in range(12)])
        ax.set_yticklabels(
            ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
            fontsize=8
        )
        ax.tick_params(axis="x", rotation=90, labelsize=8)
        ax.tick_params(axis="y", labelsize=8)
        ax.set_xlabel("Year added", fontsize=8)
        ax.set_ylabel("Month added", fontsize=8)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)

# =========================
# TAB 2: CONTENT ANALYSIS
# =========================
with tab2:
    st.subheader("Content Type and Additions Over Time")

    col1, col2 = st.columns(2)

    # with col1:
        # plt.subplots(figsize = (4,4))
        # type_value_count = filtered_data["type"].value_counts()
        
        # plt.pie(type_value_count,
        # labels = [f"{type_value_count.index[i]} : {type_value_count.values[i]} titles" for i in range(len(type_value_count))],
        # autopct='%1.1f%%',
        # colors=palette.values(),
        # wedgeprops= {"width": 0.5}, ## tạo donut, width: độ dày của vòng tròn bên trong
        # pctdistance= 0.75,textprops={'fontsize': 8})
        
        # plt.title("Netflix Content Type Proportion", fontsize=10)
        # st.pyplot()
## viết như vầy thì tốt hơn
    with col1:
        fig, ax = plt.subplots(figsize=(6, 4))
        type_value_count = filtered_data["type"].value_counts().reset_index()
        type_value_count.columns = ["type", "count"]
        labels = [f"{type_value_count['type'][i]}: {type_value_count['count'][i]} titles"
            for i in range(len(type_value_count))]
        ax.pie(
            type_value_count["count"],
            labels=labels,
            autopct='%1.1f%%',
            colors=list(palette.values()),
            wedgeprops={"width": 0.5},labeldistance=1.1,
            pctdistance=0.65,
            radius = 0.7
        )
        ax.axis('equal')
        ax.set_title("Netflix Content Type Proportion", fontsize=10)
        ax.axis('equal')
        fig.tight_layout()
        st.pyplot(fig)


    with col2:
        fig, ax = plt.subplots(figsize=(8, 6))
        pivot_content_date_added = pd.pivot_table(filtered_data, index = "year_added", columns = "type", values = "show_id", aggfunc= "count", fill_value= 0)
        pivot_content_date_added = pivot_content_date_added[pivot_content_date_added.index > 2010].sort_index()
        totals = pivot_content_date_added.sum(axis = 1)
        
        pivot_content_date_added.plot(kind = "bar", stacked = True, color = [netflix_red, light_red], ax = ax)
        
        for i, total in enumerate(totals):
            plt.text(i, total, int(total), ha = "center", va = "bottom", fontsize = 9, color = "black")
        ax.legend(fontsize=8, loc="upper left")
        ax.set_title("Number of Movies and TV Shows added to Netflix by Year", fontsize=10)
        ax.set_xlabel("Year", fontsize=8)
        ax.set_ylabel("Number of Titles", fontsize=8)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
        ax.tick_params(axis="y", labelsize=8)

        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)

# =========================
# TAB 3: GEOGRAPHIC ANALYSIS
# =========================
with tab3:
    st.subheader("Top Countries by Content Production")

    df_country_type = filtered_data[["country", "type"]].copy()
    df_country_type["country"] = df_country_type["country"].str.split(",")
    df_country_type = df_country_type.explode("country")
    df_country_type["country"] = df_country_type["country"].str.strip()

    total_titles_by_country = (df_country_type["country"].value_counts().head(10).reset_index())
    total_titles_by_country.columns = ["country", "count"]

    top_10_countries = total_titles_by_country["country"]
    type_by_country = (df_country_type.groupby(["country", "type"]).size().reset_index(name="count"))
    pivot = type_by_country.pivot(index="country", columns="type", values="count").fillna(0)
    pivot = pivot.loc[top_10_countries]

    col1, col2 = st.columns(2)

    with col1:
        fig1, ax1 = plt.subplots(figsize=(8, 6))

        sns.barplot(
            data=total_titles_by_country,
            x="count",
            y="country",
            color=light_red,
            ax=ax1
        )

        for container in ax1.containers:
            ax1.bar_label(container, fontsize=8)

        ax1.set_ylabel("")
        ax1.set_title("Top 10 countries which produce the most content on Netflix", fontsize=10)
        fig1.tight_layout()
        st.pyplot(fig1, use_container_width=True)

    # dùng cột nó không cân đều 2 bên lắm
    with col2:
        fig2, ax2 = plt.subplots(figsize=(8, 6))

        pivot.plot(
            kind="bar",
            stacked=True,
            color=[netflix_red, light_red],
            ax=ax2
        )

        ax2.set_title("Movies vs TV Shows in Top 10 Countries", fontsize=10)
        ax2.set_xlabel("Country")
        ax2.set_ylabel("Number of Titles")
        ax2.legend(title="Type", fontsize=8)
        ax2.tick_params(axis="x", rotation=0)
        fig2.tight_layout()
        st.pyplot(fig2, use_container_width=True)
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

# =========================
# # Raw data preview
# # =========================
# with st.expander("📄 Raw data preview"):
#     st.dataframe(filtered_data, use_container_width=True)