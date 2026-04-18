import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

st.set_page_config(page_title="Data Model", page_icon="🧠", layout="wide")

st.title("🧠 Data Model: Netflix Recommendation Engine")
st.write("This page demonstrates a simple content-based recommendation system built from Netflix title metadata.")

# =========================
# Load and prepare data
# =========================
@st.cache_data
def load_data():
    netflix_data = pd.read_csv("data/netflix_titles.csv")

    # Basic cleaning
    netflix_data["director"] = netflix_data["director"].fillna("Unknown")
    netflix_data["cast"] = netflix_data["cast"].fillna("Unknown")
    netflix_data["country"] = netflix_data["country"].fillna("Unknown")
    netflix_data["rating"] = netflix_data["rating"].fillna(netflix_data["rating"].mode()[0])
    netflix_data["description"] = netflix_data["description"].fillna("")
    netflix_data["listed_in"] = netflix_data["listed_in"].fillna("")
    netflix_data["type"] = netflix_data["type"].fillna("Unknown")

    netflix_data = netflix_data.drop_duplicates(subset=["title", "release_year", "director"]).reset_index(drop=True)

    # Combined text
    netflix_data["Combined_Text"] = (
        netflix_data["director"].astype(str) + " " +
        netflix_data["cast"].astype(str) + " " +
        netflix_data["rating"].astype(str) + " " +
        netflix_data["country"].astype(str) + " " +
        netflix_data["description"].astype(str) + " " +
        netflix_data["listed_in"].astype(str) + " " +
        netflix_data["type"].astype(str)
    )

    return netflix_data

@st.cache_resource
def build_model(netflix_data):
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(netflix_data["Combined_Text"])
    cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)
    return vectorizer, tfidf_matrix, cosine_sim

netflix_data = load_data()
vectorizer, tfidf_matrix, cosine_sim = build_model(netflix_data)

# =========================
# Functions
# =========================
def recommend_by_title(title, top_n=5):
    matches = netflix_data[netflix_data["title"].str.lower() == title.lower()]

    if matches.empty:
        return pd.DataFrame()

    idx = matches.index[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # bỏ chính title đang chọn
    sim_scores = [(i, score) for i, score in sim_scores if i != idx][:top_n]

    result_indices = [i for i, _ in sim_scores]
    result_scores = [score for _, score in sim_scores]

    results = netflix_data.loc[result_indices, ["title", "type", "rating", "listed_in", "country"]].copy()
    results["similarity_score"] = [round(score, 4) for score in result_scores]

    return results

def recommend_by_keyword(keyword, top_n=5):
    keyword_tfidf = vectorizer.transform([keyword])
    sim_scores = linear_kernel(keyword_tfidf, tfidf_matrix).flatten()
    sim_scores = sorted(list(enumerate(sim_scores)), key=lambda x: x[1], reverse=True)[:top_n]

    result_indices = [i for i, _ in sim_scores]
    result_scores = [score for _, score in sim_scores]

    results = netflix_data.loc[result_indices, ["title", "type", "rating", "listed_in", "country"]].copy()
    results["similarity_score"] = [round(score, 4) for score in result_scores]

    return results

# =========================
# Intro
# =========================
st.subheader("Model Overview")
st.markdown("""
This recommendation engine uses a **content-based filtering** approach.

**Input features used:**
- Director
- Cast
- Rating
- Country
- Description
- Genre (`listed_in`)
- Type (Movie / TV Show)

These fields are combined into one text field, converted into **TF-IDF vectors**, and compared using **cosine similarity**.
""")

# =========================
# KPI cards
# =========================
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Titles", len(netflix_data))

with col2:
    st.metric("Movies", len(netflix_data[netflix_data["type"] == "Movie"]))

with col3:
    st.metric("TV Shows", len(netflix_data[netflix_data["type"] == "TV Show"]))

# =========================
# Tabs
# =========================
tab1, tab2, tab3 = st.tabs([
    "1. Recommend by Title",
    "2. Recommend by Keyword",
    "3. Model Notes"
])

with tab1:
    st.subheader("Recommend Similar Titles")
    st.write("Choose a Netflix title to get similar recommendations.")

    title_list = sorted(netflix_data["title"].dropna().unique())
    selected_title = st.selectbox("Select a title", title_list)
    top_n_title = st.slider("Number of recommendations", 3, 15, 5, key="title_slider")

    if st.button("Get Title Recommendations"):
        recommendations = recommend_by_title(selected_title, top_n=top_n_title)

        if recommendations.empty:
            st.warning("No recommendations found.")
        else:
            st.success(f"Top recommendations similar to **{selected_title}**")
            st.dataframe(recommendations, use_container_width=True)

with tab2:
    st.subheader("Recommend by Keyword")
    st.write("Enter a keyword such as genre, theme, or topic.")

    keyword = st.text_input("Enter keyword", value="adventure")
    top_n_keyword = st.slider("Number of keyword recommendations", 3, 15, 5, key="keyword_slider")

    if st.button("Search by Keyword"):
        recommendations = recommend_by_keyword(keyword, top_n=top_n_keyword)

        if recommendations.empty:
            st.warning("No recommendations found.")
        else:
            st.success(f"Top recommendations for keyword: **{keyword}**")
            st.dataframe(recommendations, use_container_width=True)

with tab3:
    st.subheader("Model Notes")
    st.markdown("""
### Strengths
- Simple and interpretable
- Works without user watch-history data
- Good for cold-start content recommendation

### Limitations
- Only uses metadata, not real user behavior
- Quality depends on text richness in description and metadata
- Does not learn user preference over time

### Business Value
This type of model can help:
- suggest similar titles to users
- improve content discovery
- support search exploration with keyword-based recommendations
""")