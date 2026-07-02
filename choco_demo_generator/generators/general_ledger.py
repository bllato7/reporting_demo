from __future__ import annotations

import numpy as np
import pandas as pd


ACCOUNT = {
    "cash_bank": 1000,
    "cash_petty": 1010,
    "ar_domestic": 1100,
    "ar_export": 1110,
    "inventory_raw": 1200,
    "inventory_finished": 1210,
    "fixed_machinery": 1500,
    "fixed_office": 1510,
    "accum_depr": 1590,
    "ap_domestic": 2000,
    "ap_import": 2010,
    "vat_output": 2100,
    "vat_input": 2110,
    "loans_short": 2300,
    "loans_long": 2310,
    "equity": 3000,
    "retained": 3100,
    "revenue_retail": 4000,
    "revenue_wholesale": 4010,
    "revenue_online": 4020,
    "revenue_b2b": 4030,
    "discounts": 4100,
    "cogs_ingredients": 5000,
    "cogs_packaging": 5010,
    "freight": 5100,
    "marketing": 5110,
    "commissions": 5120,
    "rent": 5200,
    "it": 5210,
    "professional": 5220,
    "factory_payroll": 5300,
    "factory_utilities": 5310,
    "maintenance": 5320,
    "quality": 5330,
    "depr_machinery": 5400,
    "depr_office": 5410,
    "interest": 5500,
    "bank_fees": 5510,
    "tax_current": 5600,
}

REVENUE_BY_CHANNEL = {
    1: ACCOUNT["revenue_retail"],
    2: ACCOUNT["revenue_wholesale"],
    3: ACCOUNT["revenue_online"],
    4: ACCOUNT["revenue_b2b"],
}

PURCHASE_MULTIPLIER_BY_MONTH = {
    "202502": 1.45,  # safety stock build-up before spring promotions
    "202505": 0.55,  # supplier disruption starts to drain inventory
    "202506": 0.35,  # visible inventory drop month
    "202508": 1.85,  # replenishment after the disruption
    "202511": 1.55,  # year-end seasonal stock build
}

INVENTORY_WRITE_DOWN_BY_MONTH = {
    "202506": {1: 42000.0, 2: 52000.0},
}

FINANCED_CAPEX_BY_MONTH = {
    "202503": {1: 155000.0, 2: 115000.0},
    "202509": {1: 90000.0, 2: 70000.0},
}


def _date_key(date: pd.Timestamp) -> int:
    return int(date.strftime("%Y%m%d"))


class LedgerBuilder:
    def __init__(self, local_accounts: pd.DataFrame, cost_centers: pd.DataFrame, rates: dict[tuple[int, str, str], float]):
        self.local_account = {
            (int(row.CompanyKey), int(row.GroupAccountKey)): int(row.LocalAccountKey)
            for row in local_accounts.itertuples()
        }
        self.cost_centers = cost_centers
        self.rates = rates
        self.rows = []
        self.bridge_rows = []
        self.tx_key = 1

    def cost_center(self, company_key: int, function: str) -> int:
        match = self.cost_centers[(self.cost_centers.CompanyKey == company_key) & (self.cost_centers.Function == function)]
        return int(match.iloc[0].CostCenterKey)

    def add_line(
        self,
        doc_no: str,
        line_no: int,
        posting_date: pd.Timestamp,
        document_date: pd.Timestamp,
        company_key: int,
        plant_key: int | None,
        group_account: int,
        cost_center_key: int | None,
        local_currency_key: int,
        local_currency_code: str,
        debit: float,
        credit: float,
        source_type: str,
        source_no: str,
        description: str,
        customer_key: int | None = None,
        product_key: int | None = None,
    ) -> int:
        month_key = int(posting_date.to_period("M").to_timestamp().strftime("%Y%m%d"))
        rate = self.rates[(month_key, local_currency_code, "EUR")]
        amount = round(float(debit) - float(credit), 2)
        tx = self.tx_key
        self.rows.append(
            {
                "GLTransactionKey": tx,
                "AccountingDocumentNumber": doc_no,
                "LineNumber": line_no,
                "PostingDateKey": _date_key(posting_date),
                "DocumentDateKey": _date_key(document_date),
                "CompanyKey": company_key,
                "PlantKey": plant_key,
                "LocalAccountKey": self.local_account[(company_key, group_account)],
                "GroupAccountKey": group_account,
                "CostCenterKey": cost_center_key,
                "CustomerKey": customer_key,
                "ProductKey": product_key,
                "ScenarioKey": 1,
                "LocalCurrencyKey": local_currency_key,
                "GroupCurrencyKey": 2,
                "DebitAmountLocal": round(float(debit), 2),
                "CreditAmountLocal": round(float(credit), 2),
                "AmountLocal": amount,
                "AmountGroup": round(amount * rate, 2),
                "SourceDocumentType": source_type,
                "SourceDocumentNumber": source_no,
                "Description": description,
            }
        )
        self.tx_key += 1
        return tx

    def add_balanced_doc(self, lines: list[dict]) -> list[int]:
        txs = []
        for i, line in enumerate(lines, start=1):
            txs.append(self.add_line(line_no=i, **line))
        return txs


