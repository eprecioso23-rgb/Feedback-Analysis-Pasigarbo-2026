"""
mining.py - data preparation and mining functions for the
ADSSU 2026 Pasigarbo Participant Experience and Satisfaction Survey.

Kept separate from the Streamlit UI (dashboard.py) so the logic can be
tested and reused on its own.
"""

import re

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# --------------------------------------------------------------------------
# Column mapping: (lowercase keyword found in the Google Form header, short name)
# Matching by keyword keeps the app working if the form wording changes slightly.
# --------------------------------------------------------------------------
COLUMN_MAP = [
    ("timestamp", "timestamp"),
    ("participant category", "category"),
    ("activity or activities", "activities"),
    ("how many days", "days_attended"),
    ("able to attend", "attended_planned"),
    ("overall organization", "Overall organization"),
    ("scheduling and time", "Scheduling & time management"),
    ("venue and event facilities", "Venue & facilities"),
    ("sound system and other", "Sound system & equipment"),
    ("cleanliness and comfort", "Cleanliness & comfort"),
    ("safety and security during", "Safety & security"),
    ("activities were organized", "Activities well organized"),
    ("schedule was clear", "Schedule clear"),
    ("venue was suitable", "Venue suitable"),
    ("facilities and equipment were sufficient", "Facilities sufficient"),
    ("felt safe and comfortable", "Felt safe & comfortable"),
    ("enjoyable and meaningful", "Enjoyable & meaningful"),
    ("experience any problems", "had_problems"),
    ("what problems", "problems"),
    ("needs the most improvement", "improve_aspects"),
    ("like most", "liked_most"),
    ("suggestions", "suggestions"),
    ("recommend", "recommend"),
]

SATISFACTION_ITEMS = [
    "Overall organization", "Scheduling & time management", "Venue & facilities",
    "Sound system & equipment", "Cleanliness & comfort", "Safety & security",
]
AGREEMENT_ITEMS = [
    "Activities well organized", "Schedule clear", "Venue suitable",
    "Facilities sufficient", "Felt safe & comfortable", "Enjoyable & meaningful",
]
LIKERT_ITEMS = SATISFACTION_ITEMS + AGREEMENT_ITEMS
RECOMMEND_SCORE = {"yes": 1.0, "maybe": 0.5, "no": 0.0}

STOPWORDS = set("""a an the and or of to in on for with is are was were be been it this that
i we you they he she my our your their at as by from but not so very more most
would will can could should have has had do did does me us them its it's i'm
event events pasigarbo future make making also""".split())
NON_INFORMATIVE = {"none", "n/a", "na", "no", "nothing", "nice", "secret", "-", ""}


# --------------------------------------------------------------------------
# Loading and cleaning
# --------------------------------------------------------------------------
def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename long Google Form headers to short, stable names."""
    rename, used = {}, set()
    for col in df.columns:
        key = str(col).strip().lower()
        for keyword, short in COLUMN_MAP:
            if keyword in key and short not in used:
                rename[col] = short
                used.add(short)
                break
    return df.rename(columns=rename)


def clean_survey(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize names, trim text, coerce Likert items to numbers, add scores."""
    df = standardize_columns(df).copy()

    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype("string").str.strip().replace("", pd.NA)

    if "timestamp" in df:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    for c in LIKERT_ITEMS:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").clip(1, 5)

    if "problems" in df:  # remove stray trailing commas from multi-select answers
        df["problems"] = df["problems"].str.rstrip(", ").str.strip()

    items = [c for c in LIKERT_ITEMS if c in df]
    if items:
        df["Satisfaction index"] = df[items].mean(axis=1).round(2)
    if "recommend" in df:
        df["recommend_score"] = df["recommend"].str.lower().map(RECOMMEND_SCORE)
    return df.drop_duplicates().reset_index(drop=True)


# --------------------------------------------------------------------------
# Summaries
# --------------------------------------------------------------------------
def split_multi(series: pd.Series) -> pd.Series:
    """Split 'A, B, C' multi-select answers. Splits only before a capital letter so
    option names that contain commas stay intact."""
    s = series.dropna().astype(str)
    parts = s.str.split(r",\s*(?=[A-Z])").explode().str.strip(" ,")
    return parts[parts != ""]


