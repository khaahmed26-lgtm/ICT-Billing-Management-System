
from database import get_connection, add_customer, add_product
from datetime import datetime


def create_bill(product_name, quantity, price,
                customer_name, phone, discount):

    # Convert values into correct data types
    quantity = int(quantity)
    price = float(price)
    discount = float(discount)

    # Validate input
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if price < 0:
        raise ValueError("Price cannot be negative.")

    if discount < 0 or discount > 100:
        raise ValueError("Discount must be between 0 and 100.")

    if not product_name.strip() or not customer_name.strip():
        raise ValueError("Product and customer names are required.")

    # Calculate bill
    subtotal = quantity * price
    discount_amount = subtotal * discount / 100
    grand_total = subtotal - discount_amount

    # Save customer and product
    customer_id = add_customer(customer_name, phone)
    product_id = add_product(product_name, price)

    # Generate invoice number
    invoice_number = "INV-" + datetime.now().strftime("%Y%m%d%H%M%S")

    invoice_date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    # Save invoice in database
    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO invoices
            (invoice_number, customer_id, total,
             discount, grand_total, invoice_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            invoice_number,
            customer_id,
            subtotal,
            discount_amount,
            grand_total,
            invoice_date
        ))

        invoice_id = cursor.lastrowid

        # Save purchased product details
        conn.execute("""
            INSERT INTO invoice_items
            (invoice_id, product_id, quantity,
             unit_price, subtotal)
            VALUES (?, ?, ?, ?, ?)
        """, (
            invoice_id,
            product_id,
            quantity,
            price,
            subtotal
        ))

    # Return invoice information
    return {
        "invoice_id": invoice_id,
        "invoice_number": invoice_number,
        "customer_name": customer_name,
        "product_name": product_name,
        "quantity": quantity,
        "price": price,
        "subtotal": subtotal,
        "discount_percent": discount,
        "discount_amount": discount_amount,
        "grand_total": grand_total,
        "invoice_date": invoice_date
    }
