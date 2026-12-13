import pandas as pd
import streamlit as st

# What the user sees in "Sort by" -> the column it sorts
SORT_COLUMNS = {
    "Date": "Date",
    "Amount": "Amount",
    "Expense": "Expenses",
    "Category": "Category",
}


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Draw the sidebar filters and return only the rows that match them."""
    if df.empty:
        return df

    with st.sidebar:
        st.header("Filters")

        date_range = st.date_input(
            "Date range",
            value=(df["Date"].min(), df["Date"].max()),
        )

        all_categories = sorted(df["Category"].unique())
        categories = st.multiselect("Category", all_categories, default=all_categories)

        search = st.text_input("Search expense", placeholder="e.g. rent")

        st.header("Sort")
        sort_label = st.selectbox("Sort by", list(SORT_COLUMNS))
        order = st.segmented_control("Order", ["Descending", "Ascending"], default="Descending")

    filtered = df[df["Category"].isin(categories)]

    # While the user is still picking the end date, date_input returns only one date
    if len(date_range) == 2:
        start, end = date_range
        filtered = filtered[(filtered["Date"] >= start) & (filtered["Date"] <= end)]

    if search:
        filtered = filtered[
            filtered["Expenses"].str.contains(search, case=False, regex=False, na=False)
        ]

    return sort_expenses(filtered, SORT_COLUMNS[sort_label], ascending=order == "Ascending")


def sort_expenses(df: pd.DataFrame, column: str, ascending: bool = False) -> pd.DataFrame:
    """Sort the rows by one column.

    The sort is stable: rows with the same value keep their previous order (newest first).
    Text is compared without caring about upper or lower case.
    """
    def key(values):
        return values.str.lower() if pd.api.types.is_string_dtype(values) else values

    return df.sort_values(column, ascending=ascending, kind="stable", key=key)