import pandas as pd


def generate_cost_centers() -> pd.DataFrame:
    rows = []
    key = 1
    for company_key, prefix in [(1, "PL"), (2, "DE")]:
        for code, name, function in [
            ("PROD", "Production", "Production"),
            ("SALES", "Sales", "Sales"),
            ("ADMIN", "Administration", "Administration"),
            ("FIN", "Finance", "Administration"),
            ("LOG", "Logistics", "Sales"),
        ]:
            rows.append(
                {
                    "CostCenterKey": key,
                    "CostCenterCode": f"{prefix}-{code}",
                    "CostCenterName": name,
                    "Function": function,
                    "CompanyKey": company_key,
                }
            )
            key += 1
    return pd.DataFrame(rows)
