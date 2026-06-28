from __future__ import annotations

import pymssql


REVENUE_ACCOUNTS = "4000,4010,4020,4030"
DISCOUNT_ACCOUNT = "4100"
COGS_ACCOUNTS = "5000,5010"
VAT_ACCOUNT = "2100"
RECEIVABLE_ACCOUNTS = "1100,1110"


def main() -> None:
    conn = pymssql.connect(
        server="localhost",
        port=11433,
        user="sa",
        password="ChocoDemo!2026",
        database="ChocoDemo",
    )
    cur = conn.cursor(as_dict=True)
    cur.execute(
        f"""
        with sales as (
            select
                InvoiceNumber,
                sum(NetSalesAmount) as SalesNet,
                sum(GrossSalesAmount) as SalesGross,
                sum(DiscountAmount) as SalesDiscount,
                sum(VATAmount) as SalesVAT,
                sum(COGSAmount) as SalesCOGS,
                count_big(1) as SalesLines
            from dbo.FactSalesInvoice
            group by InvoiceNumber
        ),
        gl as (
            select
                SourceDocumentNumber as InvoiceNumber,
                sum(case when SourceDocumentType = 'SalesInvoice' and GroupAccountKey in ({REVENUE_ACCOUNTS})
                    then CreditAmountLocal - DebitAmountLocal else 0 end) as GLGrossRevenue,
                sum(case when SourceDocumentType = 'SalesInvoice' and GroupAccountKey = {DISCOUNT_ACCOUNT}
                    then DebitAmountLocal - CreditAmountLocal else 0 end) as GLDiscount,
                sum(case when SourceDocumentType = 'SalesInvoice' and GroupAccountKey in ({COGS_ACCOUNTS})
                    then DebitAmountLocal - CreditAmountLocal else 0 end) as GLCOGS,
                sum(case when SourceDocumentType = 'SalesInvoice' and GroupAccountKey = {VAT_ACCOUNT}
                    then CreditAmountLocal - DebitAmountLocal else 0 end) as GLVAT,
                sum(case when SourceDocumentType = 'SalesInvoice' and GroupAccountKey in ({RECEIVABLE_ACCOUNTS})
                    then DebitAmountLocal - CreditAmountLocal else 0 end) as GLReceivable
            from dbo.FactGeneralLedger
            where SourceDocumentNumber like 'INV-%'
            group by SourceDocumentNumber
        )
        select top 20
            s.InvoiceNumber,
            s.SalesNet,
            coalesce(g.GLGrossRevenue, 0) - coalesce(g.GLDiscount, 0) as GLNet,
            s.SalesGross,
            coalesce(g.GLGrossRevenue, 0) as GLGrossRevenue,
            s.SalesDiscount,
            coalesce(g.GLDiscount, 0) as GLDiscount,
            s.SalesVAT,
            coalesce(g.GLVAT, 0) as GLVAT,
            s.SalesCOGS,
            coalesce(g.GLCOGS, 0) as GLCOGS,
            s.SalesNet + s.SalesVAT as SalesReceivable,
            coalesce(g.GLReceivable, 0) as GLReceivable
        from sales as s
        left join gl as g
            on g.InvoiceNumber = s.InvoiceNumber
        where
            abs(s.SalesNet - (coalesce(g.GLGrossRevenue, 0) - coalesce(g.GLDiscount, 0))) > 0.02
            or abs(s.SalesGross - coalesce(g.GLGrossRevenue, 0)) > 0.02
            or abs(s.SalesDiscount - coalesce(g.GLDiscount, 0)) > 0.02
            or abs(s.SalesVAT - coalesce(g.GLVAT, 0)) > 0.02
            or abs(s.SalesCOGS - coalesce(g.GLCOGS, 0)) > 0.02
            or abs((s.SalesNet + s.SalesVAT) - coalesce(g.GLReceivable, 0)) > 0.02
        order by s.InvoiceNumber
        """
    )
    mismatches = cur.fetchall()
    print(f"mismatches_returned={len(mismatches)}")
    for row in mismatches:
        print(row)

    cur.execute("select count_big(1) as SalesRowCount from dbo.FactSalesInvoice")
    print(f"sales_rows={cur.fetchone()['SalesRowCount']}")
    cur.execute("select count_big(distinct InvoiceNumber) as SalesInvoiceCount from dbo.FactSalesInvoice")
    print(f"sales_invoices={cur.fetchone()['SalesInvoiceCount']}")

    cur.execute(
        """
        select count_big(1) as MissingBridgeRows
        from dbo.FactGeneralLedger as gl
        left join dbo.BridgeGLToSalesDocument as bridge
            on bridge.GLTransactionKey = gl.GLTransactionKey
        where gl.SourceDocumentNumber like 'INV-%'
            and bridge.GLTransactionKey is null
        """
    )
    print(f"missing_gl_bridge_rows={cur.fetchone()['MissingBridgeRows']}")

    cur.execute(
        """
        select count_big(1) as OrphanBridgeRows
        from dbo.BridgeGLToSalesDocument as bridge
        left join dbo.FactGeneralLedger as gl
            on gl.GLTransactionKey = bridge.GLTransactionKey
        left join (
            select distinct InvoiceNumber
            from dbo.FactSalesInvoice
        ) as invoice
            on invoice.InvoiceNumber = bridge.SalesInvoiceNumber
        where gl.GLTransactionKey is null
            or invoice.InvoiceNumber is null
        """
    )
    print(f"orphan_bridge_rows={cur.fetchone()['OrphanBridgeRows']}")
    conn.close()


if __name__ == "__main__":
    main()