def multi_counts(series: pd.Series) -> pd.DataFrame:
    n = series.notna().sum()
    vc = split_multi(series).value_counts().reset_index()
    vc.columns = ["option", "count"]
    vc["% of respondents"] = (vc["count"] / max(n, 1) * 100).round(1)
    return vc


def likert_summary(df: pd.DataFrame, items: list[str]) -> pd.DataFrame:
    rows = []
    for c in items:
        s = df[c].dropna()
        rows.append({
            "item": c,
            "mean": round(s.mean(), 2) if len(s) else np.nan,
            "std": round(s.std(), 2) if len(s) > 1 else 0.0,
            "% satisfied (4-5)": round((s >= 4).mean() * 100, 1) if len(s) else np.nan,
            "% dissatisfied (1-2)": round((s <= 2).mean() * 100, 1) if len(s) else np.nan,
            "n": len(s),
        })
    return pd.DataFrame(rows).sort_values("mean")


def likert_distribution(df: pd.DataFrame, items: list[str]) -> pd.DataFrame:
    """Long table of % of respondents choosing each rating, per item."""
    out = []
    for c in items:
        vc = df[c].value_counts(normalize=True).reindex([1, 2, 3, 4, 5], fill_value=0)
        for rating, share in vc.items():
            out.append({"item": c, "rating": str(int(rating)), "percent": round(share * 100, 1)})
    return pd.DataFrame(out)


def importance_performance(df: pd.DataFrame, items: list[str], target: str) -> pd.DataFrame:
    """Importance = correlation of each item with the target (derived importance);
    Performance = mean rating. 'Fix first' = high importance, low performance."""
    rows = []
    for c in items:
        if c == target:
            continue
        pair = df[[c, target]].dropna()
        corr = pair[c].corr(pair[target]) if len(pair) > 2 else np.nan
        rows.append({"item": c, "importance": 0.0 if pd.isna(corr) else round(corr, 2),
                     "performance": round(df[c].mean(), 2)})
    ip = pd.DataFrame(rows)
    if ip.empty:
        return ip
    imp_med, perf_med = ip["importance"].median(), ip["performance"].median()
    ip["quadrant"] = np.select(
        [(ip.importance >= imp_med) & (ip.performance < perf_med),
         (ip.importance >= imp_med) & (ip.performance >= perf_med),
         (ip.importance < imp_med) & (ip.performance < perf_med)],
        ["Fix first", "Keep up the good work", "Low priority"],
        default="Possible overkill")
    return ip


def group_means(df: pd.DataFrame, group: str, items: list[str]) -> pd.DataFrame:
    return df.groupby(group)[items].mean().round(2)


# --------------------------------------------------------------------------
# Clustering
# --------------------------------------------------------------------------
def cluster_respondents(df: pd.DataFrame, items: list[str], k: int, seed: int = 42):
    """K-Means on standardized ratings. Returns (labels, silhouette, pca_xy).
    Returns None if the data cannot support the requested k."""
    X = df[items].dropna()
    if len(X) <= k or k < 2:
        return None
    Xs = StandardScaler().fit_transform(X)
    Xs = np.nan_to_num(Xs)  # constant columns -> 0
    km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(Xs)
    sil = silhouette_score(Xs, km.labels_) if len(set(km.labels_)) > 1 else np.nan
    xy = PCA(n_components=2, random_state=seed).fit_transform(Xs)
    return pd.Series(km.labels_, index=X.index, name="cluster"), sil, xy


# --------------------------------------------------------------------------
# Text mining
# --------------------------------------------------------------------------
def keyword_counts(series: pd.Series, top: int = 15) -> pd.DataFrame:
    words = []
    for text in series.dropna().astype(str):
        if text.strip().lower() in NON_INFORMATIVE:
            continue
        words += [w for w in re.findall(r"[a-zA-Z']{3,}", text.lower()) if w not in STOPWORDS]
    vc = pd.Series(words, dtype="string").value_counts().head(top).reset_index()
    vc.columns = ["word", "count"]
    return vc
