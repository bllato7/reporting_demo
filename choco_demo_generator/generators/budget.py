import numpy as np
import pandas as pd

from generators.account import PL_ACCOUNT_KEYS


def _target_attainment(scenario_name: str, rng: np.random.Generator) -> float:
    if scenario_name == "Budget":
        band = rng.choice(["safe", "watch", "tight", "over"], p=[0.48, 0.30, 0.16, 0.06])
        ranges = {
            "safe": (0.45, 0.69),
            "watch": (0.70, 0.89),
            "tight": (0.90, 0.99),
            "over": (1.00, 1.16),
        }
    else:
        band = rng.choice(["safe", "watch", "tight", "over"], p=[0.30, 0.34, 0.24, 0.12])
        ranges = {
            "safe": (0.55, 0.69),
            "watch": (0.70, 0.89),
            "tight": (0.90, 0.99),
            "over": (1.00, 1.10),
        }
    low, high = ranges[band]
    return float(rng.uniform(low, high))


def generate_budget(months: list[pd.Timestamp], gl: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    actual = gl[
        gl["GroupAccountKey"].isin(PL_ACCOUNT_KEYS)
        & (gl["SourceDocumentType"] != "MonthlyClose")
    ].copy()
    actual["MonthStartDateKey"] = actual["PostingDateKey"].astype(str).str.slice(0, 6).astype(int) * 100 + 1
    grouped = actual.groupby(["MonthStartDateKey", "CompanyKey", "GroupAccountKey", "CostCenterKey", "LocalCurrencyKey"], dropna=False)["AmountLocal"].sum().reset_index()
    rows = []
    key = 1
    for scenario_key, scenario_name in [(2, "Budget"), (3, "Forecast")]:
        for row in grouped.itertuples():
            actual_amount = float(row.AmountLocal)
            attainment = _target_attainment(scenario_name, rng)
            budget_amount = actual_amount / attainment if abs(actual_amount) >= 0.01 else 0.0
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
                    "BudgetAmountLocal": round(budget_amount, 2),
                    "ScenarioName": scenario_name,
                }
            )
            key += 1
    return pd.DataFrame(rows)
