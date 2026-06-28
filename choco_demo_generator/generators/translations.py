import calendar
import pandas as pd


LANG = ["en-US", "pl-PL", "de-DE"]


BASE_TRANSLATIONS = {
    "COUNTRY_PL": {"en-US": "Poland", "pl-PL": "Polska", "de-DE": "Polen"},
    "COUNTRY_DE": {"en-US": "Germany", "pl-PL": "Niemcy", "de-DE": "Deutschland"},
    "PRODUCT_CATEGORY_BAR": {"en-US": "Chocolate bars", "pl-PL": "Tabliczki czekolady", "de-DE": "Schokoladentafeln"},
    "PRODUCT_CATEGORY_PRAL": {"en-US": "Pralines", "pl-PL": "Praliny", "de-DE": "Pralinen"},
    "PRODUCT_CATEGORY_COCOA": {"en-US": "Cocoa powder", "pl-PL": "Kakao w proszku", "de-DE": "Kakaopulver"},
    "PRODUCT_CATEGORY_SEAS": {"en-US": "Seasonal products", "pl-PL": "Produkty sezonowe", "de-DE": "Saisonprodukte"},
    "PRODUCT_CATEGORY_PREM": {"en-US": "Premium products", "pl-PL": "Produkty premium", "de-DE": "Premiumprodukte"},
    "CHANNEL_RETAIL": {"en-US": "Retail chains", "pl-PL": "Sieci detaliczne", "de-DE": "Einzelhandelsketten"},
    "CHANNEL_WHOLESALE": {"en-US": "Wholesale distributors", "pl-PL": "Dystrybutorzy hurtowi", "de-DE": "Großhändler"},
    "CHANNEL_ONLINE": {"en-US": "Online customers", "pl-PL": "Klienci online", "de-DE": "Onlinekunden"},
    "CHANNEL_B2B": {"en-US": "B2B customers", "pl-PL": "Klienci B2B", "de-DE": "B2B-Kunden"},
    "SCENARIO_ACTUAL": {"en-US": "Actual", "pl-PL": "Wykonanie", "de-DE": "Ist"},
    "SCENARIO_BUDGET": {"en-US": "Budget", "pl-PL": "Budzet", "de-DE": "Budget"},
    "SCENARIO_FORECAST": {"en-US": "Forecast", "pl-PL": "Prognoza", "de-DE": "Prognose"},
}

FS_TRANSLATIONS = {
    "Revenue": ("Przychody", "Umsatz"),
    "Discounts": ("Rabaty", "Rabatte"),
    "Net Revenue": ("Przychody netto", "Nettoumsatz"),
    "COGS": ("Koszt wlasny sprzedazy", "Wareneinsatz"),
    "Gross Profit": ("Zysk brutto na sprzedazy", "Bruttogewinn"),
    "Sales Expenses": ("Koszty sprzedazy", "Vertriebskosten"),
    "Admin Expenses": ("Koszty zarzadu", "Verwaltungskosten"),
    "Production Overhead": ("Koszty wydzialowe", "Fertigungsgemeinkosten"),
    "EBITDA": ("EBITDA", "EBITDA"),
    "Depreciation": ("Amortyzacja", "Abschreibungen"),
    "EBIT": ("EBIT", "EBIT"),
    "Interest": ("Odsetki", "Zinsen"),
    "Tax": ("Podatek", "Steuern"),
    "Net Profit": ("Zysk netto", "Jahresüberschuss"),
    "Cash": ("Srodki pieniezne", "Liquide Mittel"),
    "Trade Receivables": ("Naleznosci handlowe", "Forderungen aus Lieferungen"),
    "Inventory": ("Zapasy", "Vorräte"),
    "Fixed Assets": ("Srodki trwale", "Anlagevermögen"),
    "Total Assets": ("Aktywa razem", "Bilanzsumme Aktiva"),
    "Trade Payables": ("Zobowiazania handlowe", "Verbindlichkeiten LuL"),
    "VAT Payable": ("VAT nalezny", "Umsatzsteuer"),
    "Loans": ("Kredyty", "Darlehen"),
    "Equity": ("Kapital", "Eigenkapital"),
    "Retained Earnings": ("Zyski zatrzymane", "Gewinnvortrag"),
    "Total Equity and Liabilities": ("Pasywa razem", "Bilanzsumme Passiva"),
    "Change in Receivables": ("Zmiana naleznosci", "Veränderung Forderungen"),
    "Change in Inventory": ("Zmiana zapasow", "Veränderung Vorräte"),
    "Change in Payables": ("Zmiana zobowiazan", "Veränderung Verbindlichkeiten"),
    "Operating Cash Flow": ("Przeplywy operacyjne", "Operativer Cashflow"),
    "Capex": ("Naklady inwestycyjne", "Investitionen"),
    "Financing Cash Flow": ("Przeplywy finansowe", "Finanzierungs-Cashflow"),
    "Net Change in Cash": ("Zmiana netto srodkow pienieznych", "Nettoveränderung liquider Mittel"),
    "Opening Cash": ("Srodki na poczatek okresu", "Anfangsbestand liquide Mittel"),
    "Closing Cash": ("Srodki na koniec okresu", "Endbestand liquide Mittel"),
}


def generate_translations(financial_statement_lines: pd.DataFrame) -> pd.DataFrame:
    translations = dict(BASE_TRANSLATIONS)
    for row in financial_statement_lines.itertuples():
        pl, de = FS_TRANSLATIONS.get(row.LineName, (row.LineName, row.LineName))
        translations[row.TranslationKey] = {"en-US": row.LineName, "pl-PL": pl, "de-DE": de}
    month_pl = ["styczen", "luty", "marzec", "kwiecien", "maj", "czerwiec", "lipiec", "sierpien", "wrzesien", "pazdziernik", "listopad", "grudzien"]
    month_de = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    for index, en in enumerate(calendar.month_name[1:], start=1):
        translations[f"MONTH_{index:02d}"] = {"en-US": en, "pl-PL": month_pl[index - 1], "de-DE": month_de[index - 1]}

    rows = []
    for key, values in sorted(translations.items()):
        for language in LANG:
            rows.append({"TranslationKey": key, "LanguageCode": language, "TranslationText": values[language]})
    return pd.DataFrame(rows)
