
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Student Performance Analysis")
st.write("Analyze student marks, attendance and department performance.")

@st.cache_data
def load_data():
    return pd.read_csv("student_performance.csv")

data = load_data()

data = data.drop_duplicates(subset="Student_ID").copy()
data["Name"] = data["Name"].fillna("Unknown")
data["Age"] = data["Age"].fillna(data["Age"].median())
data["Marks"] = pd.to_numeric(data["Marks"], errors="coerce")
data.loc[~data["Marks"].between(0, 100), "Marks"] = None
data["Marks"] = data["Marks"].fillna(data["Marks"].mean())
data["Attendance"] = data["Attendance"].fillna(
    data["Attendance"].mean()
)

st.sidebar.header("Filters")
departments = st.sidebar.multiselect(
    "Select Department",
    options=sorted(data["Department"].unique()),
    default=sorted(data["Department"].unique())
)

filtered = data[data["Department"].isin(departments)]

if filtered.empty:
    st.warning("Please select at least one department.")
else:
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Students", len(filtered))
    col2.metric("Average Marks", f"{filtered['Marks'].mean():.2f}")
    col3.metric("Highest Marks", f"{filtered['Marks'].max():.2f}")
    col4.metric("Average Attendance",
                f"{filtered['Attendance'].mean():.2f}%")

    st.subheader("🏆 Top Performing Student")
    topper = filtered.loc[filtered["Marks"].idxmax()]
    st.success(
        f"{topper['Name']} — {topper['Marks']:.2f} marks"
    )

    st.subheader("Student Records")
    st.dataframe(filtered, use_container_width=True)

    st.subheader("Department-wise Average Marks")
    department_avg = filtered.groupby(
        "Department"
    )["Marks"].mean()

    st.bar_chart(department_avg)

    st.subheader("Student Marks Comparison")
    chart_data = filtered.set_index("Name")[["Marks"]]
    st.bar_chart(chart_data)

    st.download_button(
        "Download Student Report",
        data=filtered.to_csv(index=False),
        file_name="student_report.csv",
        mime="text/csv"
    )
