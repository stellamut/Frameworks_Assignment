# Frameworks_Assignment
# COVID-19 Research Metadata Exploration

This project explores and analyzes the `metadata.csv` file from the **CORD-19 dataset**.  
It includes data loading, cleaning, analysis, visualization, and an interactive Streamlit app.

---

## Part 1: Data Loading and Basic Exploration

- Download the `metadata.csv` file from CORD-19.  
- Load the file into a **pandas DataFrame**.  
- Examine the first few rows and data structure.  
- Check DataFrame dimensions (rows, columns).  
- Identify column data types.  
- Check for missing values.  
- Generate basic statistics for numerical columns.  

---

## Part 2: Data Cleaning and Preparation

- Identify columns with many missing values.  
- Decide whether to drop or fill missing data.  
- Save a cleaned version of the dataset.  
- Convert date columns to `datetime`.  
- Extract publication year.  
- Create new columns (e.g., abstract word count).  

---

## Part 3: Data Analysis and Visualization

- Count papers by publication year.  
- Identify top journals publishing COVID-19 research.  
- Find frequent words in paper titles (word frequency).  
- Visualizations:  
  - Line chart of publications over time.  
  - Bar chart of top publishing journals.  
  - Word cloud of paper titles.  
  - Distribution of paper counts by source.  

---

## Part 4: Streamlit Application

- Build a simple Streamlit app.  
- Add project title and description.  
- Include interactive widgets (sliders, dropdowns).  
- Display visualizations.  
- Show a sample of the data.  

---

## Getting Started

### Install Requirements
```bash
pip install pandas matplotlib seaborn wordcloud streamlit

streamlit run app.py





