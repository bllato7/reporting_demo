import pandas as pd

from generators.account import GROUP_ACCOUNTS


def generate_financial_statement_lines() -> dict[str, pd.DataFrame]:
    lines = [
        ("FSL_PL_REVENUE", "P&L", "Revenue", 10),
        ("FSL_PL_DISCOUNTS", "P&L", "Discounts", 20),
        ("FSL_PL_NET_REVENUE", "P&L", "Net Revenue", 30),
        ("FSL_PL_COGS", "P&L", "COGS", 40),
        ("FSL_PL_GROSS_PROFIT", "P&L", "Gross Profit", 50),
        ("FSL_PL_SALES_EXP", "P&L", "Sales Expenses", 60),
        ("FSL_PL_ADMIN_EXP", "P&L", "Admin Expenses", 70),
        ("FSL_PL_PROD_OH", "P&L", "Production Overhead", 80),
        ("FSL_PL_EBITDA", "P&L", "EBITDA", 90),
        ("FSL_PL_DEPR", "P&L", "Depreciation", 100),
        ("FSL_PL_EBIT", "P&L", "EBIT", 110),
        ("FSL_PL_INTEREST", "P&L", "Interest", 120),
        ("FSL_PL_TAX", "P&L", "Tax", 130),
        ("FSL_PL_NET_PROFIT", "P&L", "Net Profit", 140),
        ("FSL_BS_CASH", "Balance Sheet", "Cash", 10),
        ("FSL_BS_AR", "Balance Sheet", "Trade Receivables", 20),
        ("FSL_BS_INV", "Balance Sheet", "Inventory", 30),
        ("FSL_BS_FA", "Balance Sheet", "Fixed Assets", 40),
        ("FSL_BS_TOTAL_ASSETS", "Balance Sheet", "Total Assets", 50),
        ("FSL_BS_AP", "Balance Sheet", "Trade Payables", 60),
        ("FSL_BS_VAT", "Balance Sheet", "VAT Payable", 70),
        ("FSL_BS_LOANS", "Balance Sheet", "Loans", 80),
        ("FSL_BS_EQUITY", "Balance Sheet", "Equity", 90),
        ("FSL_BS_RETAINED", "Balance Sheet", "Retained Earnings", 100),
        ("FSL_BS_CURRENT_EARNINGS", "Balance Sheet", "Current Year Earnings", 105),
        ("FSL_BS_TOTAL_EQL", "Balance Sheet", "Total Equity and Liabilities", 110),
        ("FSL_CF_NET_PROFIT", "Cash Flow", "Net Profit", 10),
        ("FSL_CF_DEPR", "Cash Flow", "Depreciation", 20),
        ("FSL_CF_AR_CHANGE", "Cash Flow", "Change in Receivables", 30),
        ("FSL_CF_INV_CHANGE", "Cash Flow", "Change in Inventory", 40),
        ("FSL_CF_AP_CHANGE", "Cash Flow", "Change in Payables", 50),
        ("FSL_CF_OCF", "Cash Flow", "Operating Cash Flow", 60),
        ("FSL_CF_CAPEX", "Cash Flow", "Capex", 70),
        ("FSL_CF_FINANCING", "Cash Flow", "Financing Cash Flow", 80),
        ("FSL_CF_NET_CASH", "Cash Flow", "Net Change in Cash", 90),
        ("FSL_CF_OPENING_CASH", "Cash Flow", "Opening Cash", 100),
        ("FSL_CF_CLOSING_CASH", "Cash Flow", "Closing Cash", 110),
    ]
    dim = pd.DataFrame(
        [
            {
                "FinancialStatementLineKey": key,
                "StatementName": statement,
                "LineName": name,
                "SortOrder": sort,
                "TranslationKey": key,
            }
            for key, statement, name, sort in lines
        ]
    )
    mappings = []
    for group_key, _, _, _, line_key, *_ in GROUP_ACCOUNTS:
        mappings.append({"GroupAccountKey": group_key, "FinancialStatementLineKey": line_key})
    return {
        "DimFinancialStatementLine": dim,
        "BridgeAccountToStatementLine": pd.DataFrame(mappings),
    }
