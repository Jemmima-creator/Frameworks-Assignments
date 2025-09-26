📊 CORD-19 Metadata Analysis and Streamlit App

This project explores the CORD-19 metadata dataset (metadata.csv) to analyze COVID-19 research publications. It follows a structured, step-by-step process including data loading, cleaning, analysis, visualization, and deployment in a Streamlit app.

✅ Step-by-Step Tasks
Part 1: Data Loading and Basic Exploration

Downloaded the metadata.csv file from the CORD-19 dataset.

Loaded it into a pandas DataFrame.

Explored the dataset:

Viewed the first few rows using .head().

Checked dimensions (.shape).

Examined data types (.dtypes).

Identified missing values (.isna().sum()).

Generated descriptive statistics (.describe()).

Key findings:

The dataset is large and contains multiple metadata fields.

Some columns have high proportions of missing values (e.g., abstract).

Part 2: Data Cleaning and Preparation

Handled missing data by:

Dropping columns with too many nulls.

Filling missing values in important fields with placeholders (e.g., "Unknown Journal").

Converted date columns to datetime.

Extracted publication year for time-based analysis.

Created new fields such as publish_year for trend visualizations.

Key outcome: Cleaned dataset ready for analysis.

Part 3: Data Analysis and Visualization

Basic Analysis:

Counted number of papers per year.

Identified top journals publishing COVID-19 research.

Extracted frequent words from titles for keyword analysis.

Visualizations:

📈 Publications over time → line chart.

📊 Top publishing journals → bar chart.

☁️ Word cloud of paper titles.

🥧 Distribution of papers by source → pie chart.

Insights:

Publication activity surged in 2020.

Certain journals dominate in COVID-19 research output.

Common words in titles highlight themes like "covid", "coronavirus", "pandemic".

Part 4: Streamlit Application

Built a Streamlit app to make the analysis interactive.

Features include:

Title and description section.

Sidebar with filters (year range, journals, word cloud toggle).

Data sample viewer.

Interactive visualizations (line chart, bar chart, word cloud, pie chart).

Download option for filtered data.

How to run:

streamlit run app.py


The app will open in the browser at http://localhost:8501.

Part 5: Documentation and Reflection

Code is commented for clarity.

Findings and workflow are documented in this README.

Reflection:

The biggest challenge was handling missing and inconsistent data, especially in date formats and multilingual titles.

I learned how to:

Clean and prepare real-world datasets.

Build meaningful visualizations in Python.

Use Streamlit to turn data analysis into an interactive web application.

📂 Files

app.py → Streamlit app

metadata.csv → Dataset (CORD-19 metadata)

README.md → Project documentation

🛠️ Requirements

Install required libraries with:

pip install streamlit pandas matplotlib wordcloud numpy

📌 Summary

This project demonstrates:

Data loading and cleaning for a large real-world dataset.

Exploratory data analysis and visualization of COVID-19 publications.

Deployment of an interactive Streamlit app for exploring research trends.
