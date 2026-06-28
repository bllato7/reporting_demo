from __future__ import annotations

import numpy as np
import pandas as pd


def _date_key(date: pd.Timestamp) -> int:
    return int(date.strftime("%Y%m%d"))


def generate_sales_invoices(
    months: list[pd.Timestamp],
    customers: pd.DataFrame,
    products: pd.DataFrame,
    companies: pd.DataFrame,
    plants: pd.DataFrame,
    exchange_rates: dict[tuple[int, str, str], float],
    config: dict,
    rng: np.random.Generator,
) -> pd.DataFrame:
    company_by_country = {1: 1, 2: 2}
    currency_by_company = companies.set_index("CompanyKey")["LocalCurrencyKey"].to_dict()
    currency_code_by_key = {1: "PLN", 2: "EUR"}
    plants_by_company = {key: list(df.PlantKey) for key, df in plants.groupby("CompanyKey")}
    product_records = products.to_dict("records")
    rows = []
    invoice_key = 1
    invoice_seq = 100000
    probability = float(config["sales"]["invoice_probability_per_customer_month"])
    vat_by_country = config["sales"]["vat_rates"]

    for month in months:
        month_key = _date_key(month)
        month_end = month + pd.offsets.MonthEnd(0)
        for customer in customers.itertuples():
            if rng.random() > probability:
                continue
            company_key = company_by_country[int(customer.CountryKey)]
            country_code = "PL" if company_key == 1 else "DE"
            currency_key = int(currency_by_company[company_key])
            currency_code = currency_code_by_key[currency_key]
            invoice_date = month + pd.Timedelta(days=int(rng.integers(0, month_end.day)))
            line_count = int(rng.choice([1, 2, 3, 4], p=[0.38, 0.34, 0.2, 0.08]))
            invoice_number = f"INV-{invoice_seq}"
            invoice_seq += 1
            selected = rng.choice(product_records, size=line_count, replace=False)
            sampled_line_plants = [int(rng.choice(plants_by_company[company_key])) for _ in range(line_count)]
            invoice_plant_key = sampled_line_plants[0]
            for line_number, product in enumerate(selected, start=1):
                channel_factor = {1: 1.0, 2: 1.8, 3: 0.45, 4: 1.25}[int(customer.SalesChannelKey)]
                quantity = int(max(5, rng.lognormal(mean=4.4, sigma=0.55) * channel_factor))
                unit_price = round(float(product["ListPrice"]) * float(rng.uniform(0.92, 1.08)), 2)
                gross = round(quantity * unit_price, 2)
                discount_rate = float(rng.choice([0, 0.03, 0.05, 0.08, 0.12], p=[0.24, 0.25, 0.28, 0.18, 0.05]))
                discount = round(gross * discount_rate, 2)
                net = round(gross - discount, 2)
                vat = round(net * float(vat_by_country[country_code]), 2)
                cogs = round(quantity * float(product["StandardCost"]) * float(rng.uniform(0.96, 1.05)), 2)
                margin = round(net - cogs, 2)
                rate = exchange_rates[(month_key, currency_code, "EUR")]
                rows.append(
                    {
                        "SalesInvoiceKey": invoice_key,
                        "InvoiceNumber": invoice_number,
                        "InvoiceLineNumber": line_number,
                        "InvoiceDateKey": _date_key(invoice_date),
                        "CompanyKey": company_key,
                        "PlantKey": invoice_plant_key,
                        "CustomerKey": int(customer.CustomerKey),
                        "ProductKey": int(product["ProductKey"]),
                        "SalesChannelKey": int(customer.SalesChannelKey),
                        "CurrencyKey": currency_key,
                        "Quantity": quantity,
                        "UnitPrice": unit_price,
                        "GrossSalesAmount": gross,
                        "DiscountAmount": discount,
                        "NetSalesAmount": net,
                        "VATAmount": vat,
                        "COGSAmount": cogs,
                        "MarginAmount": margin,
                        "NetSalesAmountGroup": round(net * rate, 2),
                        "MarginAmountGroup": round(margin * rate, 2),
                    }
                )
                invoice_key += 1
    return pd.DataFrame(rows)
