
from database import get_connection


def get_invoice(invoice_id):

    with get_connection() as conn:

        invoice = conn.execute("""
            SELECT
                invoices.*,
                customers.customer_name,
                customers.phone
            FROM invoices
            LEFT JOIN customers
            ON invoices.customer_id = customers.id
            WHERE invoices.id = ?
        """, (invoice_id,)).fetchone()

        if invoice is None:
            return None

        items = conn.execute("""
            SELECT
                products.product_name,
                invoice_items.quantity,
                invoice_items.unit_price,
                invoice_items.subtotal
            FROM invoice_items
            LEFT JOIN products
            ON invoice_items.product_id = products.id
            WHERE invoice_items.invoice_id = ?
        """, (invoice_id,)).fetchall()

        return {
            "invoice": dict(invoice),
            "items": [dict(item) for item in items]
        }
