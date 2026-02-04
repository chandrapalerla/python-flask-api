from flask import Flask, request,render_template,url_for,redirect
import sqlite3

app = Flask(__name__)
DATABASE_NAME = 'store.db'

def init_db():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def get_items():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return items

@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == 'POST':
        name = request.form.get('name')
        price = request.form.get('price')
        quantity = request.form.get('quantity')

        conn = get_db_connection()
        conn.execute('INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)',
                     (name, price, quantity))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    return render_template("add_item.html")

@app.route("/buy/<int:item_id>")
def buy_item(item_id):
    conn = get_db_connection()
    item = conn.execute(
        "SELECT quantity FROM items WHERE id = ?", (item_id,)
    ).fetchone()

    if item and item["quantity"] > 0:
        conn.execute(
            "UPDATE items SET quantity = quantity - 1 WHERE id = ?",
            (item_id,)
        )
        conn.commit()

    conn.close()
    return redirect(url_for("index"))

@app.route("/update/<int:item_id>", methods=["GET", "POST"])
def update_item(item_id):
    conn = get_db_connection()
    item = conn.execute(
        "SELECT * FROM items WHERE id = ?", (item_id,)
    ).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        quantity = request.form["quantity"]

        conn.execute("""
            UPDATE items
            SET name = ?, price = ?, quantity = ?
            WHERE id = ?
        """, (name, price, quantity, item_id))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    conn.close()
    return render_template("update_item.html", item=item)

@app.route("/delete/<int:item_id>")
def delete_item(item_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)