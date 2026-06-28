from __future__ import annotations

import sys

import pymssql


INVOICE = sys.argv[1] if len(sys.argv) > 1 else "INV-101023"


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
        """
        select
            InvoiceNumber,
            count_big(1) as Lines,
            sum(NetSalesAmount) as Net,
            sum(GrossSalesAmount) as Gross,
            sum(DiscountAmount) as Discount,
            sum(VATAmount) as VAT,
            sum(COGSAmount) as COGS
        from dbo.FactSalesInvoice
        where InvoiceNumber = %s
        group by InvoiceNumber
        """,
        (INVOICE,),
    )
    print("SALES")
    for row in cur.fetchall():
        print(row)

    cur.execute(
        """
        select
            SalesInvoiceKey,
            InvoiceNumber,
            InvoiceLineNumber,
            InvoiceDateKey,
            CompanyKey,
            PlantKey,
            CustomerKey,
            ProductKey,
            CurrencyKey,
            NetSalesAmount,
            GrossSalesAmount,
            DiscountAmount,
            VATAmount,
            COGSAmount
        from dbo.FactSalesInvoice
        where InvoiceNumber = %s
        order by SalesInvoiceKey
        """,
        (INVOICE,),
    )
    print("SALES_ROWS")
    for row in cur.fetchall():
        print(row)

    cur.execute(
        """
        select
            SourceDocumentType,
            SourceDocumentNumber,
            AccountingDocumentNumber,
            count_big(1) as Lines,
            sum(DebitAmountLocal) as Debit,
            sum(CreditAmountLocal) as Credit,
            sum(AmountLocal) as AmountLocal,
            sum(AmountGroup) as AmountGroup
        from dbo.FactGeneralLedger
        where SourceDocumentNumber = %s
        group by SourceDocumentType, SourceDocumentNumber, AccountingDocumentNumber
        order by AccountingDocumentNumber
        """,
        (INVOICE,),
    )
    print("GL_BY_DOC")
    for row in cur.fetchall():
        print(row)

    cur.execute(
        """
        select
            GLTransactionKey,
            AccountingDocumentNumber,
            LineNumber,
            PostingDateKey,
            CompanyKey,
            PlantKey,
            CustomerKey,
            GroupAccountKey,
            DebitAmountLocal,
            CreditAmountLocal,
            AmountLocal,
            SourceDocumentType,
            SourceDocumentNumber,
            Description
        from dbo.FactGeneralLedger
        where SourceDocumentNumber = %s
        order by AccountingDocumentNumber, GLTransactionKey
        """,
        (INVOICE,),
    )
    print("GL_ROWS")
    for row in cur.fetchall():
        print(row)

    cur.execute(
        """
        select
            g.GroupAccountKey,
            a.GroupAccountName,
            sum(g.DebitAmountLocal) as Debit,
            sum(g.CreditAmountLocal) as Credit,
            sum(g.AmountLocal) as AmountLocal
        from dbo.FactGeneralLedger as g
        join dbo.DimAccountGroup as a
            on a.GroupAccountKey = g.GroupAccountKey
        where g.SourceDocumentNumber = %s
        group by g.GroupAccountKey, a.GroupAccountName
        order by g.GroupAccountKey
        """,
        (INVOICE,),
    )
    print("GL_BY_ACCOUNT")
    for row in cur.fetchall():
        print(row)

    conn.close()


if __name__ == "__main__":
    main()
