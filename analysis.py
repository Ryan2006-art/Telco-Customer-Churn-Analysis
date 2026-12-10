"""Run: python analysis.py 'customer churn.xlsx' [output_directory]
Dependencies: pandas, openpyxl, XlsxWriter. Keep queries.sql beside this script.
"""
import argparse
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

COHORTS = ["0–12 Months", "13–24 Months", "25–48 Months", "49+ Months"]
SEGMENTS = {
    "Tenure": "TenureGroup", "Internet Service": "InternetService",
    "Tech Support": "TechSupport", "Online Security": "OnlineSecurity",
    "Senior Citizen": "SeniorCitizen",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(source):
    df = pd.read_excel(source, keep_default_na=False)
    df.columns = df.columns.str.strip()
    require(df.columns.is_unique, "Duplicate column names")
    text_columns = df.select_dtypes(include=["object", "string"]).columns
    trimmed = 0
    for col in text_columns:
        original = df[col].astype("string")
        stripped = original.str.strip()
        trimmed += int(original.ne(stripped).sum())
        df[col] = stripped.mask(stripped.eq(""))
    raw_rows = len(df)
    df = df.drop_duplicates().copy()
    blanks = df["TotalCharges"].isna()
    for col in ["tenure", "SeniorCitizen", "MonthlyCharges", "TotalCharges"]:
        df[col] = pd.to_numeric(df[col], errors="raise")
    require(df["tenure"].ge(0).all() and df["tenure"].mod(1).eq(0).all(),
            "Invalid tenure")
    require(df.loc[blanks, "tenure"].eq(0).all(),
            "Missing TotalCharges for positive-tenure customers")
    require(df.drop(columns="TotalCharges").notna().all().all(),
            "Unexpected missing fields")
    require(df["customerID"].is_unique, "Duplicate customer IDs")
    require(df["Churn"].isin(["Yes", "No"]).all(), "Invalid churn status")
    require(df["SeniorCitizen"].isin([0, 1]).all(), "Invalid senior flag")
    for col in ["MonthlyCharges", "TotalCharges"]:
        values = df[col].dropna()
        require(np.isfinite(values).all() and values.ge(0).all()
                and np.allclose(values * 100, (values * 100).round(),
                                rtol=0, atol=1e-7), f"Invalid {col}")
    df["TenureGroup"] = pd.cut(
        df["tenure"], [-1, 12, 24, 48, float("inf")], labels=COHORTS
    ).astype("string")
    audit = {
        "Source rows": raw_rows,
        "Clean rows": len(df),
        "Text cells trimmed": trimmed,
        "Duplicate rows removed": raw_rows - len(df),
        "Duplicate customer IDs after cleaning": int(df["customerID"].duplicated().sum()),
        "Zero-tenure TotalCharges left blank": int(blanks.sum()),
        "Other missing cells": int(df.drop(columns="TotalCharges").isna().sum().sum()),
    }
    return df, audit


def export_workbook(df, audit, destination):
    audit_df = pd.DataFrame(audit.items(), columns=["Audit check", "Result"])
    with pd.ExcelWriter(destination, engine="xlsxwriter",
                        engine_kwargs={"options": {"strings_to_formulas": False,
                                                   "strings_to_urls": False}}) as writer:
        money = writer.book.add_format({"num_format": '"$"#,##0.00'})
        for sheet, frame in [("Customers", df), ("Cleaning audit", audit_df)]:
            frame.to_excel(writer, sheet_name=sheet, index=False)
            ws = writer.sheets[sheet]
            ws.freeze_panes(1, 0)
            ws.autofilter(0, 0, len(frame), len(frame.columns) - 1)
            for i, col in enumerate(frame.columns):
                is_money = col in {"MonthlyCharges", "TotalCharges"}
                shown = (frame[col].dropna().map(lambda amount: f"${amount:,.2f}")
                         if is_money else frame[col].dropna().astype(str))
                width = max([len(col), 10, *shown.str.len().tolist()]) + 6
                ws.set_column(i, i, width, money if is_money else None)


def metrics(frame):
    lost = frame.loc[frame["Churn"].eq("Yes"), "MonthlyCharges"]
    return len(frame), len(lost), 100 * len(lost) / len(frame), lost.sum()


def compare(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=0.005000001)


def validate(df, results):
    overview, segments, contracts, revenue = results
    n, churned, rate, lost = metrics(df)
    compare(overview.iloc[0], [n, n - churned, churned, rate])
    views = {}
    for dimension, col in SEGMENTS.items():
        groups = df[col].map({0: "No", 1: "Yes"}) if col == "SeniorCitizen" else df[col]
        views[dimension] = {str(key): metrics(rows) for key, rows in df.groupby(groups)}
    require(len(segments) == sum(map(len, views.values())), "Segment count mismatch")
    for row in segments.itertuples(index=False):
        compare([row.customers, row.churned, row.churn_pct, row.churned_mrr],
                views[row.dimension][row.segment])
    contracts_expected = {}
    for dimension, columns in [("Contract", ["Contract"]), ("Payment", ["PaymentMethod"]),
                               ("Combination", ["Contract", "PaymentMethod"])]:
        for key, rows in df.groupby(columns[0] if len(columns) == 1 else columns):
            contract, payment = (key if dimension == "Combination" else
                                 (key, "All") if dimension == "Contract" else ("All", key))
            contracts_expected[dimension, contract, payment] = metrics(rows)
    require(len(contracts) == len(contracts_expected), "Contract/payment count mismatch")
    rates = sorted({value[2] for key, value in contracts_expected.items()
                    if key[0] == "Combination"}, reverse=True)
    for row in contracts.itertuples(index=False):
        expected = contracts_expected[row.dimension, row.contract_type, row.payment_method]
        compare([row.customers, row.churned, row.churn_pct, row.churned_mrr], expected)
        if row.dimension == "Combination":
            require(row.risk_rank == rates.index(expected[2]) + 1, "Risk rank mismatch")
    total = df["MonthlyCharges"].sum()
    averages = df.groupby("Churn")["MonthlyCharges"].mean()
    compare(revenue.iloc[0], [total, lost, 100 * lost / total, averages["Yes"], averages["No"]])


def run(source, output):
    df, audit = clean(source)
    sql = Path(__file__).with_name("queries.sql").read_text(encoding="utf-8")
    with sqlite3.connect(":memory:") as db:
        df.to_sql("telco_customers", db, index=False,
                  dtype={"MonthlyCharges": "DECIMAL(12,2)", "TotalCharges": "DECIMAL(12,2)"})
        results = [pd.read_sql_query(query, db) for query in sql.split(";") if query.strip()]
    validate(df, results)
    output.mkdir(parents=True, exist_ok=True)
    export_workbook(df, audit, output / "telco_churn_cleaned.xlsx")
    print(pd.Series(audit).to_string())
    for index, result in enumerate(results, 1):
        print(f"\nQ{index}\n{result.to_string(index=False)}")
    return df, audit, results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    run(args.source, args.output)
