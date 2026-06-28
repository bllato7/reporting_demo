import pandas as pd


def generate_companies() -> dict[str, pd.DataFrame]:
    currencies = pd.DataFrame(
        [
            {"CurrencyKey": 1, "CurrencyCode": "PLN", "CurrencyName": "Polish zloty"},
            {"CurrencyKey": 2, "CurrencyCode": "EUR", "CurrencyName": "Euro"},
        ]
    )
    countries = pd.DataFrame(
        [
            {"CountryKey": 1, "CountryCode": "PL", "CountryName": "Poland", "TranslationKey": "COUNTRY_PL"},
            {"CountryKey": 2, "CountryCode": "DE", "CountryName": "Germany", "TranslationKey": "COUNTRY_DE"},
        ]
    )
    companies = pd.DataFrame(
        [
            {
                "CompanyKey": 1,
                "CompanyCode": "CHPL",
                "CompanyName": "Choco Sp. z o.o.",
                "CountryKey": 1,
                "LocalCurrencyKey": 1,
            },
            {
                "CompanyKey": 2,
                "CompanyCode": "CHDE",
                "CompanyName": "Choco GmbH",
                "CountryKey": 2,
                "LocalCurrencyKey": 2,
            },
        ]
    )
    scenarios = pd.DataFrame(
        [
            {"ScenarioKey": 1, "ScenarioCode": "ACTUAL", "ScenarioName": "Actual", "TranslationKey": "SCENARIO_ACTUAL"},
            {"ScenarioKey": 2, "ScenarioCode": "BUDGET", "ScenarioName": "Budget", "TranslationKey": "SCENARIO_BUDGET"},
            {"ScenarioKey": 3, "ScenarioCode": "FORECAST", "ScenarioName": "Forecast", "TranslationKey": "SCENARIO_FORECAST"},
        ]
    )
    languages = pd.DataFrame(
        [
            {"LanguageKey": 1, "LanguageCode": "en-US", "LanguageName": "English (United States)"},
            {"LanguageKey": 2, "LanguageCode": "pl-PL", "LanguageName": "Polski"},
            {"LanguageKey": 3, "LanguageCode": "de-DE", "LanguageName": "Deutsch"},
        ]
    )
    return {
        "DimCurrency": currencies,
        "DimCountry": countries,
        "DimCompany": companies,
        "DimScenario": scenarios,
        "DimLanguage": languages,
    }
