import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# =========================
# Page config
# =========================
st.set_page_config(page_title="Netflix Titles Analysis", layout="wide")


# =========================
# Colors / constants
# =========================
NETFLIX_RED = "#E50914"
LIGHT_RED = "#FF6B6B"
DARK_BG = "#0f0f0f"
CHART_BG = "#2b2b2b"
CARD_BG = "#1f1f1f"
FONT_COLOR = "white"
AXIS_GRAY = "#9CA3AF"
MUTED_GRAY = "#8f8f8f"
SOFT_GRAY = "#BFBFBF"

PALETTE = {
    "Movie": NETFLIX_RED,
    "TV Show": LIGHT_RED
}


# =========================
# Global CSS
# =========================
st.markdown(
    f"""
    <style>
    [data-testid="stSidebarNav"] {{
        display: none;
    }}

    .stApp {{
        background-color: {DARK_BG};
        color: white;
    }}

    h1, h2, h3 {{
        color: #FFFFFF !important;
    }}

    h4 {{
        color: #E5E5E5 !important;
    }}

    p, span, label {{
        color: #DDDDDD !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: #151515;
    }}

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] h5,
    section[data-testid="stSidebar"] h6,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div {{
        color: white !important;
    }}

    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
        background-color: #2b2b2b !important;
        color: white !important;
        border: 1px solid #555 !important;
    }}

    section[data-testid="stSidebar"] div[data-baseweb="tag"] {{
        background-color: {NETFLIX_RED} !important;
        color: white !important;
    }}

    section[data-testid="stSidebar"] div[data-baseweb="tag"] span {{
        color: white !important;
    }}

    ul[role="listbox"] {{
        background-color: #2b2b2b !important;
        color: white !important;
        border: 1px solid #555 !important;
    }}

    ul[role="listbox"] li {{
        background-color: #2b2b2b !important;
        color: white !important;
    }}

    ul[role="listbox"] li:hover {{
        background-color: #444 !important;
    }}

    input {{
        color: white !important;
    }}

    section[data-testid="stSidebar"] [data-baseweb="slider"] * {{
        color: white !important;
    }}

    div[data-testid="stAlert"] {{
        background-color: #1f1f1f;
        color: white;
        border: 1px solid #444;
        border-radius: 10px;
    }}

    div[data-testid="stPlotlyChart"] > div {{
        border-radius: 18px;
        overflow: hidden;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# =========================
# Helpers
# =========================
def style_standard_chart(
    fig,
    *,
    height=300,
    x_title=None,
    y_title=None,
    showlegend=False,
    margin=None
):
    if margin is None:
        margin = dict(t=60, l=80, r=40, b=40)

    fig.update_layout(
        height=height,
        showlegend=showlegend,
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font=dict(color=FONT_COLOR, family="Arial"),
        title_font=dict(size=16, color="white"),
        margin=margin
    )

    fig.update_xaxes(
        title=x_title,
        title_font=dict(color=AXIS_GRAY),
        tickfont=dict(color=AXIS_GRAY),
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        title=y_title,
        title_font=dict(color=AXIS_GRAY),
        tickfont=dict(color=AXIS_GRAY),
        showgrid=False,
        zeroline=False
    )

    return fig


def safe_series_for_card(df, x_col, y_col):
    if df.empty:
        return {"x": [0], "y": [0]}
    return {"x": df[x_col], "y": df[y_col]}


def build_kpi_card(title, value, subtitle, chart_type="area", data=None, color=NETFLIX_RED):
    fig = make_subplots(
        rows=1,
        cols=2,
        specs=[[{"type": "xy"}, {"type": "domain" if chart_type == "donut" else "xy"}]],
        column_widths=[0.48, 0.52],
        horizontal_spacing=0.02
    )

    if chart_type == "donut":
        if data is None or data.empty:
            data = pd.DataFrame({"type": ["No Data"], "count": [1]})

        fig.add_trace(
            go.Pie(
                labels=data["type"],
                values=data["count"],
                hole=0.68,
                sort=False,
                marker=dict(
                    colors=[PALETTE.get(t, NETFLIX_RED) for t in data["type"]],
                    line=dict(color=CARD_BG, width=2)
                ),
                texttemplate="%{label}: %{value:,}",
                textposition="outside",
                textfont=dict(size=10, color="white"),
                hovertemplate="<b>%{label}</b><br>Count: %{value:,}<extra></extra>",
                showlegend=False
            ),
            row=1,
            col=2
        )
    else:
        if not data or len(data["x"]) == 0:
            data = {"x": [0], "y": [0]}

        fill_rgba = "rgba(229,9,20,0.12)" if color == NETFLIX_RED else "rgba(255,107,107,0.12)"

        fig.add_trace(
            go.Scatter(
                x=data["x"],
                y=data["y"],
                mode="lines",
                line=dict(color=color, width=2),
                fill="tozeroy",
                fillcolor=fill_rgba,
                hoverinfo="skip",
                showlegend=False
            ),
            row=1,
            col=2
        )

        fig.update_xaxes(visible=False, row=1, col=2)
        fig.update_yaxes(visible=False, row=1, col=2)

    fig.update_layout(
        height=150,
        margin=dict(t=8, b=8, l=8, r=8),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(color="white"),
        annotations=[
            dict(
                x=0.06, y=0.82, xref="paper", yref="paper",
                text=title, showarrow=False, align="left",
                font=dict(size=11, color=SOFT_GRAY)
            ),
            dict(
                x=0.06, y=0.56, xref="paper", yref="paper",
                text=f"<b>{value:,}</b>", showarrow=False, align="left",
                font=dict(size=24, color="white")
            ),
            dict(
                x=0.06, y=0.36, xref="paper", yref="paper",
                text=subtitle, showarrow=False, align="left",
                font=dict(size=9, color=MUTED_GRAY)
            )
        ]
    )

    fig.update_xaxes(visible=False, row=1, col=1)
    fig.update_yaxes(visible=False, row=1, col=1)

    return fig

def build_lollipop_chart(
    df,
    x_col,
    y_col,
    title,
    x_title,
    point_color,
    line_color=None,
    height=320
):
    if line_color is None:
        line_color = point_color

    df_plot = df.sort_values(x_col, ascending=True).copy()

    fig = go.Figure()

    # Vẽ line ngang cho từng item
    for _, row in df_plot.iterrows():
        fig.add_shape(
            type="line",
            x0=0,
            y0=row[y_col],
            x1=row[x_col],
            y1=row[y_col],
            line=dict(color=line_color, width=3)
        )

    # Vẽ điểm tròn ở cuối line
    fig.add_trace(
        go.Scatter(
            x=df_plot[x_col],
            y=df_plot[y_col],
            mode="markers+text",
            marker=dict(
                color=point_color,
                size=12
            ),
            text=df_plot[x_col],
            textposition="middle right",
            textfont=dict(color="white", size=10),
            hovertemplate=f"<b>%{{y}}</b><br>{x_title}: %{{x}}<extra></extra>",
            showlegend=False
        )
    )

    fig.update_layout(
    title=dict(
        text=title,
        font=dict(color="white", size=16)
    ),
    height=height,
    paper_bgcolor=CHART_BG,
    plot_bgcolor=CHART_BG,
    font=dict(color=FONT_COLOR, family="Arial"),
    margin=dict(t=60, l=120, r=60, b=40)
)

    fig.update_xaxes(
        title=x_title,
        title_font=dict(color=AXIS_GRAY),
        tickfont=dict(color=AXIS_GRAY),
        showgrid=False,
        zeroline=False,
        range=[0, df_plot[x_col].max() * 1.15]
    )

    fig.update_yaxes(
        title="Title",
        title_font=dict(color=AXIS_GRAY),
        tickfont=dict(color=AXIS_GRAY),
        showgrid=False,
        zeroline=False
    )

    return fig


def classify_maturity(rating):
    if rating in ["TV-Y", "TV-Y7", "TV-G", "G"]:
        return "Kids"
    if rating in ["PG", "TV-PG"]:
        return "Family"
    if rating in ["PG-13", "TV-14"]:
        return "Teen"
    return "Mature"


# =========================
# Load data
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")

    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    df["year_added"] = df["date_added"].dt.year
    df["month_added"] = df["date_added"].dt.month

    duration_split = df["duration"].astype(str).str.extract(r"(\d+)\s+(\w+)")
    df["duration_number"] = pd.to_numeric(duration_split[0], errors="coerce")
    df["unit"] = duration_split[1].str.lower().replace({"seasons": "season"})

    df["director"] = df["director"].fillna("Unknown")
    df["cast"] = df["cast"].fillna("Unknown")
    df["country"] = df["country"].fillna("Unknown")
    df["listed_in"] = df["listed_in"].fillna("Unknown")

    rating_mode = df["rating"].mode()
    fill_rating = rating_mode.iloc[0] if not rating_mode.empty else "Unknown"
    df["rating"] = df["rating"].fillna(fill_rating)

    if "show_id" in df.columns:
        df = df.drop_duplicates(subset=["show_id"])
    else:
        df = df.drop_duplicates(subset=["title", "release_year", "director"])

    df["country_list"] = df["country"].apply(lambda x: [i.strip() for i in str(x).split(",")])
    df["genre_list"] = df["listed_in"].apply(lambda x: [i.strip() for i in str(x).split(",")])

    df["maturity_level"] = df["rating"].apply(classify_maturity)

    return df


netflix_data = load_data()


# =========================
# Title
# =========================
st.markdown("<h1 style='color:white;text-align: center;'>Netflix Title Analysis</h1>", unsafe_allow_html=True)

# =========================
# Sidebar
# =========================
with st.sidebar:
    st.page_link("Home.py", label="Home")
    st.page_link("pages/2_Data_Cleaning.py", label="Data Cleaning")
    st.page_link("pages/3_Data_Analysis.py", label="Data Analysis")
    st.page_link("pages/4_Data_Ana_MatSea.py", label="Data Analysis MatSea")
    st.page_link("pages/5_Data_Ana_no_tab.py", label="Data Analysis no tab")
    st.page_link("pages/6_Recommendation_system.py", label="Recommendation system")
    st.page_link("pages/7_About_Me.py", label="About Me")

    st.markdown("<hr style='border: 1px solid #444; margin: 20px 0;'>", unsafe_allow_html=True)
    st.header("🎛️ Filters")

    type_options = sorted(netflix_data["type"].dropna().unique())
    selected_type = st.multiselect("Type", type_options)

    rating_options = sorted(netflix_data["rating"].dropna().unique())
    selected_rating = st.multiselect("Rating", rating_options)

    country_options = sorted(netflix_data["country"].explode().astype(str) if False else
                             netflix_data["country"].dropna().str.split(",").explode().str.strip().unique())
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
# Optional active filters summary
# =========================
active_filters = []
if selected_type:
    active_filters.append(f"Type: {', '.join(selected_type)}")
if selected_rating:
    active_filters.append(f"Rating: {', '.join(selected_rating)}")
if selected_countries:
    short_countries = ", ".join(selected_countries[:3]) + ("..." if len(selected_countries) > 3 else "")
    active_filters.append(f"Country: {short_countries}")
if selected_genres:
    short_genres = ", ".join(selected_genres[:3]) + ("..." if len(selected_genres) > 3 else "")
    active_filters.append(f"Genre: {short_genres}")

if active_filters:
    st.info(" | ".join(active_filters))


# =========================
# Derived data
# =========================
movies = filtered_data[filtered_data["type"] == "Movie"].copy()
tv_shows = filtered_data[filtered_data["type"] == "TV Show"].copy()

df_country_type = filtered_data[["country", "type"]].copy()
df_country_type["country"] = df_country_type["country"].str.split(",")
df_country_type = df_country_type.explode("country")
df_country_type["country"] = df_country_type["country"].str.strip()

total_titles = len(filtered_data)
total_movies = len(movies)
total_tv_shows = len(tv_shows)

avg_movie_duration = movies["duration_number"].dropna().mean() if not movies.empty else 0
avg_tv_seasons = tv_shows["duration_number"].dropna().mean() if not tv_shows.empty else 0

content_type_count = filtered_data["type"].value_counts().reset_index()
content_type_count.columns = ["type", "count"]

movie_by_year = (
    movies[movies["release_year"] >= 2000]["release_year"]
    .value_counts()
    .sort_index()
    .reset_index()
)
movie_by_year.columns = ["release_year", "count"]

tv_by_year = (
    tv_shows[tv_shows["release_year"] >= 2000]["release_year"]
    .value_counts()
    .sort_index()
    .reset_index()
)
tv_by_year.columns = ["release_year", "count"]


# =========================
# Overview tab
# =========================

kpi_col1, kpi_col2, kpi_col3 = st.columns(3, gap="small")

with kpi_col1:
    st.plotly_chart(
        build_kpi_card(
            title="Total Titles",
            value=total_titles,
            subtitle="Movies and TV Shows in current filter",
            chart_type="donut",
            data=content_type_count
        ),
        use_container_width=True,
        config={"displayModeBar": False}
    )

with kpi_col2:
    st.plotly_chart(
        build_kpi_card(
            title="Movies",
            value=total_movies,
            subtitle=f"Average duration: {avg_movie_duration:.1f} min",
            chart_type="area",
            data=safe_series_for_card(movie_by_year, "release_year", "count"),
            color=NETFLIX_RED
        ),
        use_container_width=True,
        config={"displayModeBar": False}
    )

with kpi_col3:
    st.plotly_chart(
        build_kpi_card(
            title="TV Shows",
            value=total_tv_shows,
            subtitle=f"Average seasons: {avg_tv_seasons:.1f} seasons",
            chart_type="area",
            data=safe_series_for_card(tv_by_year, "release_year", "count"),
            color=LIGHT_RED
        ),
        use_container_width=True,
        config={"displayModeBar": False}
    )


# =========================
# Trends tab
# =========================
trend_col1, trend_col2 = st.columns(2)

with trend_col1:
    trend_data = filtered_data.dropna(subset=["date_added"]).copy()
    trend_data["quarter"] = "Q" + trend_data["date_added"].dt.quarter.astype(str)
    

    quarterly_added = (trend_data.groupby(["year_added", "quarter"]).size().reset_index(name="count"))
    quarterly_added["quarter"] = pd.Categorical(quarterly_added["quarter"],categories=["Q1", "Q2", "Q3", "Q4"],ordered=True)
    year_total = (quarterly_added.groupby("year_added")["count"].sum().reset_index())

    fig_added = px.bar(
        quarterly_added,
        x="year_added",
        y="count",
        color="quarter",
        title="Netflix Titles Added by Year and Quarter",
        labels={
            "year_added": "Year Added",
            "count": "Number of Titles",
            "quarter": "Quarter"
        },
        category_orders={"quarter": ["Q1", "Q2", "Q3", "Q4"]},
        color_discrete_sequence=[LIGHT_RED, "#ff8c8c", "#ff4d4d", NETFLIX_RED]
    )
    for _, row in year_total.iterrows():
        fig_added.add_annotation(
            x=row["year_added"],
            y=row["count"],
            text=str(row["count"]),
            showarrow=False,
            yshift=10,
            font=dict(color="white", size=11)
        )

    fig_added.update_layout(
        barmode="stack",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            title=None,
            font=dict(size=11, color="white")
        )
    )

    fig_added = style_standard_chart(
        fig_added,
        height=320,
        x_title="Year Added",
        y_title="Number of Titles",
        showlegend=True,
        margin=dict(t=70, l=60, r=20, b=40)
    )

    st.plotly_chart(fig_added, use_container_width=True)

with trend_col2:
    country_count = (
        filtered_data["country"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(10)
        .reset_index()
    )
    country_count.columns = ["country", "count"]

    df_sorted = country_count.sort_values("count")

    fig_country = px.bar(
        df_sorted,
        x="count",
        y="country",
        orientation="h",
        title="Top 10 Countries by Number of Titles"
    )

    colors = [
        NETFLIX_RED if i >= len(df_sorted) - 3 else LIGHT_RED
        for i in range(len(df_sorted))
    ]

    fig_country.update_traces(
        marker_color=colors,
        text=df_sorted["count"].apply(lambda x: f"{x:,}"),
        textposition="outside",
        marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Titles: %{x:,}<extra></extra>"
    )

    fig_country = style_standard_chart(
        fig_country,
        height=320,
        x_title="Number of Titles",
        y_title="Country",
        showlegend=False,
        margin=dict(t=60, l=80, r=40, b=40)
    )

    st.plotly_chart(fig_country, use_container_width=True)


# =========================
# Content details tab
# =========================

content_col1, content_col2, content_col3 = st.columns(3)

with content_col1:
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
        text = "count",
        category_orders={"maturity_level": maturity_order},
        color_discrete_map=PALETTE,
        title="Maturity Level by Content Type"
    )

    fig_maturity = style_standard_chart(
        fig_maturity,
        height=320,
        x_title="Maturity Level",
        y_title="Number of Titles",
        showlegend=False,
        margin=dict(t=60, l=80, r=40, b=40)
    )
    fig_maturity.update_yaxes(range=[0, maturity_count["count"].max() * 1.15])
    fig_maturity.update_traces(textposition="outside",   textfont=dict(color="white", size=11))
    st.plotly_chart(fig_maturity, use_container_width=True)

with content_col2:
    if not tv_shows.empty:
        top_tv = tv_shows.sort_values("duration_number", ascending=False).head(10)

        fig_top_tv = build_lollipop_chart(
            df=top_tv,
            x_col="duration_number",
            y_col="title",
            title="Top 10 TV Shows with Most Seasons",
            x_title="Number of Seasons",
            point_color=LIGHT_RED
        )

        st.plotly_chart(fig_top_tv, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("No TV Shows available for the selected filters.")

with content_col3:
    if not movies.empty:
        top_movie = movies.sort_values("duration_number", ascending=False).head(10)

        fig_top_movie = build_lollipop_chart(
            df=top_movie,
            x_col="duration_number",
            y_col="title",
            title="Top 10 Longest Movies",
            x_title="Duration (min)",
            point_color=NETFLIX_RED
        )

        st.plotly_chart(fig_top_movie, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("No Movies available for the selected filters.")