import streamlit as st
import pandas as pd

st.set_page_config(page_title="AI Smart Dashboard", layout="wide")

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "df" not in st.session_state:
    st.session_state.df = None


# ---------------- LOGIN ----------------
def auth():
    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "admin" and password == "1234":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Wrong credentials")


# ---------------- AI INSIGHTS ----------------
def generate_insights(df):
    numeric = df.select_dtypes(include="number")

    insights = []
    insights.append(f"📊 Total Students: {len(df)}")

    for col in numeric.columns:
        insights.append(f"📈 {col} Avg: {round(df[col].mean(),2)}")
        insights.append(f"📉 {col} Max: {df[col].max()}")
        insights.append(f"📉 {col} Min: {df[col].min()}")

    return "\n".join(insights)


# ---------------- CHATBOT ----------------
def chatbot(df):
    st.subheader("🤖 Ask AI about your data")

    question = st.text_input("Ask something (e.g. 'Who has highest marks?')")

    if question:
        q = question.lower()

        if "highest" in q or "top" in q:
            col = df.select_dtypes(include="number").columns[0]
            top = df.loc[df[col].idxmax()]
            st.success(f"🏆 Top performer: {top.to_dict()}")

        elif "lowest" in q:
            col = df.select_dtypes(include="number").columns[0]
            low = df.loc[df[col].idxmin()]
            st.warning(f"⚠️ Lowest performer: {low.to_dict()}")

        elif "average" in q:
            col = df.select_dtypes(include="number").columns[0]
            st.info(f"📊 Average {col}: {df[col].mean()}")

        else:
            st.info("Try asking: highest, lowest, average")


# ---------------- DASHBOARD ----------------
def dashboard():
    st.title("📊 AI Smart Data Dashboard")

    file = st.file_uploader("📁 Upload CSV", type=["csv"])

    if file is not None:
        df = pd.read_csv(file)
        st.session_state.df = df
    else:
        if st.session_state.df is None:
            st.info("Upload CSV to start")
            return
        df = st.session_state.df

    # CLEAN
    df = df.dropna()

    st.success("Data Loaded ✅")

    # SHOW DATA
    st.subheader("📋 Dataset")
    st.dataframe(df, use_container_width=True)

    # INSIGHTS
    st.subheader("🧠 AI Insights")
    st.text(generate_insights(df))

    # CHART CONTROLS
    st.sidebar.title("⚙️ Controls")

    numeric_cols = df.select_dtypes(include="number").columns
    chart = st.sidebar.selectbox("Chart Type", ["Bar", "Line", "Area"])

    x_axis = st.sidebar.selectbox("X-axis", df.columns)
    y_axis = st.sidebar.selectbox("Y-axis", numeric_cols)

    chart_data = df.set_index(x_axis)[y_axis]

    st.subheader("📈 Visualization")

    if chart == "Bar":
        st.bar_chart(chart_data)
    elif chart == "Line":
        st.line_chart(chart_data)
    else:
        st.area_chart(chart_data)

    # INDIVIDUAL ANALYSIS
    st.subheader("👤 Individual Analysis")

    selected = st.selectbox("Select Item", df[x_axis].unique())
    filtered = df[df[x_axis] == selected]

    st.dataframe(filtered)

    if not filtered.empty:
        st.line_chart(filtered.set_index(x_axis)[y_axis])

    # CHATBOT SECTION
    chatbot(df)


# ---------------- FLOW ----------------
if st.session_state.logged_in:
    dashboard()
else:
    auth()