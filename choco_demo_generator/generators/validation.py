from __future__ import annotations

import pandas as pd

from generators.account import PL_ACCOUNT_KEYS

def validate_model(tables: dict[str, pd.DataFrame], config: dict) -> list[str]:
    errors: list[str] = []
    gl = tables["FactGeneralLedger"]
    sales = tables["FactSalesInvoice"]

    doc_balance = gl.groupby(["AccountingDocumentNumber", "CompanyKey"])[["DebitAmountLocal", "CreditAmountLocal"]].sum()
    unbalanced = doc_balance[(doc_balance["DebitAmountLocal"] - doc_balance["CreditAmountLocal"]).abs() > 0.01]
    if not unbalanced.empty:
        errors.append(f"{len(unbalanced)} accounting documents are not balanced")

    revenue_accounts = {4000, 4010, 4020, 4030, 4100}
    sales_revenue_lines = gl[(gl.GroupAccountKey.isin(revenue_accounts)) & (gl.SourceDocumentType == "SalesInvoice")]
    gl_revenue = -sales_revenue_lines["AmountLocal"].sum()
    sales_revenue = sales["NetSalesAmount"].sum()
    if abs(gl_revenue - sales_revenue) > 0.05:
        errors.append(f"GL revenue {gl_revenue:.2f} does not match sales invoice revenue {sales_revenue:.2f}")

    gl_cogs = gl[(gl.GroupAccountKey.isin([5000, 5010])) & (gl.SourceDocumentType == "SalesInvoice")]["AmountLocal"].sum()
    sales_cogs = sales["COGSAmount"].sum()
    if abs(gl_cogs - sales_cogs) > 0.05:
        errors.append(f"GL COGS {gl_cogs:.2f} does not match sales invoice COGS {sales_cogs:.2f}")

    fk_checks = [
        ("FactSalesInvoice", "CompanyKey", "DimCompany"),
        ("FactSalesInvoice", "PlantKey", "DimPlant"),
        ("FactSalesInvoice", "CustomerKey", "DimCustomer"),
        ("FactSalesInvoice", "ProductKey", "DimProduct"),
        ("FactSalesInvoice", "SalesChannelKey", "DimSalesChannel"),
        ("FactGeneralLedger", "CompanyKey", "DimCompany"),
        ("FactGeneralLedger", "PlantKey", "DimPlant"),
        ("FactGeneralLedger", "LocalAccountKey", "DimAccountLocal"),
        ("FactGeneralLedger", "GroupAccountKey", "DimAccountGroup"),
        ("FactGeneralLedger", "CostCenterKey", "DimCostCenter"),
        ("FactFinanceBudget", "GroupAccountKey", "DimAccountGroup"),
    ]
    for fact, column, dim in fk_checks:
        fact_values = set(tables[fact][column].dropna().astype(int))
        dim_values = set(tables[dim][column].dropna().astype(int))
        missing = fact_values - dim_values
        if missing:
            errors.append(f"{fact}.{column} has orphan keys: {sorted(missing)[:5]}")

    expected_pl = set(PL_ACCOUNT_KEYS)
    pl_movements = gl[gl.GroupAccountKey.isin(expected_pl)].groupby("GroupAccountKey")["AmountLocal"].sum()
    missing_pl = expected_pl - set(pl_movements.index)
    if missing_pl:
        errors.append(f"P&L accounts without movements: {sorted(missing_pl)}")

    bs = gl[gl.GroupAccountKey < 4000].groupby("GroupAccountKey")["AmountLocal"].sum()
    if bs.empty or (bs.abs() < 0.01).all():
        errors.append("Balance Sheet accounts do not produce cumulative balances")

    rates = tables["FactExchangeRate"]
    months = set(tables["DimDate"]["MonthStartDateKey"].unique())
    expected_pairs = {("PLN", "EUR"), ("EUR", "PLN"), ("EUR", "EUR"), ("PLN", "PLN")}
    for month in months:
        actual_pairs = set(
            rates[rates.MonthStartDateKey == month][["FromCurrencyCode", "ToCurrencyCode"]].itertuples(index=False, name=None)
        )
        if expected_pairs - actual_pairs:
            errors.append(f"Missing exchange-rate pairs for month {month}")
            break

    translations = set(tables["DimTranslation"]["TranslationKey"])
    for table_name, table in tables.items():
        if "TranslationKey" in table.columns:
            missing = set(table["TranslationKey"].dropna()) - translations
            if missing:
                errors.append(f"{table_name} uses missing TranslationKeys: {sorted(missing)[:5]}")

    return errors
