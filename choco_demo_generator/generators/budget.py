import numpy as np
import pandas as pd

from generators.account import PL_ACCOUNT_KEYS


def generate_budget(months: list[pd.Timestamp], gl: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    actual = gl[gl["GroupAccountKey"].isin(PL_ACCOUNT_KEYS)].copy()
    actual["MonthStartDateKey"] = actual["PostingDateKey"].astype(str).str.slice(0, 6).astype(int) * 100 + 1
    grouped = actual.groupby(["MonthStartDateKey", "CompanyKey", "GroupAccountKey", "CostCenterKey", "LocalCurrencyKey"], dropna=False)["AmountLocal"].sum().reset_index()
    rows = []
    key = 1
    for scenario_key, scenario_name, variance in [(2, "Budget", 0.09), (3, "Forecast", 0.045)]:
        for row in grouped.itertuples():
            factor = 1 + float(rng.normal(0, variance))
            rows.append(
                {
                    "FinanceBudgetKey": key,
                    "MonthStartDateKey": int(row.MonthStartDateKey),
                    "CompanyKey": int(row.CompanyKey),
                    "GroupAccountKey": int(row.GroupAccountKey),
                    "CostCenterKey": None if pd.isna(row.CostCenterKey) else int(row.CostCenterKey),
                    "ScenarioKey": scenario_key,
                    "LocalCurrencyKey": int(row.LocalCurrencyKey),
                    "GroupCurrencyKey": 2,
                    "BudgetAmountLocal": round(float(row.AmountLocal) * factor, 2),
                    "ScenarioName": scenario_name,
                }
            )
            key += 1
    return pd.DataFrame(rows)