def generate_general_ledger(
    months: list[pd.Timestamp],
    sales: pd.DataFrame,
    companies: pd.DataFrame,
    plants: pd.DataFrame,
    local_accounts: pd.DataFrame,
    cost_centers: pd.DataFrame,
    rates: dict[tuple[int, str, str], float],
    config: dict,
    rng: np.random.Generator,
) -> dict[str, pd.DataFrame]:
    builder = LedgerBuilder(local_accounts, cost_centers, rates)
    currency_code = {1: "PLN", 2: "EUR"}
    currency_key_by_company = companies.set_index("CompanyKey")["LocalCurrencyKey"].to_dict()
    sales_docs = sales.groupby(["InvoiceNumber", "CompanyKey", "PlantKey", "CustomerKey", "SalesChannelKey", "CurrencyKey", "InvoiceDateKey"], as_index=False).agg(
        {"GrossSalesAmount": "sum", "DiscountAmount": "sum", "NetSalesAmount": "sum", "VATAmount": "sum", "COGSAmount": "sum"}
    )

    for inv in sales_docs.itertuples():
        company_key = int(inv.CompanyKey)
        invoice_date = pd.Timestamp(str(int(inv.InvoiceDateKey)))
        local_currency_key = int(inv.CurrencyKey)
        cur = currency_code[local_currency_key]
        receivable = round(float(inv.NetSalesAmount) + float(inv.VATAmount), 2)
        ar_account = ACCOUNT["ar_domestic"]
        revenue_account = REVENUE_BY_CHANNEL[int(inv.SalesChannelKey)]
        cogs_ingredients = round(float(inv.COGSAmount) * 0.84, 2)
        cogs_packaging = round(float(inv.COGSAmount) - cogs_ingredients, 2)
        doc_no = f"GL-{inv.InvoiceNumber}"
        common = dict(
            doc_no=doc_no,
            posting_date=invoice_date,
            document_date=invoice_date,
            company_key=company_key,
            plant_key=int(inv.PlantKey),
            local_currency_key=local_currency_key,
            local_currency_code=cur,
            source_type="SalesInvoice",
            source_no=inv.InvoiceNumber,
            customer_key=int(inv.CustomerKey),
        )
        txs = builder.add_balanced_doc(
            [
                {**common, "group_account": ar_account, "cost_center_key": None, "debit": receivable, "credit": 0, "description": "Trade receivables"},
                {**common, "group_account": ACCOUNT["discounts"], "cost_center_key": builder.cost_center(company_key, "Sales"), "debit": float(inv.DiscountAmount), "credit": 0, "description": "Sales discounts"},
                {**common, "group_account": revenue_account, "cost_center_key": builder.cost_center(company_key, "Sales"), "debit": 0, "credit": float(inv.GrossSalesAmount), "description": "Gross sales revenue"},
                {**common, "group_account": ACCOUNT["vat_output"], "cost_center_key": None, "debit": 0, "credit": float(inv.VATAmount), "description": "Output VAT"},
                {**common, "group_account": ACCOUNT["cogs_ingredients"], "cost_center_key": builder.cost_center(company_key, "Production"), "debit": cogs_ingredients, "credit": 0, "description": "Ingredients cost of goods sold"},
                {**common, "group_account": ACCOUNT["cogs_packaging"], "cost_center_key": builder.cost_center(company_key, "Production"), "debit": cogs_packaging, "credit": 0, "description": "Packaging cost of goods sold"},
                {**common, "group_account": ACCOUNT["inventory_finished"], "cost_center_key": None, "debit": 0, "credit": float(inv.COGSAmount), "description": "Finished goods inventory issue"},
            ]
        )
        for tx in txs:
            builder.bridge_rows.append({"GLTransactionKey": tx, "SalesInvoiceNumber": inv.InvoiceNumber, "LinkType": "InvoicePosting"})
        if rng.random() > float(config["sales"]["unpaid_probability"]):
            payment_date = invoice_date + pd.Timedelta(days=int(rng.choice([14, 30, 45, 60])))
            payment_month_key = int(payment_date.to_period("M").to_timestamp().strftime("%Y%m%d"))
            if (payment_month_key, cur, "EUR") not in rates:
                continue
            txs = builder.add_balanced_doc(
                [
                    {**common, "doc_no": f"PAY-{inv.InvoiceNumber}", "posting_date": payment_date, "document_date": payment_date, "source_type": "CustomerPayment", "group_account": ACCOUNT["cash_bank"], "cost_center_key": None, "debit": receivable, "credit": 0, "description": "Customer payment"},
                    {**common, "doc_no": f"PAY-{inv.InvoiceNumber}", "posting_date": payment_date, "document_date": payment_date, "source_type": "CustomerPayment", "group_account": ar_account, "cost_center_key": None, "debit": 0, "credit": receivable, "description": "Receivable cleared"},
                ]
            )
            for tx in txs:
                builder.bridge_rows.append({"GLTransactionKey": tx, "SalesInvoiceNumber": inv.InvoiceNumber, "LinkType": "Payment"})

    plant_by_company = {key: int(df.iloc[0].PlantKey) for key, df in plants.groupby("CompanyKey")}
    for company_key in [1, 2]:
        cur_key = int(currency_key_by_company[company_key])
        cur = currency_code[cur_key]
        builder.add_balanced_doc(
            [
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 275000, 0, "OpeningBalance", "OPEN", "Opening bank"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["cash_petty"], None, cur_key, cur, 5000, 0, "OpeningBalance", "OPEN", "Opening petty cash"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["inventory_raw"], None, cur_key, cur, 55000, 0, "OpeningBalance", "OPEN", "Opening raw materials"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["inventory_finished"], None, cur_key, cur, 90000, 0, "OpeningBalance", "OPEN", "Opening finished goods"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["fixed_machinery"], None, cur_key, cur, 420000, 0, "OpeningBalance", "OPEN", "Opening production machinery"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["fixed_office"], None, cur_key, cur, 30000, 0, "OpeningBalance", "OPEN", "Opening office equipment"),
                _line("OPEN", months[0], company_key, plant_by_company[company_key], ACCOUNT["equity"], None, cur_key, cur, 0, 875000, "OpeningBalance", "OPEN", "Opening equity"),
            ]
        )
        for month in months:
            month_end = month + pd.offsets.MonthEnd(0)
            month_id = month.strftime("%Y%m")
            suffix = f"{company_key}-{month_id}"
            purchase = round(float(rng.uniform(45000, 95000)) * PURCHASE_MULTIPLIER_BY_MONTH.get(month_id, 1.0), 2)
            payroll = round(float(rng.uniform(55000, 110000)), 2)
            opex_sales = round(float(rng.uniform(12000, 30000)), 2)
            opex_admin = round(float(rng.uniform(14000, 35000)), 2)
            overhead = round(float(rng.uniform(22000, 52000)), 2)
            depreciation = round(float(rng.uniform(9000, 15000)), 2)
            interest = round(float(rng.uniform(2500, 6200)), 2)
            tax = round(float(rng.uniform(6000, 16000)), 2)
            capex = round(float(rng.uniform(0, 45000)) if rng.random() < 0.35 else 0, 2)
            purchase_vat = round(purchase * (0.23 if company_key == 1 else 0.19), 2)
            supplier_liability = round(purchase + purchase_vat, 2)
            sales_freight = round(opex_sales * 0.36, 2)
            sales_marketing = round(opex_sales * 0.44, 2)
            sales_commissions = round(opex_sales - sales_freight - sales_marketing, 2)
            admin_rent = round(opex_admin * 0.42, 2)
            admin_it = round(opex_admin * 0.28, 2)
            admin_professional = round(opex_admin - admin_rent - admin_it, 2)
            factory_utilities = round(overhead * 0.38, 2)
            maintenance = round(overhead * 0.34, 2)
            quality = round(overhead - factory_utilities - maintenance, 2)
            machinery_depr = round(depreciation * 0.82, 2)
            office_depr = round(depreciation - machinery_depr, 2)
            bank_fees = round(interest * 0.08, 2)
            loan_interest = round(interest - bank_fees, 2)
            builder.add_balanced_doc(
                [
                    _line(f"PUR-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["inventory_raw"], None, cur_key, cur, purchase, 0, "PurchaseInvoice", f"PUR-{suffix}", "Raw material and packaging purchase"),
                    _line(f"PUR-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["vat_input"], None, cur_key, cur, purchase_vat, 0, "PurchaseInvoice", f"PUR-{suffix}", "Input VAT"),
                    _line(f"PUR-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["ap_domestic"], None, cur_key, cur, 0, supplier_liability, "PurchaseInvoice", f"PUR-{suffix}", "Trade payable"),
                    _line(f"PAYPUR-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["ap_domestic"], None, cur_key, cur, round(supplier_liability * 0.72, 2), 0, "SupplierPayment", f"PAYPUR-{suffix}", "Supplier payment"),
                    _line(f"PAYPUR-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, round(supplier_liability * 0.72, 2), "SupplierPayment", f"PAYPUR-{suffix}", "Cash paid to suppliers"),
                    _line(f"PAYROLL-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["factory_payroll"], builder.cost_center(company_key, "Production"), cur_key, cur, payroll, 0, "Payroll", f"PAYROLL-{suffix}", "Factory payroll"),
                    _line(f"PAYROLL-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, payroll, "Payroll", f"PAYROLL-{suffix}", "Payroll cash payment"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["freight"], builder.cost_center(company_key, "Sales"), cur_key, cur, sales_freight, 0, "Opex", f"OPEX-{suffix}", "Freight out"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["marketing"], builder.cost_center(company_key, "Sales"), cur_key, cur, sales_marketing, 0, "Opex", f"OPEX-{suffix}", "Marketing campaigns"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["commissions"], builder.cost_center(company_key, "Sales"), cur_key, cur, sales_commissions, 0, "Opex", f"OPEX-{suffix}", "Sales commissions"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["rent"], builder.cost_center(company_key, "Administration"), cur_key, cur, admin_rent, 0, "Opex", f"OPEX-{suffix}", "Office rent"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["it"], builder.cost_center(company_key, "Administration"), cur_key, cur, admin_it, 0, "Opex", f"OPEX-{suffix}", "IT and software"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["professional"], builder.cost_center(company_key, "Administration"), cur_key, cur, admin_professional, 0, "Opex", f"OPEX-{suffix}", "Professional services"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["factory_utilities"], builder.cost_center(company_key, "Production"), cur_key, cur, factory_utilities, 0, "Opex", f"OPEX-{suffix}", "Factory utilities"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["maintenance"], builder.cost_center(company_key, "Production"), cur_key, cur, maintenance, 0, "Opex", f"OPEX-{suffix}", "Maintenance"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["quality"], builder.cost_center(company_key, "Production"), cur_key, cur, quality, 0, "Opex", f"OPEX-{suffix}", "Quality control"),
                    _line(f"OPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, round(opex_sales + opex_admin + overhead, 2), "Opex", f"OPEX-{suffix}", "Operating cash payment"),
                    _line(f"DEP-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["depr_machinery"], builder.cost_center(company_key, "Production"), cur_key, cur, machinery_depr, 0, "Depreciation", f"DEP-{suffix}", "Machinery depreciation"),
                    _line(f"DEP-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["depr_office"], builder.cost_center(company_key, "Administration"), cur_key, cur, office_depr, 0, "Depreciation", f"DEP-{suffix}", "Office equipment depreciation"),
                    _line(f"DEP-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["accum_depr"], None, cur_key, cur, 0, depreciation, "Depreciation", f"DEP-{suffix}", "Accumulated depreciation"),
                    _line(f"INT-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["interest"], None, cur_key, cur, loan_interest, 0, "Interest", f"INT-{suffix}", "Loan interest"),
                    _line(f"INT-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["bank_fees"], None, cur_key, cur, bank_fees, 0, "Interest", f"INT-{suffix}", "Bank fees"),
                    _line(f"INT-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, interest, "Interest", f"INT-{suffix}", "Interest paid"),
                    _line(f"TAX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["tax_current"], None, cur_key, cur, tax, 0, "Tax", f"TAX-{suffix}", "Income tax expense"),
                    _line(f"TAX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, tax, "Tax", f"TAX-{suffix}", "Tax paid"),
                ]
            )
            if capex:
                builder.add_balanced_doc(
                    [
                        _line(f"CAPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["fixed_machinery"], None, cur_key, cur, capex, 0, "Capex", f"CAPEX-{suffix}", "Production equipment investment"),
                        _line(f"CAPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["cash_bank"], None, cur_key, cur, 0, capex, "Capex", f"CAPEX-{suffix}", "Cash paid for capex"),
                    ]
                )
            inventory_write_down = INVENTORY_WRITE_DOWN_BY_MONTH.get(month_id, {}).get(company_key, 0.0)
            if inventory_write_down:
                builder.add_balanced_doc(
                    [
                        _line(f"INVADJ-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["quality"], builder.cost_center(company_key, "Production"), cur_key, cur, inventory_write_down, 0, "InventoryAdjustment", f"INVADJ-{suffix}", "Obsolete seasonal stock write-down"),
                        _line(f"INVADJ-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["inventory_finished"], None, cur_key, cur, 0, inventory_write_down, "InventoryAdjustment", f"INVADJ-{suffix}", "Finished goods inventory write-down"),
                    ]
                )
            financed_capex = FINANCED_CAPEX_BY_MONTH.get(month_id, {}).get(company_key, 0.0)
            if financed_capex:
                builder.add_balanced_doc(
                    [
                        _line(f"LOANCAPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["fixed_machinery"], None, cur_key, cur, financed_capex, 0, "FinancedCapex", f"LOANCAPEX-{suffix}", "New production line financed by bank loan"),
                        _line(f"LOANCAPEX-{suffix}", month_end, company_key, plant_by_company[company_key], ACCOUNT["loans_long"], None, cur_key, cur, 0, financed_capex, "FinancedCapex", f"LOANCAPEX-{suffix}", "Long-term bank loan for production line"),
                    ]
                )
    return {"FactGeneralLedger": pd.DataFrame(builder.rows), "BridgeGLToSalesDocument": pd.DataFrame(builder.bridge_rows)}


def _line(doc_no, date, company_key, plant_key, group_account, cost_center_key, cur_key, cur, debit, credit, source_type, source_no, description):
    return {
        "doc_no": doc_no,
        "posting_date": date,
        "document_date": date,
        "company_key": company_key,
        "plant_key": plant_key,
        "group_account": group_account,
        "cost_center_key": cost_center_key,
        "local_currency_key": cur_key,
        "local_currency_code": cur,
        "debit": debit,
        "credit": credit,
        "source_type": source_type,
        "source_no": source_no,
        "description": description,
    }
