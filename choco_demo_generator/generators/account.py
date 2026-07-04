import pandas as pd


GROUP_ACCOUNTS = [
    # key, name, statement, type, financial statement line, hierarchy
    (1000, "Operating Bank", "BS", "ASSET", "FSL_BS_CASH", "Assets", "Current Assets", "Cash and Cash Equivalents"),
    (1010, "Petty Cash", "BS", "ASSET", "FSL_BS_CASH", "Assets", "Current Assets", "Cash and Cash Equivalents"),
    (1100, "Trade Receivables Domestic", "BS", "ASSET", "FSL_BS_AR", "Assets", "Current Assets", "Trade Receivables"),
    (1110, "Trade Receivables Export", "BS", "ASSET", "FSL_BS_AR", "Assets", "Current Assets", "Trade Receivables"),
    (1200, "Raw Materials Inventory", "BS", "ASSET", "FSL_BS_INV", "Assets", "Current Assets", "Inventory"),
    (1210, "Finished Goods Inventory", "BS", "ASSET", "FSL_BS_INV", "Assets", "Current Assets", "Inventory"),
    (1500, "Production Machinery", "BS", "ASSET", "FSL_BS_FA", "Assets", "Non-current Assets", "Fixed Assets"),
    (1510, "Office Equipment", "BS", "ASSET", "FSL_BS_FA", "Assets", "Non-current Assets", "Fixed Assets"),
    (1590, "Accumulated Depreciation", "BS", "ASSET", "FSL_BS_FA", "Assets", "Non-current Assets", "Fixed Assets"),
    (2000, "Trade Payables Domestic", "BS", "LIABILITY", "FSL_BS_AP", "Equity and Liabilities", "Current Liabilities", "Trade Payables"),
    (2010, "Trade Payables Import", "BS", "LIABILITY", "FSL_BS_AP", "Equity and Liabilities", "Current Liabilities", "Trade Payables"),
    (2100, "Output VAT Payable", "BS", "LIABILITY", "FSL_BS_VAT", "Equity and Liabilities", "Current Liabilities", "Tax Liabilities"),
    (2110, "Input VAT Receivable", "BS", "ASSET", "FSL_BS_VAT", "Assets", "Current Assets", "Tax Receivables"),
    (2300, "Short-term Bank Loans", "BS", "LIABILITY", "FSL_BS_LOANS", "Equity and Liabilities", "Current Liabilities", "Loans"),
    (2310, "Long-term Bank Loans", "BS", "LIABILITY", "FSL_BS_LOANS", "Equity and Liabilities", "Non-current Liabilities", "Loans"),
    (3000, "Share Capital", "BS", "EQUITY", "FSL_BS_EQUITY", "Equity and Liabilities", "Equity", "Share Capital"),
    (3100, "Retained Earnings", "BS", "EQUITY", "FSL_BS_RETAINED", "Equity and Liabilities", "Equity", "Retained Earnings"),
    (3190, "Current Year Earnings", "BS", "EQUITY", "FSL_BS_CURRENT_EARNINGS", "Equity and Liabilities", "Equity", "Current Year Earnings"),
    (4000, "Retail Sales Revenue", "PL", "REVENUE", "FSL_PL_REVENUE", "P&L", "Revenue", "Product Sales"),
    (4010, "Wholesale Sales Revenue", "PL", "REVENUE", "FSL_PL_REVENUE", "P&L", "Revenue", "Product Sales"),
    (4020, "Online Sales Revenue", "PL", "REVENUE", "FSL_PL_REVENUE", "P&L", "Revenue", "Product Sales"),
    (4030, "B2B Sales Revenue", "PL", "REVENUE", "FSL_PL_REVENUE", "P&L", "Revenue", "Product Sales"),
    (4100, "Customer Discounts", "PL", "REVENUE", "FSL_PL_DISCOUNTS", "P&L", "Revenue", "Deductions"),
    (5000, "Ingredients COGS", "PL", "EXPENSE", "FSL_PL_COGS", "P&L", "Cost of Sales", "COGS"),
    (5010, "Packaging COGS", "PL", "EXPENSE", "FSL_PL_COGS", "P&L", "Cost of Sales", "COGS"),
    (5100, "Freight Out", "PL", "EXPENSE", "FSL_PL_SALES_EXP", "P&L", "Operating Expenses", "Sales Expenses"),
    (5110, "Marketing Campaigns", "PL", "EXPENSE", "FSL_PL_SALES_EXP", "P&L", "Operating Expenses", "Sales Expenses"),
    (5120, "Sales Commissions", "PL", "EXPENSE", "FSL_PL_SALES_EXP", "P&L", "Operating Expenses", "Sales Expenses"),
    (5200, "Office Rent", "PL", "EXPENSE", "FSL_PL_ADMIN_EXP", "P&L", "Operating Expenses", "Admin Expenses"),
    (5210, "IT and Software", "PL", "EXPENSE", "FSL_PL_ADMIN_EXP", "P&L", "Operating Expenses", "Admin Expenses"),
    (5220, "Professional Services", "PL", "EXPENSE", "FSL_PL_ADMIN_EXP", "P&L", "Operating Expenses", "Admin Expenses"),
    (5300, "Factory Payroll", "PL", "EXPENSE", "FSL_PL_PROD_OH", "P&L", "Production Costs", "Production Overhead"),
    (5310, "Factory Utilities", "PL", "EXPENSE", "FSL_PL_PROD_OH", "P&L", "Production Costs", "Production Overhead"),
    (5320, "Maintenance", "PL", "EXPENSE", "FSL_PL_PROD_OH", "P&L", "Production Costs", "Production Overhead"),
    (5330, "Quality Control", "PL", "EXPENSE", "FSL_PL_PROD_OH", "P&L", "Production Costs", "Production Overhead"),
    (5400, "Machinery Depreciation", "PL", "EXPENSE", "FSL_PL_DEPR", "P&L", "Depreciation", "Depreciation"),
    (5410, "Office Equipment Depreciation", "PL", "EXPENSE", "FSL_PL_DEPR", "P&L", "Depreciation", "Depreciation"),
    (5500, "Loan Interest", "PL", "EXPENSE", "FSL_PL_INTEREST", "P&L", "Finance Costs", "Interest"),
    (5510, "Bank Fees", "PL", "EXPENSE", "FSL_PL_INTEREST", "P&L", "Finance Costs", "Bank Fees"),
    (5600, "Current Income Tax", "PL", "EXPENSE", "FSL_PL_TAX", "P&L", "Tax", "Income Tax"),
]

