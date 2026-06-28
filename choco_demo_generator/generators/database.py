from __future__ import annotations

from collections.abc import Mapping
from urllib.parse import quote_plus

import pandas as pd
from sqlalchemy import BigInteger, Boolean, Date, Float, Integer, MetaData, NVARCHAR, create_engine, text
from sqlalchemy.engine import Engine


def _quote_identifier(identifier: str) -> str:
    return f"[{identifier.replace(']', ']]')}]"


def _connection_url(config: Mapping[str, object], database: str | None = None) -> str:
    host = str(config["host"])
    port = int(config.get("port", 1433))
    username = quote_plus(str(config["username"]))
    password = quote_plus(str(config["password"]))
    target_database = quote_plus(database or str(config["database"]))
    return f"mssql+pymssql://{username}:{password}@{host}:{port}/{target_database}"


def _engine(config: Mapping[str, object], database: str | None = None) -> Engine:
    return create_engine(_connection_url(config, database), future=True)


def ensure_database(config: Mapping[str, object]) -> None:
    database = str(config["database"])
    master = _engine(config, "master")
    with master.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text(f"IF DB_ID(N'{database}') IS NULL CREATE DATABASE {_quote_identifier(database)}"))


def drop_user_tables(config: Mapping[str, object]) -> None:
    schema = str(config.get("schema", "dbo"))
    engine = _engine(config)
    sql = text(
        """
        DECLARE @sql nvarchar(max) = N'';

        SELECT @sql = @sql + N'DROP TABLE '
            + QUOTENAME(s.name) + N'.' + QUOTENAME(t.name) + N';' + CHAR(13)
        FROM sys.tables AS t
        INNER JOIN sys.schemas AS s ON s.schema_id = t.schema_id
        WHERE s.name = :schema;

        EXEC sp_executesql @sql;
        """
    )
    with engine.begin() as connection:
        connection.execute(sql, {"schema": schema})


def ensure_schema(config: Mapping[str, object]) -> None:
    schema = str(config.get("schema", "dbo"))
    engine = _engine(config)
    with engine.begin() as connection:
        connection.execute(
            text(f"IF SCHEMA_ID(N'{schema}') IS NULL EXEC(N'CREATE SCHEMA {_quote_identifier(schema)}')")
        )


def reset_sql_server(config: Mapping[str, object]) -> None:
    ensure_database(config)
    ensure_schema(config)
    drop_user_tables(config)


def _normalize_for_sql(table: pd.DataFrame) -> pd.DataFrame:
    normalized = table.copy()
    for column in normalized.columns:
        if column == "Date":
            normalized[column] = pd.to_datetime(normalized[column]).dt.date
        elif column.endswith("Key") and pd.api.types.is_float_dtype(normalized[column]):
            normalized[column] = normalized[column].astype("Int64")
    return normalized


def _nvarchar_length(series: pd.Series) -> int:
    lengths = series.dropna().astype(str).str.len()
    if lengths.empty:
        return 255
    max_length = int(lengths.max() or 1)
    if max_length <= 255:
        return 255
    if max_length <= 1000:
        return 1000
    return 4000


def _sql_dtypes(table: pd.DataFrame) -> dict[str, object]:
    dtypes: dict[str, object] = {}
    for column in table.columns:
        series = table[column]
        if column == "Date":
            dtypes[column] = Date()
        elif pd.api.types.is_bool_dtype(series):
            dtypes[column] = Boolean()
        elif pd.api.types.is_integer_dtype(series):
            dtypes[column] = BigInteger() if column.endswith("Key") else Integer()
        elif pd.api.types.is_float_dtype(series):
            dtypes[column] = Float()
        else:
            dtypes[column] = NVARCHAR(length=_nvarchar_length(series))
    return dtypes


def write_sql_server(tables: Mapping[str, pd.DataFrame], config: Mapping[str, object], reset: bool = True) -> None:
    if reset:
        reset_sql_server(config)
    schema = str(config.get("schema", "dbo"))
    engine = _engine(config)
    metadata = MetaData(schema=schema)
    metadata.create_all(engine)

    for name, table in sorted(tables.items()):
        normalized = _normalize_for_sql(table)
        normalized.to_sql(
            name=name,
            con=engine,
            schema=schema,
            if_exists="fail",
            index=False,
            chunksize=1000,
            dtype=_sql_dtypes(normalized),
        )
