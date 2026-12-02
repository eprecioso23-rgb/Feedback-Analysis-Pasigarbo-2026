# User Guide

## 1. Start the dashboard

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## 2. Load the data

- **Upload:** use *Upload survey export* in the sidebar (`.xlsx` or `.csv` from Google Forms).
- **Automatic:** save the file as `data/survey_responses.xlsx` and restart the app.

Use the Google Forms **Responses > Download responses** export without editing the question headers much; columns are matched by keywords.

## 3. Filter

The sidebar filters (participant category, days attended, attended planned activities, would recommend) apply to every tab and KPI.

## 4. Read the tabs

| Tab | How to use it |
|---|---|
| **Satisfaction** | Left: average rating per item (red = low). Right: share of 1-5 ratings per item. Look for items with many 1-3 ratings. |
| **Problems & improvements** | Bars show the % of respondents who chose each option. Longer bar = more common. |
| **Segments** | Pick a grouping (for example participant category) to compare average ratings in a heatmap. Check the group sizes below it. |
| **Priority analysis** | Pick an outcome. Items in **Fix first** are strongly related to the outcome but rated low, so they are the best candidates for improvement. |
| **Respondent clusters** | Choose the number of clusters. The table lists average ratings per cluster so you can describe each group (for example "satisfied" vs. "less satisfied"). A silhouette score under 0.25 means weak separation. |
| **Comments** | Common words and the full list of responses. |
| **Data & export** | Cleaned data; download as CSV. |

## 5. Interpreting results responsibly

- With fewer than 30 responses the dashboard shows a warning. Treat results as preliminary.
- Correlation does not prove cause.
- Check group sizes before comparing groups.

## 6. Updating with new responses

Download a fresh export from Google Forms, upload it (or replace `data/survey_responses.xlsx`), and every chart and number updates automatically.

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in your virtual environment |
| A column is missing from charts | Its question text changed too much; add its keyword to `COLUMN_MAP` in `mining.py` |
| Dashboard shows "Upload the Google Forms export" | No file loaded; upload one or place it in `data/` |
