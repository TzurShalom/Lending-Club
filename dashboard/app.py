from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Set page title and layout
st.set_page_config(page_title="Credit Risk Dashboard", layout="wide")

# Define the available models and their corresponding column names in the dataset
MODELS = {
    "LightGBM – borrower only": "gbm_B",
    "Logistic – borrower only": "logit_B",
    "LightGBM – with lender pricing": "gbm_A",
    "Logistic – with lender pricing": "logit_A",
    "Lender interest rate (baseline)": "int_rate_orig",
}

# Load the dataset from a Parquet file and cache it for performance
@st.cache_data
def load():
    return pd.read_parquet(Path(__file__).parent / "dashboard_data.parquet")

# Define a function to approve a share of loans based on the specified score
# frame: DataFrame containing loan data
# score: Column name used for ranking loans
# share: Fraction of loans to approve (between 0 and 1)
# (len(s) * share) calculates the number of loans to approve based on the share
# max(1, ...) ensures that at least one loan is approved
# iloc[: ...] selects the top loans based on the calculated number to approve
def approve(frame, score, share):
    s = frame.sort_values(score)
    return s.iloc[: max(1, int(len(s) * share))]

# Define a function to calculate the ROI curve for different approval rates
# frame: DataFrame containing loan data
# score: Column name used for ranking loans
# label: Label for the model in the plot
# points: Number of points to calculate along the curve
# cumsum() calculates the cumulative sum of profit and funded amount
# np.linspace(0.02, 1, points) generates evenly spaced approval rates from 2% to 100%
# np.maximum((shares * len(s)).astype(int) - 1, 0) calculates the index for each approval rate
def roi_curve(frame, score, label, points=50):
    s = frame.sort_values(score)
    cum_profit = s["profit"].cumsum().to_numpy()
    cum_funded = s["funded_amnt"].cumsum().to_numpy()
    shares = np.linspace(0.02, 1, points)
    idx = np.maximum((shares * len(s)).astype(int) - 1, 0)
    return pd.DataFrame({
        "Approval rate (%)": shares * 100,
        "ROI (%)": cum_profit[idx] / cum_funded[idx] * 100,
        "Model": label,
    })


# Load the dataset
df = load()

# Set the title and caption for the dashboard
st.title("Credit Risk: Loan Approval Policy Simulator")
st.caption("Lending Club, 36-month loans issued in 2015 (test set). "
           "Loans are ranked from lowest to highest predicted risk, "
           "and the safest share is approved.")

# ---- Sidebar controls ----

# Set up the sidebar for user inputs
# header() adds a header to the sidebar for policy settings
st.sidebar.header("Policy settings")

# Allow the user to select a ranking model from the available options
# selectbox() creates a dropdown menu for model selection
model_label = st.sidebar.selectbox("Ranking model", list(MODELS), index=0)

# Allow the user to select the share of applications to approve using a slider
# slider() creates a slider for selecting the approval rate percentage
rate = st.sidebar.slider("Share of applications approved (%)", 5, 100, 40, step=5)

# Allow the user to filter loans by grade and purpose using multiselect options
# dropna() removes any missing values from the "grade" and "purpose" columns
# unique() retrieves the unique values from the columns
# multiselect() creates a multi-selection box for filtering grades and purposes
grades = sorted(df["grade"].dropna().unique())
purposes = sorted(df["purpose"].dropna().unique())
sel_grades = st.sidebar.multiselect("Grade", grades, default=grades)
sel_purposes = st.sidebar.multiselect("Purpose", purposes, default=purposes)

# Filter the dataset based on the selected grades and purposes
# isin() checks if the values in the "grade" and "purpose" columns are in the selected lists
# pool contains only the loans that match the selected filters
pool = df[df["grade"].isin(sel_grades) & df["purpose"].isin(sel_purposes)]
if len(pool) < 500:
    st.warning("Too few loans match the filters. Widen the selection.")
    st.stop()

#---- Metrics and charts ----

# Calculate the score and share based on the selected model and approval rate
score = MODELS[model_label]
share = rate / 100

# Calculate the approved loans based on the selected model and share
# "int_rate_orig" is used as a baseline for comparison
a = approve(pool, score, share)
base = approve(pool, "int_rate_orig", share)

# Define a function to calculate the ROI (Return on Investment) for a given DataFrame
def roi(x):
    return x["profit"].sum() / x["funded_amnt"].sum()

# Calculate the default rates for all applications and approved applications
default_all = pool["is_default"].mean()
default_app = a["is_default"].mean()

# columns() creates a layout with 5 columns for displaying metrics
c1, c2, c3, c4, c5 = st.columns(5)

# loans approved metric shows the total number of approved loans formatted with commas
c1.metric("Loans approved", f"{len(a):,}")

# default rate metric shows the default rate for approved loans and the difference compared to all applications
c2.metric("Default rate (approved)", f"{default_app * 100:.1f}%",
          f"{(default_app - default_all) * 100:+.1f} pp vs all applications",
          delta_color="inverse")

# total profit metric shows the total profit from approved loans formatted in millions of dollars
c3.metric("Total profit", f"${a['profit'].sum() / 1e6:,.1f}M")

# roi metric shows the ROI for approved loans and the difference compared to approving all loans
c4.metric("ROI", f"{roi(a) * 100:.2f}%",
          f"{(roi(a) - roi(pool)) * 100:+.2f} pp vs approve-all")

# roi vs lender baseline metric shows the difference in ROI between the selected model and the lender's baseline interest rate
c5.metric("ROI vs lender baseline", f"{(roi(a) - roi(base)) * 100:+.2f} pp",
          "same approval rate", delta_color="off")

# ---- Charts ----

left, right = st.columns(2)

# Calculate the ROI curves for all models and concatenate them into a single DataFrame
curves = pd.concat([roi_curve(pool, col, name) for name, col in MODELS.items()])

# Create a line chart to visualize the ROI vs approval rate for different models
fig = px.line(curves, x="Approval rate (%)", y="ROI (%)", color="Model",
              title="ROI vs approval rate")
fig.add_vline(x=rate, line_dash="dash", line_color="gray")
fig.update_layout(legend=dict(orientation="h", y=-0.3))

# Display the ROI vs approval rate chart in the left column
left.plotly_chart(fig, use_container_width=True)

# Calculate the default rates by grade for all applications and approved applications
by_grade = pd.concat(
    [pool.groupby("grade")["is_default"].mean().rename("All applications"),
     a.groupby("grade")["is_default"].mean().rename("Approved")],
    axis=1,).reset_index().melt(id_vars="grade", var_name="Group", value_name="Default rate")

# Create a bar chart to visualize the default rates by grade for all applications and approved applications
fig2 = px.bar(by_grade, x="grade", y="Default rate", color="Group", barmode="group",
              title="Default rate by grade")
fig2.update_yaxes(tickformat=".0%")

# Display the default rate by grade chart in the right column
right.plotly_chart(fig2, use_container_width=True)

# Display methodology and limitations
with st.expander("Methodology and limitations"):
    st.markdown("""
- Profit per loan = total payments received minus funded amount (actual outcomes).
- ROI = total profit / total funded; not time-adjusted (no IRR or cost of capital).
- Only accepted loans are observed (selection bias); a single test year (2015).
- The model ranks borrowers well but underestimates absolute default rates in 2015.
""")