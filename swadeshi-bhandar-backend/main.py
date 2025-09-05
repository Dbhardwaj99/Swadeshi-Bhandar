from flask import Flask, request, jsonify
import psycopg2
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --- Database Connection ---
def get_db_connection():
    return psycopg2.connect(
        dbname=os.getenv("dbname"),
        user=os.getenv("user"),
        password=os.getenv("password"),
        host=os.getenv("host"),
        port=int(os.getenv("port"))
    )

# --- User Login ---
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, role FROM core_user WHERE username=%s AND password=%s", (data["username"], data["password"]))
    user = cur.fetchone()
    cur.close()
    conn.close()
    if user:
        return jsonify({"message": "Login successful", "id": user[0], "role": user[1]})
    return jsonify({"error": "Invalid credentials"}), 401

# --- Admin: Create or Update User ---
@app.route("/admin/set_user", methods=["POST"])
def set_user():
    data = request.json
    conn = get_db_connection()
    cur = conn.cursor()

    existing = cur.fetchone()

    if existing is not None:
        cur.execute("UPDATE core_user SET username=%s, password=%s WHERE role=%s",
                    (data["username"], data["password"], data["role"]))
        msg = "User updated"
    else:
        cur.execute("INSERT INTO core_user (username, password, role) VALUES (%s, %s, %s)",
                    (data["username"], data["password"], data["role"]))
        msg = "User created"

    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": msg})

# --- Vendor: Add Product ---
@app.route("/vendor/add_product", methods=["POST"])
def add_product():
    data = request.json
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO products (name, price, unit, stock) VALUES (%s, %s, %s, %s)",
        (data["name"], data["price"], data["unit"], data.get("stock", 0))
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Product added"})

# --- Vendor: Update Product ---
@app.route("/vendor/update_product/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.json
    conn = get_db_connection()
    cur = conn.cursor()

    fields = []
    values = []
    for key, value in data.items():
        fields.append(f"{key}=%s")
        values.append(value)
    values.append(product_id)

    query = f"UPDATE products SET {', '.join(fields)} WHERE id=%s"
    cur.execute(query, tuple(values))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Product updated"})

# --- Vendor: Remove Product ---
@app.route("/vendor/remove_product/<int:product_id>", methods=["DELETE"])
def remove_product(product_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id=%s", (product_id,))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Product removed"})

# --- Vendor: Link Products ---
@app.route("/vendor/link_products", methods=["POST"])
def link_products():
    data = request.json
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO product_links (product_id, linked_product_id) VALUES (%s, %s)",
        (data["product_id"], data["linked_product_id"])
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Products linked"})

# --- Vendor: Get All Products ---
@app.route("/vendor/products", methods=["GET"])
def get_products():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, price, unit, stock FROM products ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    products = [
        {"id": r[0], "name": r[1], "price": float(r[2]), "unit": r[3], "stock": r[4]}
        for r in rows
    ]
    return jsonify(products)

# --- Util: Setup Database ---
@app.route("/util/setup_database", methods=["POST"])
def setup_database():
    conn = get_db_connection()
    cur = conn.cursor()

    # Drop existing tables
    cur.execute("DROP TABLE IF EXISTS product_links, products, core_user CASCADE;")

    # Create tables
    cur.execute("""
        CREATE TABLE core_user (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT CHECK (role IN ('vendor', 'customer', 'admin')) NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    cur.execute("""
        CREATE TABLE products (
            id BIGSERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            price NUMERIC(10, 2) NOT NULL,
            unit TEXT CHECK (unit IN ('item', 'kg', 'gm', 'litre', 'ml', 'packet', 'loose')) NOT NULL,
            stock INT NOT NULL DEFAULT 0,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    cur.execute("""
        CREATE TABLE product_links (
            id BIGSERIAL PRIMARY KEY,
            product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
            linked_product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
            UNIQUE (product_id, linked_product_id)
        );
    """)

    # Add admin and vendor users
    cur.execute("INSERT INTO core_user (username, password, role) VALUES (%s, %s, %s), (%s, %s, %s)",
                ("admin", "adminpass", "admin", "vendor", "vendorpass", "vendor"))

    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"message": "Database setup complete. Tables dropped, created, and admin/vendor users added."})


if __name__ == "__main__":
    app.run(debug=True, port=59993)
