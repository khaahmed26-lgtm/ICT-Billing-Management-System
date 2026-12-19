
from flask import Flask, render_template, request, redirect, url_for, session, flash
from pathlib import Path

from database import (
    initialize_database,
    save_company,
    get_customers,
    get_products,
    add_customer,
    add_product
)

from billing import create_bill
from invoice import get_invoice


# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
TEMPLATES_DIR = FRONTEND_DIR / "templates"

# Flask application
app = Flask(
    __name__,
  template_folder=str(TEMPLATES_DIR),
    static_folder=str(FRONTEND_DIR / "static")
)
   
app.secret_key = "billing_project_secret_key_2026"
print("APP FILE:", Path(__file__).resolve())
print("BASE DIR:", BASE_DIR)
print("TEMPLATES DIR:", TEMPLATES_DIR)
print("TEMPLATES EXISTS:", TEMPLATES_DIR.exists())
print("INDEX EXISTS:", (TEMPLATES_DIR / "index.html").exists())
print("FLASK SEARCH PATH:", app.jinja_loader.searchpath)


# Initialize database
initialize_database()


# Home page
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":
        user_name = request.form.get("user_name", "").strip()
        company_name = request.form.get("company_name", "").strip()

        if not user_name or not company_name:
            flash("Please enter your name and company name.")
            return redirect(url_for("home"))

        save_company(user_name, company_name)

        session["user_name"] = user_name
        session["company_name"] = company_name

        return redirect(url_for("billing_page"))

    return render_template("index.html")


# Billing page
@app.route("/billing")
def billing_page():
    return render_template("billing.html")


# Generate invoice
@app.route("/generate-invoice", methods=["POST"])
def generate_invoice():

    try:
        product_name = request.form.get("product_name", "").strip()
        quantity = request.form.get("quantity", "")
        price = request.form.get("price", "")
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        discount = request.form.get("discount", "0")

        invoice_data = create_bill(
            product_name,
            quantity,
            price,
            customer_name,
            phone,
            discount
        )

        session["last_invoice_id"] = invoice_data["invoice_id"]

        return redirect(
            url_for(
                "show_invoice",
                invoice_id=invoice_data["invoice_id"]
            )
        )

    except (ValueError, TypeError):
        flash("Invalid billing information. Please check your entries.")
        return redirect(url_for("billing_page"))

    except Exception as error:
        print("Billing Error:", error)
        flash("Something went wrong while generating the invoice.")
        return redirect(url_for("billing_page"))


# Display latest invoice
@app.route("/invoice")
def invoice_page():

    invoice_id = session.get("last_invoice_id")

    if not invoice_id:
        flash("Please generate an invoice first.")
        return redirect(url_for("billing_page"))

    return redirect(
        url_for("show_invoice", invoice_id=invoice_id)
    )


# Display invoice by ID
@app.route("/invoice/<int:invoice_id>")
def show_invoice(invoice_id):

    invoice_data = get_invoice(invoice_id)

    if invoice_data is None:
        return "Invoice not found!", 404

    return render_template(
        "invoice.html",
        invoice=invoice_data["invoice"],
        items=invoice_data["items"],
        company_name=session.get("company_name", "My Company")
    )


# Products page
@app.route("/products")
def products_page():

    products = get_products()

    return render_template(
        "products.html",
        products=products
    )


# Add new product
@app.route("/add-product", methods=["POST"])
def add_product_route():

    try:
        product_name = request.form.get("product_name", "").strip()
        price = request.form.get("price", "")

        if not product_name:
            flash("Please enter product name.")
            return redirect(url_for("products_page"))

        price = float(price)

        if price < 0:
            flash("Price cannot be negative.")
            return redirect(url_for("products_page"))

        add_product(product_name, price)

        flash("Product added successfully!")

    except (ValueError, TypeError):
        flash("Please enter a valid product price.")

    except Exception as error:
        print("Product Error:", error)
        flash("Something went wrong while adding the product.")

    return redirect(url_for("products_page"))


# Customers page
@app.route("/customers")
def customers_page():

    customers = get_customers()

    return render_template(
        "customers.html",
        customers=customers
    )


# Add new customer
@app.route("/add-customer", methods=["POST"])
def add_customer_route():

    try:
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()

        if not customer_name:
            flash("Please enter customer name.")
            return redirect(url_for("customers_page"))

        add_customer(customer_name, phone)

        flash("Customer saved successfully!")

    except Exception as error:
        print("Customer Error:", error)
        flash("Something went wrong while saving the customer.")

    return redirect(url_for("customers_page"))


# Run application
if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
