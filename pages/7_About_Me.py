import streamlit as st

# Page config
st.set_page_config(page_title="About Me", page_icon="👤")

# Title
st.title("About Me")

# Intro
col1, col2 = st.columns([2, 1])  # trái rộng hơn phải

with col1:
    st.markdown("""
    I'm **Quyen Tran** - **Microsoft Certified Trainer** and **Senior Data Strategist based in Germany**.
    
    Driven by a passion for data and a deep commitment to education, I have trained over **200 aspiring data analysts**, equipping them with advanced skills in data visualization, database management, and automation. 
    As a **Microsoft Certified Trainer**, my goal is to empower professionals with cutting-edge tools and insights, enabling them to unlock the full potential of data. Through hands-on training and real-world applications, I strive to bridge the gap between data and decision-making, fostering innovation and excellence in the industry. 

    """)

with col2:
    st.image("images/profile.jpg")

# Skills section
st.subheader("🛠️ Skills")

st.write("""
As a data professional, I use a variety of tools for data analysis, visualization, automation, and reporting.  
These tools help me transform raw data into meaningful insights and support better business decisions.
""")

##st.image("images/skills.png", width=600)
st.markdown("""
<style>
.skill-label {
    font-size: 20px;        /* ↓ nhỏ hơn */
    font-weight: 600;
    color: #4fa3a3;
    margin-bottom: 6px;     /* ↓ sát bar hơn */
    margin-top: 12px;       /* ↓ giảm khoảng cách giữa các skill */
}

.skill-bar-bg {
    width: 100%;
    background-color: #e9e9e9;
    border-radius: 30px;
    height: 26px;           /* ↓ thấp hơn */
    overflow: hidden;
    margin-bottom: 12px;    /* ↓ giảm khoảng cách dưới */
}

.skill-bar-fill {
    height: 100%;
    background-color: #4fa3a3;
    color: white;
    text-align: right;
    line-height: 26px;      /* match height */
    padding-right: 10px;
    font-weight: 600;
    font-size: 14px;        /* ↓ nhỏ hơn */
    border-radius: 30px 0 0 30px;
}
</style>
""", unsafe_allow_html=True)

skills = {
    "Spreadsheet": 95,
    "Database Manipulation": 90,
    "Data Visualization Tools": 95,
    "Programming Languages": 85,
    "Data Model": 85,
    "Machine Learning": 85
}

for skill, percent in skills.items():
    st.markdown(f'<div class="skill-label">{skill}</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="skill-bar-bg">
        <div class="skill-bar-fill" style="width: {percent}%;">
            {percent}%
        </div>
    </div>
    """, unsafe_allow_html=True)

# Contact
st.subheader("📫 Contact")
st.markdown(""" For any inquiries or further assistance, please don’t hesitate to reach out through our contact details below.""")
# st.markdown(""" For any inquiries or further assistance, please don’t hesitate to reach out through our contact details below. 

# # - Phone Number: +49 1639 253435
# # - Email Address: info@quyendatahub.com
# # - LinkedIn: https://linkedin.com/in/tranyenquyen
# # - Location: Frankfurt, Germany
# # """)

# CSS
st.markdown("""
<style>
.contact-card {
    text-align:center;
    padding:20px;
}
.contact-title {
    font-weight:600;
    font-size:18px;
}
.contact-value {
    color:#555;
    margin-top:5px;
}
</style>
""", unsafe_allow_html=True)

# --- Row 1 ---
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="contact-card">
        <div class="contact-title">Phone Number</div>
        <div class="contact-value">+49123456789</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="contact-card">
        <div class="contact-title">Email Address</div>
        <div class="contact-value">
            <a href="mailto:info@quyendatahub.com">info@quyendatahub.com</a>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- Row 2 ---
col3, col4 = st.columns(2)

with col3:
    st.markdown("""
    <div class="contact-card">
        <div class="contact-title">LinkedIn</div>
        <div class="contact-value">
            <a href="https://linkedin.com/in/tranyenquyen" target="_blank">
                /tranyenquyen/
            </a>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="contact-card">
        <div class="contact-title">Location</div>
        <div class="contact-value">Frankfurt, Germany</div>
    </div>
    """, unsafe_allow_html=True)