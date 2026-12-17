from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "food_ordering.db"

app = Flask(__name__)
app.secret_key = "classroom-demo-secret-key"  # Change this for real deployments.

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Placed',
            payment_status TEXT NOT NULL DEFAULT 'Pending',
            delivery_partner TEXT NOT NULL DEFAULT 'Not assigned',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            menu_item_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        );
        """)
        count = db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0]
        if count == 0:
            db.executemany("INSERT INTO restaurants(name, location) VALUES (?, ?)", [
                ("Karunya Food Court", "Karunya Campus"),
                ("Spice Garden", "Coimbatore"),
                ("Green Bowl", "Coimbatore")
            ])
            db.executemany(
                "INSERT INTO menu_items(restaurant_id, name, description, price) VALUES (?, ?, ?, ?)",
                [
                    (1, "Veg Sandwich", "Grilled sandwich with fresh vegetables", 70),
                    (1, "Masala Tea", "Hot tea with Indian spices", 20),
                    (2, "Paneer Fried Rice", "Rice tossed with paneer and vegetables", 140),
                    (2, "Veg Noodles", "Stir-fried noodles", 110),
                    (3, "Fruit Bowl", "Seasonal fresh fruits", 90),
                    (3, "Sprout Salad", "Healthy sprouts and vegetables", 80)
                ]
            )

@app.context_processor
def inject_cart_count():
    cart = session.get("cart", {})
    return {"cart_count": sum(int(q) for q in cart.values())}

@app.route("/")
def home():
    with get_db() as db:
        restaurants = db.execute("SELECT * FROM restaurants ORDER BY name").fetchall()
    return render_template("home.html", restaurants=restaurants)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        if not name or not email:
            flash("Enter both name and email.", "error")
        else:
            try:
                with get_db() as db:
                    cur = db.execute("INSERT INTO users(name, email) VALUES (?, ?)", (name, email))
                    session["user_id"] = cur.lastrowid
                    session["user_name"] = name
                flash("Registration successful. You are now signed in.", "success")
                return redirect(url_for("home"))
            except sqlite3.IntegrityError:
                flash("This email is already registered. Please use another email.", "error")
    return render_template("register.html")

@app.route("/restaurants/<int:restaurant_id>")
def restaurant_menu(restaurant_id):
    with get_db() as db:
        restaurant = db.execute("SELECT * FROM restaurants WHERE id=?", (restaurant_id,)).fetchone()
        items = db.execute("SELECT * FROM menu_items WHERE restaurant_id=? ORDER BY name",
                           (restaurant_id,)).fetchall()
    if restaurant is None:
        flash("Restaurant not found.", "error")
        return redirect(url_for("home"))
    return render_template("menu.html", restaurant=restaurant, items=items)

@app.route("/cart/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    with get_db() as db:
        item = db.execute("SELECT id FROM menu_items WHERE id=?", (item_id,)).fetchone()
    if item is None:
        flash("Menu item not found.", "error")
        return redirect(url_for("home"))
    cart = session.get("cart", {})
    cart[str(item_id)] = int(cart.get(str(item_id), 0)) + 1
    session["cart"] = cart
    flash("Item added to cart.", "success")
    return redirect(request.referrer or url_for("home"))

@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    rows, total = [], 0
    if cart:
        ids = [int(x) for x in cart.keys()]
        placeholders = ",".join("?" for _ in ids)
        with get_db() as db:
            items = db.execute(f"SELECT * FROM menu_items WHERE id IN ({placeholders})", ids).fetchall()
        for item in items:
            qty = int(cart[str(item["id"])])
            subtotal = item["price"] * qty
            total += subtotal
            rows.append({"item": item, "quantity": qty, "subtotal": subtotal})
    return render_template("cart.html", rows=rows, total=total)

@app.route("/cart/update", methods=["POST"])
def update_cart():
    cart = session.get("cart", {})
    for item_id in list(cart.keys()):
        try:
            qty = int(request.form.get(item_id, 0))
        except ValueError:
            qty = 0
        if qty <= 0:
            cart.pop(item_id, None)
        else:
            cart[item_id] = min(qty, 20)
    session["cart"] = cart
    flash("Cart updated.", "success")
    return redirect(url_for("view_cart"))

@app.route("/checkout", methods=["POST"])
def checkout():
    if not session.get("user_id"):
        flash("Please register/sign in before placing an order.", "error")
        return redirect(url_for("register"))
    cart = session.get("cart", {})
    if not cart:
        flash("Your cart is empty.", "error")
        return redirect(url_for("view_cart"))
    ids = [int(x) for x in cart.keys()]
    placeholders = ",".join("?" for _ in ids)
    with get_db() as db:
        items = db.execute(f"SELECT * FROM menu_items WHERE id IN ({placeholders})", ids).fetchall()
        item_map = {str(item["id"]): item for item in items}
        total = sum(item_map[item_id]["price"] * int(qty)
                    for item_id, qty in cart.items() if item_id in item_map)
        cur = db.execute(
            "INSERT INTO orders(user_id,total,status,payment_status,delivery_partner,created_at) VALUES(?,?,?,?,?,?)",
            (session["user_id"], total, "Placed", "Pending", "Not assigned",
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        order_id = cur.lastrowid
        for item_id, qty in cart.items():
            item = item_map.get(item_id)
            if item:
                db.execute(
                    "INSERT INTO order_items(order_id,menu_item_id,item_name,quantity,unit_price) VALUES(?,?,?,?,?)",
                    (order_id, item["id"], item["name"], int(qty), item["price"])
                )
    session["cart"] = {}
    flash(f"Order #{order_id} placed successfully. Payment is simulated for this classroom activity.", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/orders")
def orders():
    if not session.get("user_id"):
        flash("Register first to view your orders.", "error")
        return redirect(url_for("register"))
    with get_db() as db:
        records = db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
                             (session["user_id"],)).fetchall()
    return render_template("orders.html", orders=records)

@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    with get_db() as db:
        order = db.execute(
            "SELECT orders.*, users.name AS customer FROM orders JOIN users ON users.id=orders.user_id WHERE orders.id=?",
            (order_id,)
        ).fetchone()
        items = db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
    if order is None or (session.get("user_id") != order["user_id"]):
        flash("Order not found or you do not have permission to view it.", "error")
        return redirect(url_for("orders"))
    return render_template("order_detail.html", order=order, items=items)

@app.route("/orders/<int:order_id>/pay", methods=["POST"])
def pay_order(order_id):
    if not session.get("user_id"):
        return redirect(url_for("register"))
    with get_db() as db:
        order = db.execute("SELECT * FROM orders WHERE id=? AND user_id=?",
                           (order_id, session["user_id"])).fetchone()
        if order is None:
            flash("Order not found.", "error")
            return redirect(url_for("orders"))
        db.execute("UPDATE orders SET payment_status='Paid (Demo)' WHERE id=?", (order_id,))
    flash("Demo payment marked as successful. No real money was charged.", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/orders/<int:order_id>/track", methods=["POST"])
def update_tracking(order_id):
    if not session.get("user_id"):
        return redirect(url_for("register"))
    status = request.form.get("status", "Placed")
    allowed = ["Placed", "Preparing", "Out for delivery", "Delivered"]
    if status not in allowed:
        status = "Placed"
    with get_db() as db:
        db.execute("UPDATE orders SET status=?, delivery_partner=? WHERE id=? AND user_id=?",
                   (status, "Demo Partner" if status in ["Out for delivery", "Delivered"] else "Not assigned",
                    order_id, session["user_id"]))
    flash("Order tracking status updated (classroom simulation).", "success")
    return redirect(url_for("order_detail", order_id=order_id))

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))

init_db()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", debug=False, port=port)