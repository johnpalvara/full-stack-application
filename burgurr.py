from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from burger_class import Burger
import openpyxl
from docx import Document
import json
import os

app = Flask(__name__)
CORS(app)

# File paths
burger_file = "burgers.json"
users_file = "users.json"
orders_file = "orders.json"

# Ensure files exist
for file in [burger_file, users_file, orders_file]:
    if not os.path.exists(file):
        with open(file, 'w') as f:
            json.dump([], f)

# Load burgers from file
def load_burgers():
    with open(burger_file, 'r') as f:
        burger_data = json.load(f)
        return [Burger(**b) for b in burger_data]

burgers = load_burgers()

# Save burgers to file
def save_burgers():
    with open(burger_file, 'w') as f:
        json.dump([b.to_dict() for b in burgers], f, indent=2)

# Get burger by ID
def get_burger_by_id(burger_id):
    return next((b for b in burgers if b.id == burger_id), None)

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    with open(users_file, 'r+') as f:
        users = json.load(f)
        if any(u['username'] == data['username'] for u in users):
            return jsonify({"message": "Username already exists"}), 400
        users.append({"username": data['username'], "password": data['password']})
        f.seek(0)
        json.dump(users, f, indent=2)
        f.truncate()
    return jsonify({"message": "Signup successful"})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    with open(users_file, 'r') as f:
        users = json.load(f)
        for user in users:
            if user['username'] == data['username'] and user['password'] == data['password']:
                return jsonify({"message": "Login successful"})
    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/cart', methods=['POST'])
def add_burger():
    global burgers
    data = request.json
    new_id = max([b.id for b in burgers], default=0) + 1
    new_burger = Burger(
        id=new_id,
        name=data.get('name', f"Burger #{new_id}"),
        ingredients=data['ingredients'],
        price=data['price'],
        category=data.get('category', 'veg')
    )
    burgers.append(new_burger)
    save_burgers()
    return jsonify({"message": "Burger added to cart!", "burger": new_burger.to_dict()})

@app.route('/cart', methods=['GET'])
def get_cart():
    return jsonify([b.to_dict() for b in burgers])

@app.route('/cart/clear', methods=['POST'])
def clear_cart():
    global burgers
    burgers = []
    save_burgers()
    return jsonify({"message": "Cart cleared!"})

@app.route('/burger/<int:burger_id>', methods=['GET'])
def get_burger(burger_id):
    burger = get_burger_by_id(burger_id)
    if burger:
        return jsonify(burger.to_dict())
    return jsonify({"message": "Burger not found"}), 404

@app.route('/burger/<int:burger_id>', methods=['DELETE'])
def delete_burger(burger_id):
    global burgers
    burger = get_burger_by_id(burger_id)
    if not burger:
        return jsonify({"message": "Burger not found"}), 404
    burgers = [b for b in burgers if b.id != burger_id]
    save_burgers()
    return jsonify({"message": f"Burger {burger_id} deleted"})

@app.route('/burger/<int:burger_id>', methods=['PUT'])
def update_burger(burger_id):
    global burgers
    data = request.json
    burger = get_burger_by_id(burger_id)
    if not burger:
        return jsonify({"message": "Burger not found"}), 404
    burger.name = data.get('name', burger.name)
    burger.ingredients = data.get('ingredients', burger.ingredients)
    burger.price = data.get('price', burger.price)
    burger.category = data.get('category', burger.category)
    save_burgers()
    return jsonify({"message": f"Burger {burger_id} updated", "burger": burger.to_dict()})

@app.route('/search', methods=['GET'])
def search_burger():
    keyword = request.args.get('name', '').lower()
    result = [b.to_dict() for b in burgers if keyword in b.name.lower()]
    return jsonify(result)

@app.route('/export/excel', methods=['GET'])
def export_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(['ID', 'Name', 'Ingredients', 'Price', 'Category'])

    for b in burgers:
        ws.append([b.id, b.name, ', '.join(b.ingredients), b.price, b.category])

    file_path = "burgers.xlsx"
    wb.save(file_path)
    return send_file(file_path, as_attachment=True)

@app.route('/export/word', methods=['GET'])
def export_word():
    doc = Document()
    doc.add_heading('Burger Menu 🍔', 0)

    for b in burgers:
        doc.add_heading(b.name, level=1)
        doc.add_paragraph(f"ID: {b.id}")
        doc.add_paragraph(f"Category: {b.category}")
        doc.add_paragraph(f"Ingredients: {', '.join(b.ingredients)}")
        doc.add_paragraph(f"Price: ₹{b.price}")
        doc.add_paragraph("----------------------------")

    file_path = "burgers.docx"
    doc.save(file_path)
    return send_file(file_path, as_attachment=True)

@app.route('/order', methods=['POST'])
def place_order():
    data = request.json
    with open(orders_file, 'r+') as f:
        orders = json.load(f)
        orders.append({
            "username": data.get("username", "guest"),
            "items": data.get("items", []),
            "total": data.get("total", 0)
        })
        f.seek(0)
        json.dump(orders, f, indent=2)
        f.truncate()
    return jsonify({"message": "Order placed successfully!"})

if __name__ == "__main__":
    print("✅ Starting Flask server on http://127.0.0.1:5000 ...")
    app.run(debug=True, port=5000)
