from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from generators.account import generate_accounts
from generators.budget import generate_budget
from generators.company import generate_companies
from generators.cost_center import generate_cost_centers
from generators.customer import generate_customers
from generators.database import reset_sql_server, write_sql_server
from generators.date import generate_dates, month_starts
from generators.exchange_rates import generate_exchange_rates, rate_lookup
from generators.financial_statement import generate_financial_statement_lines
from generators.general_ledger import generate_general_ledger
from generators.geography import generate_plants
from generators.product import generate_products
from generators.sales import generate_sales_invoices
from generators.translations import generate_translations
from generators.validation import validate_model


BASE_DIR = Path(__file__).resolve().parent


def load_config() -> dict:
    with (BASE_DIR / "config.yaml").open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def build_tables(config: dict) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(int(config["seed"]))
    months = month_starts(config["start_month"], int(config["months"]))

    tables: dict[str, pd.DataFrame] = {}
    tables["DimDate"] = generate_dates(config["start_month"], int(config["months"]))
    tables.update(generate_companies())
    tables["DimPlant"] = generate_plants()
    tables.update(generate_products(rng))
    tables.update(generate_customers(int(config["seed"]), rng))
    tables["DimCostCenter"] = generate_cost_centers()
    tables.update(generate_accounts())
    tables.update(generate_financial_statement_lines())
    tables["DimTranslation"] = generate_translations(tables["DimFinancialStatementLine"])
    tables["FactExchangeRate"] = generate_exchange_rates(months, rng)

    rates = rate_lookup(tables["FactExchangeRate"])
    tables["FactSalesInvoice"] = generate_sales_invoices(
        months=months,
        customers=tables["DimCustomer"],
        products=tables["DimProduct"],
        companies=tables["DimCompany"],
        plants=tables["DimPlant"],
        exchange_rates=rates,
        config=config,
        rng=rng,
    )
    tables.update(
        generate_general_ledger(
            months=months,
            sales=tables["FactSalesInvoice"],
            companies=tables["DimCompany"],
            plants=tables["DimPlant"],
            local_accounts=tables["DimAccountLocal"],
            cost_centers=tables["DimCostCenter"],
            rates=rates,
            config=config,
            rng=rng,
        )
    )
    tables["FactFinanceBudget"] = generate_budget(months, tables["FactGeneralLedger"], rng)
    return tables


def main() -> None:
    config = load_config()
    sql_config = config["sql_server"]
    reset_sql_server(sql_config)

    tables = build_tables(config)

    errors = validate_model(tables, config)
    if errors:
        details = "\n".join(f"- {error}" for error in errors)
        raise RuntimeError(f"Validation failed:\n{details}")

    write_sql_server(tables, sql_config, reset=False)
    print(f"Loaded {len(tables)} tables into SQL Server database {sql_config['database']}")
    print(f"Sales invoice lines: {len(tables['FactSalesInvoice']):,}")
    print(f"General ledger lines: {len(tables['FactGeneralLedger']):,}")


if __name__ == "__main__":
    main()
