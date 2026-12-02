import streamlit as st
import pandas as pd

st.set_page_config(page_title="AI Credit Underwriting Agent", page_icon="🏦", layout="centered")

st.title("🏦 AI Credit Underwriting Agent")
st.caption("Deterministic Financial Math • Automated NACH Bounce Detection • Auditable Routing")

# Sample CSV download for instant testing
sample_csv = """Date,Description,Credit,Debit,Balance
2026-08-01,SALARY CREDIT - TECHCORP INDIA,85000,0,112000
2026-08-05,HDFC HOME LOAN EMI,0,28000,84000
2026-08-10,BAJAJ FINSERV CONSUMER EMI,0,6500,77500
2026-09-01,SALARY CREDIT - TECHCORP INDIA,85000,0,145000
2026-09-05,HDFC HOME LOAN EMI,0,28000,117000
2026-09-10,NACH RETURN - INSUFFICIENT FUNDS,0,500,116500
2026-10-01,SALARY CREDIT - TECHCORP INDIA,85000,0,180000
2026-10-05,HDFC HOME LOAN EMI,0,28000,152000
2026-10-10,BAJAJ FINSERV CONSUMER EMI,0,6500,145500"""

st.download_button("📥 Download Sample Bank Statement CSV", sample_csv, "sample_borrower.csv", "text/csv")

uploaded_file = st.file_uploader("Upload Borrower Bank Statement (CSV)", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("Raw Bank Statement Preview")
    st.dataframe(df, use_container_width=True)

    # Deterministic Underwriting Rules
    salary_rows = df[df["Description"].str.contains("SALARY", case=False, na=False)]
    emi_rows = df[df["Description"].str.contains("EMI", case=False, na=False)]
    bounce_rows = df[df["Description"].str.contains("NACH RETURN|BOUNCE|ECS RETURN", case=False, na=False)]

    months = max(df["Date"].str.slice(0, 7).nunique(), 1)
    avg_salary = salary_rows["Credit"].sum() / months
    monthly_emi = emi_rows["Debit"].sum() / months
    dti_ratio = (monthly_emi / avg_salary * 100) if avg_salary > 0 else 100.0
    bounce_count = len(bounce_rows)

    st.divider()
    st.subheader("📊 Underwriting Risk Scorecard")

    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Monthly Salary", f"₹{avg_salary:,.0f}")
    col2.metric("Monthly EMI Obligations", f"₹{monthly_emi:,.0f}")
    col3.metric("Debt-to-Income (DTI)", f"{dti_ratio:.2f}%", delta="Limit: < 40%", delta_color="inverse")

    # Risk & Compliance Flags
    if bounce_count > 0:
        st.error(f"🚨 NACH/ECS Bounce Flag: {bounce_count} DETECTED")
        for _, row in bounce_rows.iterrows():
            st.write(f"- *{row['Date']}*: {row['Description']} (₹{row['Debit']})")
    else:
        st.success("✅ NACH/ECS Bounce Flag: 0 DETECTED")

    # Final Routing Decision
    st.subheader("⚖️ Final Routing Decision")
    if dti_ratio < 40.0 and bounce_count == 0:
        st.success("*AUTO-APPROVE:* Borrower meets all DTI (<40%) and repayment conduct criteria.")
    else:
        st.warning("*ROUTE TO HUMAN CREDIT OFFICER:* Escalated due to DTI > 40% or NACH return flag.")
