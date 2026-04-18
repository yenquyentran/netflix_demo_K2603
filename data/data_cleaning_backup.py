import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Data Cleaning Transform", page_icon="🧹", layout="wide")

st.title("🧹 Data Cleaning / Transform")
st.write("This page presents the main data cleaning and transformation steps for the Netflix titles dataset.")

# =========================
# Load data
# =========================
@st.cache_data
def load_data():
    netflix_data = pd.read_csv("data/netflix_titles.csv")
    return netflix_data

netflix_data = load_data()

# =========================
# 1. Data overview
# =========================
st.header("1. Data Overview")

st.subheader("Dataset preview")
st.dataframe(netflix_data.head())

st.subheader("DataFrame info()")
buffer = io.StringIO()
netflix_data.info(buf=buffer)
info_str = buffer.getvalue()
st.text(info_str)

st.markdown("""
**Nhận xét:**

- Dữ liệu trống ở một số cột như **director, cast, country, date_added, rating**.
- Cột **date_added** chưa đúng kiểu dữ liệu.
- Cột **country**: mỗi dòng là 1 danh sách với 1 hoặc nhiều quốc gia khác nhau, được ngăn cách với nhau bằng dấu phẩy.
- Cột **listed_in**: mỗi dòng là 1 danh sách với 1 hoặc nhiều thể loại khác nhau, được ngăn cách với nhau bằng dấu phẩy.
""")

# =========================
# 2. Check data type
# =========================
st.header("2. Check Data Type & Transform")

st.subheader("Code used")
st.code("""
netflix_data['date_added'] = pd.to_datetime(netflix_data['date_added'])
netflix_data['year_added'] = netflix_data['date_added'].dt.year
netflix_data['month_added'] = netflix_data['date_added'].dt.month

netflix_data[['duration_number', 'unit']] = netflix_data['duration'].str.split(' ', expand=True)
netflix_data['duration_number'] = pd.to_numeric(netflix_data['duration_number'], errors='coerce')
netflix_data['unit'] = netflix_data['unit'].replace({'Season': 'season', 'Seasons': 'season'})
""", language="python")

netflix_data["date_added"] = pd.to_datetime(netflix_data["date_added"])
netflix_data["year_added"] = netflix_data["date_added"].dt.year
netflix_data["month_added"] = netflix_data["date_added"].dt.month

netflix_data[["duration_number", "unit"]] = netflix_data["duration"].str.split(" ", expand=True)
netflix_data["duration_number"] = pd.to_numeric(netflix_data["duration_number"], errors="coerce")
netflix_data["unit"] = netflix_data["unit"].replace({"Season": "season", "Seasons": "season"})

col1, col2 = st.columns(2)

with col1:
    st.subheader("Before transform")
    original_data = load_data()
    st.dataframe(original_data[["date_added", "duration"]].head(10))

with col2:
    st.subheader("After transform")
    st.dataframe(
        netflix_data[["date_added", "year_added", "month_added", "duration", "duration_number", "unit"]].head(10)
    )

st.markdown("""
**Nhận xét:**

- Cột **date_added** đã được chuyển sang kiểu `datetime`.
- Tạo thêm 2 cột mới là **year_added** và **month_added** để phục vụ phân tích theo thời gian.
- Cột **duration** đã được tách thành:
  - **duration_number**
  - **unit**
- Chuẩn hóa giá trị ở cột **unit** về cùng một dạng là `season`.
""")

# =========================
# 3. Missing values
# =========================
st.header("3. Missing Values")

st.subheader("Check columns with missing values")
missing_before = netflix_data.isnull().sum().reset_index()
missing_before.columns = ["column", "missing_values"]
st.dataframe(missing_before)

st.subheader("Code used")
st.code("""
# check columns with missing values
netflix_data.isnull().sum()

# Replace missing values in column director, cast, country by "Unknown"
netflix_data['director'] = netflix_data['director'].fillna('Unknown')
netflix_data['cast'] = netflix_data['cast'].fillna('Unknown')
netflix_data['country'] = netflix_data['country'].fillna('Unknown')

# replace column rating by mode value
netflix_data['rating'] = netflix_data['rating'].fillna(netflix_data['rating'].mode()[0])

# check again
netflix_data.isnull().sum()
""", language="python")

netflix_data["director"] = netflix_data["director"].fillna("Unknown")
netflix_data["cast"] = netflix_data["cast"].fillna("Unknown")
netflix_data["country"] = netflix_data["country"].fillna("Unknown")
netflix_data["rating"] = netflix_data["rating"].fillna(netflix_data["rating"].mode()[0])

st.subheader("Missing values after handling")
missing_after = netflix_data.isnull().sum().reset_index()
missing_after.columns = ["column", "missing_values"]
st.dataframe(missing_after)

st.markdown("""
**Nhận xét:**

- Các giá trị trống trong **director, cast, country** được thay bằng `"Unknown"`.
- Cột **rating** được thay bằng **mode value**.
- Sau khi xử lý, dữ liệu thiếu đã giảm đáng kể.
- Các cột phát sinh từ **date_added** như **year_added** và **month_added** vẫn có thể còn giá trị thiếu nếu `date_added` ban đầu bị thiếu.
""")

# =========================
# 4. Duplicate rows
# =========================
st.header("4. Duplicate Rows")

st.subheader("Code used")
st.code("""
# check dữ liệu có duplicate không?
netflix_data.duplicated().sum()

# kiểm tra trên subset: title, director, release_year
netflix_data.duplicated(subset=['title', 'director', 'release_year']).sum()

# in các dòng dữ liệu bị duplicate ra để xem
netflix_data[netflix_data.duplicated(subset=['title', 'release_year', 'director'], keep=False)]

# xóa các dòng bị lặp
netflix_data = netflix_data.drop_duplicates(subset=['title', 'release_year', 'director'])

# check lại
netflix_data.duplicated(subset=['title', 'director', 'release_year']).sum()
netflix_data.info()
""", language="python")

total_duplicate = netflix_data.duplicated().sum()
subset_duplicate = netflix_data.duplicated(subset=["title", "director", "release_year"]).sum()

st.write(f"**Number of fully duplicated rows:** {total_duplicate}")
st.write(f"**Number of duplicated rows based on `title`, `director`, `release_year`:** {subset_duplicate}")

st.subheader("Duplicated rows based on title, director, release_year")
duplicate_rows = netflix_data[
    netflix_data.duplicated(subset=["title", "release_year", "director"], keep=False)
]

if len(duplicate_rows) > 0:
    st.dataframe(duplicate_rows)
else:
    st.info("No duplicated rows found for this subset.")

netflix_data = netflix_data.drop_duplicates(subset=["title", "release_year", "director"])

duplicate_after = netflix_data.duplicated(subset=["title", "director", "release_year"]).sum()
st.write(f"**Duplicated rows after removing duplicates:** {duplicate_after}")

st.subheader("DataFrame info() after cleaning")
buffer_after = io.StringIO()
netflix_data.info(buf=buffer_after)
info_after = buffer_after.getvalue()
st.text(info_after)

st.markdown("""
**Nhận xét:**

- Đã kiểm tra duplicate trên toàn bộ dữ liệu và trên nhóm cột **title, director, release_year**.
- Các dòng bị trùng theo bộ 3 cột này đã được loại bỏ.
- Dữ liệu đã được xử lý **missing values** và **duplicated rows**.
""")