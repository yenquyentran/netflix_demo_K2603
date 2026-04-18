import streamlit as st
import pandas as pd

# Page config
st.set_page_config(
    page_title="Home",
    layout="wide"
)

# Title
st.title("Netflix Titles Data Analysis")

# Description
st.markdown("""
Welcome to my **Data Analyst Portfolio Project**.
""")

st.subheader("Dataset Overview")
st.markdown("""
<div style="
    background-color: #f5f5f5;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #e0e0e0;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    min-height: 80px;
">
    <p style="
        font-style: italic;
        margin: 0;
    ">
        Netflix is one of the most popular media and video streaming platforms, with over 
        <b>200 million subscribers</b> worldwide and more than <b>8000 titles</b>.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
This project uses the **Netflix Titles dataset**, which contains detailed information about the content available on Netflix, including:
- Title, type (Movie / TV Show)
- Director and cast
- Country of production
- Release year and date added
- Rating and duration
- Genre (`listed_in`) and description

### Dataset Summary
-  **Number of records:** 8797
-  **Number of columns:** 12

### 🔍 What can we explore from this dataset?

From this dataset, we can analyze and gain insights into:

- **Content trends over time** (release year and content added to Netflix)
- **Content distribution by country** (which countries produce the most content)
- **Movies vs TV Shows comparison** (content type proportion and growth)
- **Genre analysis** (most popular categories on Netflix)
- **Rating & maturity level** (target audience of content)
- **Duration insights** (movie length and number of seasons for TV shows)

In addition, this dataset can be used to build a simple **content-based recommendation system** 
to suggest similar movies or TV shows based on their metadata.
""")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")
    return df

df = load_data()

# --- Dataset Preview ---
st.subheader("📄 Dataset Preview")

st.dataframe(df.head(10))
