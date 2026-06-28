import pandas as pd


def generate_dates(start_month: str, months: int) -> pd.DataFrame:
    start = pd.Timestamp(start_month).to_period("M").to_timestamp()
    end = start + pd.DateOffset(months=months) - pd.DateOffset(days=1)
    dates = pd.date_range(start, end, freq="D")
    rows = []
    for date in dates:
        rows.append(
            {
                "DateKey": int(date.strftime("%Y%m%d")),
                "Date": date.date().isoformat(),
                "Year": date.year,
                "Quarter": f"Q{date.quarter}",
                "MonthNumber": date.month,
                "MonthName": date.strftime("%B"),
                "YearMonth": date.strftime("%Y-%m"),
                "MonthStartDateKey": int(date.replace(day=1).strftime("%Y%m%d")),
                "IsMonthEnd": date.is_month_end,
            }
        )
    return pd.DataFrame(rows)


def month_starts(start_month: str, months: int) -> list[pd.Timestamp]:
    start = pd.Timestamp(start_month).to_period("M").to_timestamp()
    return list(pd.date_range(start, periods=months, freq="MS"))
