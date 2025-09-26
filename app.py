# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import numpy as np

st.set_page_config(layout="wide", page_title="COVID-19 Research Publications Explorer")

@st.cache_data
def load_and_clean(path="metadata.csv", threshold=0.8):
    # Load
    df = pd.read_csv(path, low_memory=False)

    # Ensure there are rows
    if df.shape[0] == 0:
        return pd.DataFrame()

    # Keep columns with at least threshold fraction of non-null values
    min_non_null = int(threshold * len(df))
    df = df.dropna(axis=1, thresh=min_non_null)

    # Standardize important column names if variations exist
    # (common variations: publish_date, publish_time, year, publish_year)
    col_map = {}
    if "publish_time" not in df.columns:
        for alt in ("publish_date", "pub_date", "date"):
            if alt in df.columns:
                col_map[alt] = "publish_time"
                break
    if "publish_year" not in df.columns:
        # if there's a 'year' column, rename
        if "year" in df.columns:
            col_map["year"] = "publish_year"

    if col_map:
        df = df.rename(columns=col_map)

    # Try to parse publish_time into datetime and create publish_year
    if "publish_time" in df.columns:
        # Some values may only be years already, or have unknown formats
        df["publish_time_parsed"] = pd.to_datetime(df["publish_time"], errors="coerce")
        # if parsing failed for many rows, try extracting 4-digit year from string
        if df["publish_time_parsed"].isna().mean() > 0.2:
            years = df["publish_time"].astype(str).str.extract(r"(\b(19|20)\d{2}\b)")[0]
            df["publish_time_parsed"] = pd.to_datetime(years, format="%Y", errors="coerce")

        # Create publish_year numeric column
        df["publish_year"] = df["publish_time_parsed"].dt.year
    # If publish_year exists (and not null), keep it numeric
    if "publish_year" in df.columns:
        df["publish_year"] = pd.to_numeric(df["publish_year"], errors="coerce")

    # Drop rows missing critical fields
    required = [c for c in ("cord_uid", "title") if c in df.columns]
    # we treat publish_year as critical if available
    if "publish_year" in df.columns:
        required.append("publish_year")

    if required:
        df = df.dropna(subset=required)

    # Fill less-important missing values with placeholders
    if "journal" in df.columns:
        df["journal"] = df["journal"].fillna("Unknown Journal")
    else:
        df["journal"] = "Unknown Journal"

    if "authors" in df.columns:
        df["authors"] = df["authors"].fillna("Unknown")
    else:
        df["authors"] = "Unknown"

    if "source" in df.columns:
        df["source"] = df["source"].fillna("Unknown Source")
    else:
        df["source"] = "Unknown Source"

    # Remove rows where title is empty after cleaning
    df = df[df["title"].astype(str).str.strip().ne("")]

    # Ensure publish_year is integer where possible (drop rows without it if present)
    if "publish_year" in df.columns:
        df = df.dropna(subset=["publish_year"])
        df["publish_year"] = df["publish_year"].astype(int)

    # Reset index for tidy display
    df = df.reset_index(drop=True)

    return df

# --- Load data ---
with st.spinner("Loading data..."):
    df_cleaned = load_and_clean("metadata.csv", threshold=0.8)

if df_cleaned.empty:
    st.title("COVID-19 Research Publications Explorer")
    st.error("No data available after cleaning. Check `metadata.csv` or the cleaning threshold.")
    st.stop()

st.title("COVID-19 Research Publications Explorer")
st.markdown("Explore cleaned COVID-19 research publication data interactively.")

# Sidebar controls
with st.sidebar:
    st.header("Filters")
    # Year slider (if publish_year exists)
    if "publish_year" in df_cleaned.columns:
        min_year = int(df_cleaned["publish_year"].min())
        max_year = int(df_cleaned["publish_year"].max())
        year_selected = st.slider(
            "Select publication year range",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year)
        )
    else:
        year_selected = None

    journals = sorted(df_cleaned["journal"].dropna().unique().tolist())
    journals_selected = st.multiselect("Select journals", journals, default=journals[:10] if len(journals) > 10 else journals)

    show_wordcloud = st.checkbox("Show word cloud", value=True)
    n_top_journals = st.slider("Number of top journals (bar chart)", 3, 30, 10)

# Apply filters
filtered_df = df_cleaned.copy()
if year_selected and "publish_year" in filtered_df.columns:
    filtered_df = filtered_df[(filtered_df["publish_year"] >= year_selected[0]) & (filtered_df["publish_year"] <= year_selected[1])]

if journals_selected:
    filtered_df = filtered_df[filtered_df["journal"].isin(journals_selected)]

st.subheader("Filtered Data Sample")
st.dataframe(filtered_df.head(200))

# Layout: 2 columns for charts
col1, col2 = st.columns(2)

# Publications over time
with col1:
    st.markdown("### Publications Over Time")
    if "publish_year" in filtered_df.columns:
        pubs_per_year = filtered_df.groupby("publish_year").size().sort_index()
        # make sure index covers full range for smooth line
        full_idx = np.arange(pubs_per_year.index.min(), pubs_per_year.index.max() + 1)
        pubs_per_year = pubs_per_year.reindex(full_idx, fill_value=0)

        fig, ax = plt.subplots()
        pubs_per_year.plot(ax=ax, marker="o")
        ax.set_xlabel("Year")
        ax.set_ylabel("Number of Publications")
        ax.set_title("Publications Over Time")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        st.pyplot(fig)
    else:
        st.info("No publish_year column available to plot publications over time.")

# Top journals bar chart
with col2:
    st.markdown("### Top Journals")
    top_journals = filtered_df["journal"].value_counts().head(n_top_journals)
    fig2, ax2 = plt.subplots()
    top_journals.plot(kind="bar", ax=ax2)
    ax2.set_xlabel("Journal")
    ax2.set_ylabel("Number of Publications")
    ax2.set_title("Top Publishing Journals")
    plt.xticks(rotation=45, ha="right")
    st.pyplot(fig2)

# Word cloud
df_cleaned = df_cleaned[
    df_cleaned["title"].str.encode("ascii", "ignore").str.decode("ascii") == df_cleaned["title"]
]

if show_wordcloud:
    st.markdown("### Title Word Cloud")
    text = " ".join(filtered_df["title"].dropna().astype(str).tolist())
    if text.strip():
        wc = WordCloud(width=800, height=400, background_color="white").generate(text)
        fig3, ax3 = plt.subplots(figsize=(10, 4))
        ax3.imshow(wc, interpolation="bilinear")
        ax3.axis("off")
        st.pyplot(fig3)
    else:
        st.info("No title text available for word cloud.")

# Source distribution pie chart (small)
st.markdown("### Source Distribution")
source_counts = filtered_df["source"].value_counts()
if not source_counts.empty:
    fig4, ax4 = plt.subplots()
    # If too many distinct sources, show top 8 and group others
    if len(source_counts) > 8:
        top = source_counts.head(8)
        others = source_counts.iloc[8:].sum()
        top["Other"] = others
        top.plot(kind="pie", ax=ax4, autopct="%1.1f%%", startangle=140)
    else:
        source_counts.plot(kind="pie", ax=ax4, autopct="%1.1f%%", startangle=140)
    ax4.set_ylabel("")
    ax4.set_title("Paper Counts by Source")
    st.pyplot(fig4)
else:
    st.info("No source information available.")

# Option to download filtered data
csv = filtered_df.to_csv(index=False)
st.download_button("Download filtered data (CSV)", csv, "filtered_publications.csv", "text/csv")