PL_ACCOUNT_KEYS = [key for key, _, statement, *_ in GROUP_ACCOUNTS if statement == "PL"]
NON_POSTING_ACCOUNT_KEYS = {3190}

LOCAL_ACCOUNT_NAMES = {
    1: {
        1000: "Rachunek bankowy",
        1010: "Kasa",
        1100: "Należności handlowe krajowe",
        1110: "Należności handlowe eksportowe",
        1200: "Zapasy surowców",
        1210: "Zapasy wyrobów gotowych",
        1500: "Maszyny produkcyjne",
        1510: "Wyposażenie biurowe",
        1590: "Umorzenie środków trwałych",
        2000: "Zobowiązania handlowe krajowe",
        2010: "Zobowiązania handlowe importowe",
        2100: "VAT należny",
        2110: "VAT naliczony",
        2300: "Kredyty bankowe krótkoterminowe",
        2310: "Kredyty bankowe długoterminowe",
        3000: "Kapitał zakładowy",
        3100: "Zyski zatrzymane",
        4000: "Przychody ze sprzedaży detalicznej",
        4010: "Przychody ze sprzedaży hurtowej",
        4020: "Przychody ze sprzedaży online",
        4030: "Przychody ze sprzedaży B2B",
        4100: "Rabaty dla klientów",
        5000: "Koszt składników sprzedanych produktów",
        5010: "Koszt opakowań sprzedanych produktów",
        5100: "Transport sprzedaży",
        5110: "Kampanie marketingowe",
        5120: "Prowizje sprzedażowe",
        5200: "Czynsz biurowy",
        5210: "IT i oprogramowanie",
        5220: "Usługi profesjonalne",
        5300: "Wynagrodzenia produkcji",
        5310: "Media fabryczne",
        5320: "Utrzymanie ruchu",
        5330: "Kontrola jakości",
        5400: "Amortyzacja maszyn",
        5410: "Amortyzacja wyposażenia biurowego",
        5500: "Odsetki od kredytów",
        5510: "Opłaty bankowe",
        5600: "Podatek dochodowy bieżący",
    },
    2: {
        key: name
        for key, name, *_ in GROUP_ACCOUNTS
        if key not in NON_POSTING_ACCOUNT_KEYS
    },
}


def generate_accounts() -> dict[str, pd.DataFrame]:
    group_rows = []
    for sort_order, (key, name, statement, account_type, line_key, level1, level2, level3) in enumerate(GROUP_ACCOUNTS, start=1):
        group_rows.append(
            {
                "GroupAccountKey": key,
                "GroupAccountCode": str(key),
                "GroupAccountName": name,
                "StatementType": statement,
                "AccountType": account_type,
                "FinancialStatementLineKey": line_key,
                "AccountLevel1": level1,
                "AccountLevel2": level2,
                "AccountLevel3": level3,
                "AccountSortOrder": sort_order * 10,
                "IsPostingAccount": key not in NON_POSTING_ACCOUNT_KEYS,
            }
        )

    local_rows = []
    bridge_rows = []
    local_key = 1
    local_prefix = {1: "PL", 2: "DE"}
    for company_key in [1, 2]:
        for key, name, *_ in GROUP_ACCOUNTS:
            if key in NON_POSTING_ACCOUNT_KEYS:
                continue
            local_rows.append(
                {
                    "LocalAccountKey": local_key,
                    "CompanyKey": company_key,
                    "LocalAccountCode": f"{local_prefix[company_key]}-{key}",
                    "LocalAccountName": LOCAL_ACCOUNT_NAMES[company_key].get(key, name),
                    "GroupAccountKey": key,
                }
            )
            bridge_rows.append(
                {
                    "LocalAccountKey": local_key,
                    "GroupAccountKey": key,
                    "MappingType": "StatutoryToGroup",
                }
            )
            local_key += 1

    return {
        "DimAccountGroup": pd.DataFrame(group_rows),
        "DimAccountLocal": pd.DataFrame(local_rows),
        "BridgeLocalToGroupAccount": pd.DataFrame(bridge_rows),
    }
