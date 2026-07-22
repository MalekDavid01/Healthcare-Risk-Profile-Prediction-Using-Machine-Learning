# Healthcare Data Analytics Application Using Machine Learning

This project is a beginner-friendly Streamlit dashboard for exploring a cardiovascular health dataset, grouping patients into risk profiles with K-Means clustering, and predicting the closest cluster for a new patient record.

## Project Purpose

The app is designed for SEG3904 coursework and demonstrates:

- data loading and cleaning
- feature engineering with BMI
- exploratory data analysis
- clustering with K-Means
- PCA-based cluster visualization
- supervised prediction of cluster labels
- centroid similarity scoring
- an interactive Streamlit dashboard

## Files

- `app.py` - Streamlit dashboard and user interface
- `data_processing.py` - dataset loading, preprocessing, feature engineering, and outlier removal
- `clustering.py` - scaling, K-Means clustering, silhouette guidance, PCA, and cluster summaries
- `prediction.py` - supervised classifier for cluster prediction
- `visualizations.py` - charts for EDA and cluster plots
- `requirements.txt` - Python dependencies
- `README.md` - setup and usage instructions

## Dataset

The app expects a file named `cardio_train.csv` in the project folder. The dataset is read as a semicolon-delimited CSV and includes columns such as:

- age
- gender
- height
- weight
- ap_hi
- ap_lo
- cholesterol
- gluc
- smoke
- alco
- active
- cardio

The preprocessing step converts age from days to years when needed, creates BMI, and removes impossible values such as unrealistic blood pressure, height, weight, and BMI values.

## Installation

### 1. Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Run the dashboard

```powershell
streamlit run app.py
```

## How to Use

1. Upload `cardio_train.csv` or let the app load the local copy.
2. Review the dataset preview, summary statistics, and preprocessing summary.
3. Explore the EDA charts.
4. Choose the number of clusters.
5. Review the PCA cluster visualization and cluster summaries.
6. Enter a new patient profile in the form and generate a predicted risk cluster.
7. Compare the supervised classifier result with the centroid similarity scores.

## Testing

Run the smoke tests with:

```powershell
python -m unittest discover -s tests
```

The tests verify preprocessing, clustering, supervised prediction, and patient similarity scoring.

## Limitations

- This is an educational project, not a medical product.
- The cluster labels are data-driven groupings, not clinical diagnoses.
- The prediction output should not be used for real medical decisions.

## Disclaimer

This tool is for educational data analysis only and does not provide medical advice, diagnosis, or treatment recommendations.
