from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import io
import pandas as pd
from docx import Document
import os
import json

app = Flask(__name__)
CORS(app)

# ----------------------
# In-Memory Data Stores
# ----------------------

users = {}         # username -> password
cart = []          # List of burger orders (cart)
burgers = []       # Will be loaded from burgers.json on startup

BURGER_FILE = 'burgers.json'

# ----------------------
# Helper Functions
# ----------------------

def load_burgers():
    global burgers
    if os.path.exists(BURGER_FILE):
        with open(BURGER_FILE, 'r') as f:
            burgers.clear()
            burgers.extend(json.load(f))

def save_burgers():
    with open(BURGER_FILE, 'w') as f:
        json.dump(burgers, f, indent=2)

# Load burgers at startup
load_burgers()

# ----------------------
# Auth Routes
# ----------------------

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'success': False, 'message': 'Username and password required'}), 400

    if username in users:
        return jsonify({'success': False, 'message': 'User already exists'}), 409

    users[username] = password
    return jsonify({'success': True, 'message': 'Signup successful'})


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if users.get(username) == password:
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

# ----------------------
# Cart Routes
# ----------------------

@app.route('/cart', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    if not data or 'name' not in data or 'ingredients' not in data or 'price' not in data:
        return jsonify({'success': False, 'message': 'Invalid burger data'}), 400

    cart.append(data)
    return jsonify({'success': True, 'message': 'Burger added to cart!'})


@app.route('/cart', methods=['GET'])
def get_cart():
    return jsonify(cart)


@app.route('/cart/clear', methods=['POST'])
def clear_cart():
    cart.clear()
    return jsonify({'success': True, 'message': 'Cart cleared'})

# ----------------------
# Burger Management Routes (for manage_burger.html)
# ----------------------

@app.route('/burgers', methods=['GET'])
def get_burgers():
    return jsonify(burgers)


@app.route('/burgers', methods=['POST'])
def add_burger():
    data = request.get_json()
    if not data or 'name' not in data or 'ingredients' not in data or 'price' not in data:
        return jsonify({'success': False, 'message': 'Invalid burger data'}), 400

    burgers.append(data)
    save_burgers()
    return jsonify({'success': True, 'message': 'Burger added successfully!'})


@app.route('/burgers/<int:index>', methods=['PUT'])
def update_burger(index):
    if index >= len(burgers):
        return jsonify({'success': False, 'message': 'Burger not found'}), 404

    data = request.get_json()
    burgers[index] = data
    save_burgers()
    return jsonify({'success': True, 'message': 'Burger updated'})


@app.route('/burgers/<int:index>', methods=['DELETE'])
def delete_burger(index):
    if index >= len(burgers):
        return jsonify({'success': False, 'message': 'Burger not found'}), 404

    del burgers[index]
    save_burgers()
    return jsonify({'success': True, 'message': 'Burger deleted'})

# ----------------------
# Export Routes
# ----------------------

@app.route('/export/excel', methods=['GET'])
def export_excel():
    load_burgers()  # always load latest data from file
    if not burgers:
        return jsonify({'success': False, 'message': 'No burgers to export'}), 400

    df = pd.DataFrame(burgers)
    output = io.BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     download_name='burgers.xlsx', as_attachment=True)

@app.route('/export/word', methods=['GET'])
def export_word():
    load_burgers()  # always load latest data from file
    if not burgers:
        return jsonify({'success': False, 'message': 'No burgers to export'}), 400

    doc = Document()
    doc.add_heading("Burger List", level=1)

    for burger in burgers:
        doc.add_paragraph(f"🍔 {burger['name']} - ₹{burger['price']}")
        doc.add_paragraph(f"Ingredients: {', '.join(burger['ingredients'])}")
        doc.add_paragraph("")

    output = io.BytesIO()
    doc.save(output)
    output.seek(0)
    return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                     download_name='burgers.docx', as_attachment=True)

# ----------------------
# Home Route
# ----------------------

@app.route('/')
def home():
    return "🔥 Brrrgrrr Flask server is running!"

# ----------------------
# Run App
# ----------------------

if __name__ == '__main__':
    app.run(debug=True)