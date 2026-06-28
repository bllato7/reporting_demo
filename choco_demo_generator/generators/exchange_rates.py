import numpy as np
import pandas as pd


def generate_exchange_rates(months: list[pd.Timestamp], rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    rate_key = 1
    pln_per_eur = 4.55
    for month in months:
        pln_per_eur = max(4.15, min(4.95, pln_per_eur + float(rng.normal(0, 0.035))))
        month_key = int(month.strftime("%Y%m%d"))
        pairs = [
            ("PLN", "EUR", 1 / pln_per_eur),
            ("EUR", "PLN", pln_per_eur),
            ("EUR", "EUR", 1.0),
            ("PLN", "PLN", 1.0),
        ]
        for from_currency, to_currency, rate in pairs:
            rows.append(
                {
                    "ExchangeRateKey": rate_key,
                    "MonthStartDateKey": month_key,
                    "FromCurrencyCode": from_currency,
                    "ToCurrencyCode": to_currency,
                    "AverageRate": round(rate, 6),
                    "ClosingRate": round(rate * (1 + float(rng.normal(0, 0.004))), 6),
                }
            )
            rate_key += 1
    return pd.DataFrame(rows)


def rate_lookup(exchange_rates: pd.DataFrame) -> dict[tuple[int, str, str], float]:
    return {
        (int(row.MonthStartDateKey), row.FromCurrencyCode, row.ToCurrencyCode): float(row.AverageRate)
        for row in exchange_rates.itertuples()
    }
