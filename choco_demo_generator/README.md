# Choco Power BI Demo Data Generator

This project generates a deterministic synthetic finance and sales model for Choco, a fictional chocolate manufacturer with legal entities in Poland and Germany.

## Install

```powershell
cd choco_demo_generator
python -m pip install -r requirements.txt
```

## Start SQL Server

```powershell
cd ..
docker compose up -d sqlserver
```

The Docker Compose file starts SQL Server Developer Edition on `localhost:11433`.
The generator uses the `ChocoDemo` database and the local demo credentials in `config.yaml`.

## Run

```powershell
python generate.py
```

At startup, `generate.py` creates the target database if needed and drops all existing tables in the configured schema. It then generates, validates, and loads the demo data directly into SQL Server.

## Tables

Dimensions: `DimDate`, `DimCompany`, `DimCountry`, `DimPlant`, `DimCurrency`, `DimProduct`, `DimProductCategory`, `DimCustomer`, `DimSalesChannel`, `DimCostCenter`, `DimAccountLocal`, `DimAccountGroup`, `DimScenario`, `DimLanguage`, `DimTranslation`, `DimFinancialStatementLine`.

`DimAccountGroup` contains a richer 39-account group chart of accounts with `AccountLevel1`, `AccountLevel2`, `AccountLevel3`, `AccountSortOrder`, and `IsPostingAccount` hierarchy fields. The GL generator posts to these detailed ledgers for revenue channels, COGS components, inventory classes, VAT, fixed assets, opex categories, depreciation, interest, and tax.

Facts: `FactSalesInvoice`, `FactGeneralLedger`, `FactFinanceBudget`, `FactExchangeRate`.

Bridges: `BridgeLocalToGroupAccount`, `BridgeAccountToStatementLine`, `BridgeGLToSalesDocument`.

## Business Logic

Each sales invoice creates balanced accounting postings:

- DR Trade Receivables
- CR Sales Revenue
- CR VAT Payable
- DR Cost of Goods Sold
- CR Inventory

Most invoices also receive later customer payment postings, while some remain unpaid to create receivables. The generator also creates purchases, supplier payments, payroll, opex, depreciation, interest, tax, opening balances, and capex.

Local statutory accounts for Poland and Germany map to unified group accounts through `BridgeLocalToGroupAccount`.

## Recommended Power BI Relationships

Create one-to-many relationships from dimensions to facts:

- `DimDate[DateKey]` to `FactSalesInvoice[InvoiceDateKey]`
- `DimDate[DateKey]` to `FactGeneralLedger[PostingDateKey]`
- `DimCompany[CompanyKey]` to all facts
- `DimPlant[PlantKey]` to sales and GL
- `DimCustomer[CustomerKey]` to sales and GL
- `DimProduct[ProductKey]` to sales and GL
- `DimAccountGroup[GroupAccountKey]` to GL and budget
- `DimAccountLocal[LocalAccountKey]` to GL
- `DimCostCenter[CostCenterKey]` to GL and budget
- `DimCurrency[CurrencyKey]` to local currency keys
- `DimFinancialStatementLine[FinancialStatementLineKey]` through `BridgeAccountToStatementLine`

Use `BridgeGLToSalesDocument` when analyzing accounting postings by originating invoice.

## Recommended DAX Measures

```DAX
Net Sales = SUM(FactSalesInvoice[NetSalesAmount])
Net Sales Group = SUM(FactSalesInvoice[NetSalesAmountGroup])
COGS = SUM(FactSalesInvoice[COGSAmount])
Gross Margin = SUM(FactSalesInvoice[MarginAmount])
Gross Margin % = DIVIDE([Gross Margin], [Net Sales])

GL Amount Local = SUM(FactGeneralLedger[AmountLocal])
GL Amount Group = SUM(FactGeneralLedger[AmountGroup])
Debit Local = SUM(FactGeneralLedger[DebitAmountLocal])
Credit Local = SUM(FactGeneralLedger[CreditAmountLocal])

Budget Local = SUM(FactFinanceBudget[BudgetAmountLocal])
Actual vs Budget = [GL Amount Local] - [Budget Local]
Actual vs Budget % = DIVIDE([Actual vs Budget], [Budget Local])

Receivables Balance =
CALCULATE([GL Amount Local], DimAccountGroup[GroupAccountCode] = "1100")

Cash Balance =
CALCULATE([GL Amount Local], DimAccountGroup[GroupAccountCode] = "1000")
```

## Validation

`generators/validation.py` checks balanced accounting documents, sales-to-GL revenue and COGS reconciliation, orphan keys, P&L movements, Balance Sheet cumulative balances, exchange-rate coverage, and translation key coverage.
