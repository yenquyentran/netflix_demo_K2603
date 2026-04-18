import streamlit as st
import pandas as pd
from gensim.models import TfidfModel
from gensim.corpora import Dictionary
from gensim.similarities import MatrixSimilarity
from gensim.utils import simple_preprocess
from gensim.parsing.preprocessing import STOPWORDS

st.set_page_config(page_title="Data Model", page_icon="🧠", layout="wide")

st.title("🧠 Data Model: Netflix Recommendation (Gensim)")
st.write("Content-based recommendation system using TF-IDF and cosine similarity (Gensim).")

# =========================
# Load & clean data
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")

    df["director"] = df["director"].fillna("Unknown")
    df["cast"] = df["cast"].fillna("Unknown")
    df["country"] = df["country"].fillna("Unknown")
    df["rating"] = df["rating"].fillna(df["rating"].mode()[0])
    df["description"] = df["description"].fillna("")
    df["listed_in"] = df["listed_in"].fillna("")
    df["type"] = df["type"].fillna("Unknown")

    df = df.drop_duplicates(subset=["title", "release_year", "director"]).reset_index(drop=True)

    df["Combined_Text"] = (
        df["director"] + " " +
        df["cast"] + " " +
        df["rating"] + " " +
        df["country"] + " " +
        df["description"] + " " +
        df["listed_in"] + " " +
        df["type"]
    )

    return df

netflix_data = load_data()

# =========================
# Preprocess
# =========================
def preprocess(text):
    tokens = simple_preprocess(text)
    tokens = [token for token in tokens if token not in STOPWORDS]
    return tokens

# =========================
# Build model (IMPORTANT: cache)
# =========================
@st.cache_resource
def build_model(df):
    tokens = df["Combined_Text"].apply(preprocess)

    dictionary = Dictionary(tokens)
    corpus = [dictionary.doc2bow(text) for text in tokens]

    tfidf = TfidfModel(corpus)
    corpus_tfidf = tfidf[corpus]

    index = MatrixSimilarity(corpus_tfidf)

    return tokens, dictionary, corpus, tfidf, index

tokens, dictionary, corpus, tfidf, index = build_model(netflix_data)

# =========================
# Recommendation functions
# =========================
def recommend_by_title(title, top_n=5):
    matches = netflix_data[netflix_data["title"].str.lower() == title.lower()]

    if matches.empty:
        return []

    idx = matches.index[0]

    sims = index[tfidf[corpus[idx]]]
    pairs = list(enumerate(sims))

    sorted_sims = sorted(pairs, key=lambda x: x[1], reverse=True)

    # remove itself
    sorted_sims = [(i, score) for i, score in sorted_sims if i != idx][:top_n]

    results = []
    for i, score in sorted_sims:
        results.append({
            "title": netflix_data.loc[i, "title"],
            "type": netflix_data.loc[i, "type"],
            "rating": netflix_data.loc[i, "rating"],
            "genre": netflix_data.loc[i, "listed_in"],
            "score": round(float(score), 4)
        })

    return results


def recommend_by_keyword(keyword, top_n=5):
    keyword_tokens = preprocess(keyword)
    keyword_bow = dictionary.doc2bow(keyword_tokens)
    keyword_tfidf = tfidf[keyword_bow]

    sims = index[keyword_tfidf]
    sims = sorted(list(enumerate(sims)), key=lambda x: -x[1])[:top_n]

    results = []
    for i, score in sims:
        results.append({
            "title": netflix_data.loc[i, "title"],
            "type": netflix_data.loc[i, "type"],
            "rating": netflix_data.loc[i, "rating"],
            "genre": netflix_data.loc[i, "listed_in"],
            "score": round(float(score), 4)
        })

    return results

# =========================
# KPI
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
    "3. Model Explanation"
])

# =========================
# TAB 1
# =========================
with tab1:
    st.subheader("🎬 Recommend by Title")

    title_list = sorted(netflix_data["title"].unique())
    selected_title = st.selectbox("Select a movie/show", title_list)

    top_n = st.slider("Top N recommendations", 3, 15, 5)

    if st.button("Get Recommendations"):
        results = recommend_by_title(selected_title, top_n)

        if results:
            st.success(f"Recommendations similar to: {selected_title}")
            st.dataframe(pd.DataFrame(results), use_container_width=True)
        else:
            st.warning("No recommendations found.")

# =========================
# TAB 2
# =========================
with tab2:
    st.subheader("🔎 Recommend by Keyword")

    keyword = st.text_input("Enter keyword", "adventure")
    top_n = st.slider("Top N keyword results", 3, 15, 5, key="kw")

    if st.button("Search"):
        results = recommend_by_keyword(keyword, top_n)

        if results:
            st.success(f"Top results for keyword: {keyword}")
            st.dataframe(pd.DataFrame(results), use_container_width=True)
        else:
            st.warning("No results found.")

# =========================
# TAB 3
# =========================
with tab3:
    st.markdown("""
### 🔍 Model Explanation

This recommendation system uses:

- **Text preprocessing** (tokenization + stopword removal)
- **Dictionary (Bag-of-Words)**
- **TF-IDF weighting**
- **Cosine similarity (via MatrixSimilarity)**

### 🧠 Approach

1. Combine metadata into one text field
2. Convert text → tokens
3. Convert tokens → Bag-of-Words
4. Apply TF-IDF
5. Compute similarity

### ⚠️ Limitations

- No user behavior data
- Only metadata-based
- Sensitive to text quality

### 💼 Business Use

- Content discovery
- Similar movie suggestions
- Search enhancement
""")