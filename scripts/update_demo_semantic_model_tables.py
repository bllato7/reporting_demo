from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml


ROOT = Path(__file__).resolve().parents[1]
GENERATOR_DIR = ROOT / "choco_demo_generator"
sys.path.insert(0, str(GENERATOR_DIR))

from generate import build_tables  # noqa: E402

PROJECT_NAME = sys.argv[1] if len(sys.argv) > 1 else "demo"
TMDL_DIR = ROOT / "reports" / PROJECT_NAME / f"{PROJECT_NAME}.SemanticModel" / "definition"
TABLES_DIR = TMDL_DIR / "tables"

TYPE_OVERRIDES: dict[tuple[str, str], tuple[str, str]] = {
    ("DimDate", "Date"): ("dateTime", "type date"),
    ("FactFinanceBudget", "CostCenterKey"): ("int64", "Int64.Type"),
    ("FactGeneralLedger", "CostCenterKey"): ("int64", "Int64.Type"),
    ("FactGeneralLedger", "CustomerKey"): ("int64", "Int64.Type"),
    ("FactGeneralLedger", "ProductKey"): ("int64", "Int64.Type"),
}

TEXT_HINTS = (
    "Code",
    "Name",
    "Type",
    "Number",
    "Description",
    "City",
    "Function",
    "Language",
    "Translation",
    "Statement",
    "Line",
    "SKU",
    "CurrencyCode",
)

DECIMAL_HINTS = (
    "Amount",
    "Price",
    "Cost",
    "Rate",
    "Margin",
)


def load_config() -> dict:
    with (GENERATOR_DIR / "config.yaml").open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def infer_column_type(table: str, column: str, series: pd.Series) -> tuple[str, str, bool]:
    override = TYPE_OVERRIDES.get((table, column))
    nullable = bool(series.isna().any())
    if override:
        return override[0], override[1], nullable
    if column == "IsMonthEnd" or pd.api.types.is_bool_dtype(series):
        return "boolean", "type logical", nullable
    if any(hint in column for hint in DECIMAL_HINTS):
        return "decimal", "type number", nullable
    if (
        pd.api.types.is_integer_dtype(series)
        or column.endswith("Key")
        or column in {"Year", "MonthNumber", "LineNumber", "InvoiceLineNumber", "Quantity", "SortOrder", "AccountSortOrder"}
    ):
        return "int64", "Int64.Type", nullable
    if any(hint in column for hint in TEXT_HINTS):
        return "string", "type text", True
    return "string", "type text", True


def indent_m_expression(expression: str) -> str:
    return "\n".join(f"\t\t\t\t{line}" for line in expression.splitlines())


def table_tmdl(table: str, frame: pd.DataFrame, sql_config: dict) -> str:
    typed_columns = []
    sample = frame.head(250)
    for ordinal, column in enumerate(frame.columns):
        data_type, m_type, nullable = infer_column_type(table, column, sample[column])
        typed_columns.append((ordinal, column, data_type, m_type, nullable))

    host = str(sql_config["host"])
    port = int(sql_config.get("port", 1433))
    server = f"{host},{port}" if port != 1433 else host
    database = str(sql_config["database"])
    schema = str(sql_config.get("schema", "dbo"))
    transform_pairs = ", ".join(f'{{"{column}", {m_type}}}' for _, column, _, m_type, _ in typed_columns)
    m_expression = "\n".join(
        [
            "let",
            f'    Source = Sql.Database("{server}", "{database}", [CreateNavigationProperties=false]),',
            f'    TableData = Source{{[Schema="{schema}", Item="{table}"]}}[Data],',
            f"    ChangedType = Table.TransformColumnTypes(TableData, {{{transform_pairs}}})",
            "in",
            "    ChangedType",
        ]
    )

    lines = [f"table {table}", ""]
    for _, column, data_type, _, nullable in typed_columns:
        lines.extend(
            [
                f"\tcolumn {column}",
                f"\t\tdataType: {data_type}",
            ]
        )
        if not nullable:
            lines.append("\t\tisNullable: false")
        lines.extend(
            [
                f"\t\tsourceColumn: {column}",
                "",
            ]
        )

    lines.extend(
        [
            f"\tpartition {table} = m",
            "\t\tmode: import",
            "\t\tsource =",
            indent_m_expression(m_expression),
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    config = load_config()
    tables = build_tables(config)
    sql_config = config["sql_server"]

    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table_names = sorted(tables)
    for table in table_names:
        stale_flat_file = TMDL_DIR / f"{table}.tmdl"
        if stale_flat_file.exists():
            stale_flat_file.unlink()
    for table in table_names:
        (TABLES_DIR / f"{table}.tmdl").write_text(table_tmdl(table, tables[table], sql_config), encoding="utf-8")
    print(f"Wrote {len(table_names)} table files to {TABLES_DIR}")


if __name__ == "__main__":
    main()
