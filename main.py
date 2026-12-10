
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import requests

# Project folder
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


# 1. Load and clean student data
def load_data():
    file_path = BASE_DIR / "student_performance.csv"
    data = pd.read_csv(file_path)

    data = data.drop_duplicates(subset="Student_ID")
    data["Name"] = data["Name"].fillna("Unknown")
    data["Age"] = data["Age"].fillna(data["Age"].median())

    data["Marks"] = pd.to_numeric(data["Marks"], errors="coerce")
    data.loc[~data["Marks"].between(0, 100), "Marks"] = np.nan
    data["Marks"] = data["Marks"].fillna(data["Marks"].mean())

    data["Attendance"] = data["Attendance"].fillna(
        data["Attendance"].mean()
    )

    return data


# 2. Analyze student performance
def analyze_data(data):
    data["Grade"] = pd.cut(
        data["Marks"],
        bins=[-1, 49, 59, 69, 79, 89, 100],
        labels=["F", "D", "C", "B", "A", "A+"]
    )

    print("\nSTUDENT PERFORMANCE ANALYSIS")
    print("-----------------------------")
    print("Total Students:", len(data))
    print("Average Marks:", round(data["Marks"].mean(), 2))
    print("Highest Marks:", data["Marks"].max())
    print("Lowest Marks:", data["Marks"].min())
    print("Median Marks:", data["Marks"].median())

    topper = data.loc[data["Marks"].idxmax()]
    print("Class Topper:", topper["Name"])

    print("\nDepartment-wise Average:")
    print(data.groupby("Department")["Marks"].mean())

    return data


# 3. Create visualizations
def create_charts(data):
    sns.set_theme()

    plt.figure(figsize=(8, 5))
    sns.barplot(data=data, x="Name", y="Marks")
    plt.title("Student Marks Analysis")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "student_analysis.png")
    plt.close()

    plt.figure(figsize=(7, 5))
    sns.barplot(
        data=data,
        x="Department",
        y="Marks"
    )
    plt.title("Department-wise Performance")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "department_analysis.png")
    plt.close()

    plt.figure(figsize=(7, 5))
    plt.hist(data["Marks"], bins=5, edgecolor="black")
    plt.title("Marks Distribution")
    plt.xlabel("Marks")
    plt.ylabel("Students")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "marks_distribution.png")
    plt.close()


# 4. Fetch data from REST API
def fetch_api_data():
    url = "https://jsonplaceholder.typicode.com/users"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        users = response.json()

        api_data = pd.DataFrame(users)
        api_data = api_data[["id", "name", "username", "email"]]

        api_data.to_csv(
            OUTPUT_DIR / "api_user_data.csv",
            index=False
        )

        with open(
            OUTPUT_DIR / "api_user_data.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(users, file, indent=4)

        print("\nAPI data saved successfully.")

    except requests.RequestException as error:
        print("\nAPI request failed:", error)


# 5. Generate final reports
def generate_report(data):
    data.to_csv(
        OUTPUT_DIR / "cleaned_student_data.csv",
        index=False
    )

    data.to_csv(
        OUTPUT_DIR / "final_student_report.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "final_analysis_report.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write("STUDENT PERFORMANCE ANALYSIS REPORT\n")
        file.write("-----------------------------------\n")
        file.write(f"Total Students: {len(data)}\n")
        file.write(f"Average Marks: {data['Marks'].mean():.2f}\n")
        file.write(f"Highest Marks: {data['Marks'].max()}\n")
        file.write(f"Lowest Marks: {data['Marks'].min()}\n")

    print("\nReports generated successfully.")


# Main program
def main():
    print("STUDENT PERFORMANCE DATA ANALYSIS")

    students = load_data()
    students = analyze_data(students)

    create_charts(students)
    generate_report(students)
    fetch_api_data()

    print("\nProject completed successfully!")
    print("Check the outputs folder for your reports and charts.")


if __name__ == "__main__":
    main()
