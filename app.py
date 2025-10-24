from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
import os
from dotenv import load_dotenv
import json
from datetime import datetime, timedelta
import hashlib
import secrets
import random

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')
CORS(app)

# MongoDB Atlas connection
MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb+srv://parvathanenimadhu:123madhu@cluster0.yaaw6.mongodb.net/codeinnovators?retryWrites=true&w=majority')
client = MongoClient(MONGODB_URI)
db = client.codeinnovators

# Collections
products_collection = db.products
cart_collection = db.cart
orders_collection = db.orders
users_collection = db.users

# Helper functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token():
    return secrets.token_urlsafe(32)

def verify_token(token):
    return users_collection.find_one({'token': token}) is not None

# Routes
@app.route('/')
def index():
    return render_template('landing.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/cart')
def cart():
    return render_template('cart.html')

@app.route('/checkout')
def checkout():
    return render_template('checkout.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/orders')
def orders():
    return render_template('orders.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

# API Routes
@app.route('/api/auth/signup', methods=['POST'])
def signup_user():
    data = request.get_json()
    
    # Check if user already exists
    existing_user = users_collection.find_one({'email': data['email']})
    if existing_user:
        return jsonify({'error': 'User already exists'}), 400
    
    # Create new user
    user_data = {
        'firstName': data['firstName'],
        'lastName': data['lastName'],
        'email': data['email'],
        'phone': data['phone'],
        'password': hash_password(data['password']),
        'address': data.get('address', ''),
        'role': 'user',
        'created_at': datetime.now(),
        'token': generate_token()
    }
    
    result = users_collection.insert_one(user_data)
    user_data['_id'] = str(result.inserted_id)
    user_data.pop('password')  # Remove password from response
    
    return jsonify({
        'message': 'User created successfully',
        'user': user_data,
        'token': user_data['token']
    })

@app.route('/api/auth/login', methods=['POST'])
def login_user():
    data = request.get_json()
    
    # Find user by email
    user = users_collection.find_one({'email': data['email']})
    if not user or user['password'] != hash_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Update token
    new_token = generate_token()
    users_collection.update_one({'_id': user['_id']}, {'$set': {'token': new_token}})
    
    user['_id'] = str(user['_id'])
    user.pop('password')  # Remove password from response
    
    return jsonify({
        'message': 'Login successful',
        'user': user,
        'token': new_token
    })

@app.route('/api/products')
def get_products():
    products = list(products_collection.find())
    # Convert ObjectId to string for JSON serialization
    for product in products:
        product['_id'] = str(product['_id'])
    return jsonify(products)

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    product_id = data.get('product_id')
    qr_code = data.get('qr_code')
    
    # Verify QR code matches product
    product = products_collection.find_one({'_id': ObjectId(product_id)})
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    if product.get('qr_code') != qr_code:
        return jsonify({'error': 'QR code does not match product'}), 400
    
    # Add to cart
    cart_item = {
        'product_id': product_id,
        'product_name': product['name'],
        'price': product['price'],
        'quantity': 1,
        'added_at': datetime.now()
    }
    
    # Check if item already exists in cart
    existing_item = cart_collection.find_one({'product_id': product_id})
    if existing_item:
        cart_collection.update_one(
            {'product_id': product_id},
            {'$inc': {'quantity': 1}}
        )
    else:
        cart_collection.insert_one(cart_item)
    
    return jsonify({'message': 'Item added to cart successfully'})

@app.route('/api/cart')
def get_cart():
    cart_items = list(cart_collection.find())
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    
    # Convert ObjectId to string
    for item in cart_items:
        item['_id'] = str(item['_id'])
    
    return jsonify({
        'items': cart_items,
        'total': total,
        'item_count': len(cart_items)
    })

@app.route('/api/cart/remove', methods=['POST'])
def remove_from_cart():
    data = request.get_json()
    product_id = data.get('product_id')
    
    cart_collection.delete_one({'product_id': product_id})
    return jsonify({'message': 'Item removed from cart'})

@app.route('/api/cart/update', methods=['POST'])
def update_cart_item():
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity')
    
    if quantity <= 0:
        cart_collection.delete_one({'product_id': product_id})
    else:
        cart_collection.update_one(
            {'product_id': product_id},
            {'$set': {'quantity': quantity}}
        )
    
    return jsonify({'message': 'Cart updated successfully'})

@app.route('/api/checkout', methods=['POST'])
def process_checkout():
    cart_items = list(cart_collection.find())
    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400
    
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    
    # Create order
    order = {
        'items': cart_items,
        'total': total,
        'created_at': datetime.now(),
        'status': 'completed'
    }
    
    order_id = orders_collection.insert_one(order).inserted_id
    
    # Clear cart
    cart_collection.delete_many({})
    
    return jsonify({
        'message': 'Order placed successfully',
        'order_id': str(order_id),
        'total': total
    })

# Admin Routes
@app.route('/api/admin/products', methods=['POST'])
def create_product():
    data = request.get_json()
    
    product_data = {
        'name': data['name'],
        'description': data.get('description', ''),
        'price': float(data['price']),
        'category': data['category'],
        'stock': int(data['stock']),
        'qr_code': data['qr_code'],
        'created_at': datetime.now()
    }
    
    result = products_collection.insert_one(product_data)
    product_data['_id'] = str(result.inserted_id)
    
    return jsonify({
        'message': 'Product created successfully',
        'product': product_data
    })

@app.route('/api/admin/products/<product_id>', methods=['PUT'])
def update_product(product_id):
    data = request.get_json()
    
    update_data = {
        'name': data['name'],
        'description': data.get('description', ''),
        'price': float(data['price']),
        'category': data['category'],
        'stock': int(data['stock']),
        'qr_code': data['qr_code'],
        'updated_at': datetime.now()
    }
    
    result = products_collection.update_one(
        {'_id': ObjectId(product_id)},
        {'$set': update_data}
    )
    
    if result.modified_count:
        return jsonify({'message': 'Product updated successfully'})
    else:
        return jsonify({'error': 'Product not found'}), 404

@app.route('/api/admin/products/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    result = products_collection.delete_one({'_id': ObjectId(product_id)})
    
    if result.deleted_count:
        return jsonify({'message': 'Product deleted successfully'})
    else:
        return jsonify({'error': 'Product not found'}), 404

@app.route('/api/admin/stats')
def get_admin_stats():
    total_products = products_collection.count_documents({})
    total_orders = orders_collection.count_documents({})
    
    # Calculate total revenue
    orders = list(orders_collection.find())
    total_revenue = sum(order.get('total', 0) for order in orders)
    
    # Count low stock items
    low_stock_items = products_collection.count_documents({'stock': {'$lt': 10}})
    
    return jsonify({
        'totalProducts': total_products,
        'totalOrders': total_orders,
        'totalRevenue': total_revenue,
        'lowStockItems': low_stock_items
    })

@app.route('/api/admin/orders')
def get_recent_orders():
    orders = list(orders_collection.find().sort('created_at', -1).limit(10))
    
    for order in orders:
        order['_id'] = str(order['_id'])
    
    return jsonify(orders)

@app.route('/api/orders')
def get_user_orders():
    # For now, return all orders. In a real app, you'd filter by user
    orders = list(orders_collection.find().sort('created_at', -1))
    
    # Convert ObjectId to string for JSON serialization
    for order in orders:
        order['_id'] = str(order['_id'])
        # Also convert any ObjectIds in items if they exist
        for item in order.get('items', []):
            if '_id' in item:
                item['_id'] = str(item['_id'])
    
    return jsonify({
        'orders': orders,
        'count': len(orders)
    })

@app.route('/api/analytics')
def get_analytics():
    days = int(request.args.get('days', 30))
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Get orders in date range
    orders = list(orders_collection.find({
        'created_at': {'$gte': start_date, '$lte': end_date}
    }).sort('created_at', -1))
    
    # Convert ObjectIds
    for order in orders:
        order['_id'] = str(order['_id'])
        for item in order.get('items', []):
            if '_id' in item:
                item['_id'] = str(item['_id'])
    
    # Calculate metrics
    total_revenue = sum(order.get('total', 0) for order in orders)
    total_orders = len(orders)
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    total_products_sold = sum(sum(item.get('quantity', 0) for item in order.get('items', [])) for order in orders)
    
    # Get top products
    product_stats = {}
    for order in orders:
        for item in order.get('items', []):
            product_name = item.get('product_name', 'Unknown')
            quantity = item.get('quantity', 0)
            price = item.get('price', 0)
            
            if product_name not in product_stats:
                product_stats[product_name] = {'quantity': 0, 'price': price, 'revenue': 0}
            
            product_stats[product_name]['quantity'] += quantity
            product_stats[product_name]['revenue'] += price * quantity
    
    # Sort top products by quantity sold
    top_products = sorted(
        [{'name': name, 'quantity': stats['quantity'], 'price': stats['price'], 'revenue': stats['revenue']} 
         for name, stats in product_stats.items()],
        key=lambda x: x['quantity'],
        reverse=True
    )[:5]
    
    # Payment method analysis - static distribution based on order count
    # Since we don't store payment method, we'll use a fixed distribution
    total_payment_count = len(orders)
    if total_payment_count > 0:
        payment_methods = {
            'card': max(1, int(total_payment_count * 0.4)),  # At least 1 if there are orders
            'upi': max(1, int(total_payment_count * 0.35)),  # At least 1 if there are orders
            'cash': max(1, int(total_payment_count * 0.25))  # At least 1 if there are orders
        }
    else:
        payment_methods = {'card': 0, 'upi': 0, 'cash': 0}
    
    # Generate trend data based on actual orders
    trend_labels = []
    revenue_trend = []
    orders_trend = []
    
    # Group orders by day for the last 7 days
    daily_data = {}
    for order in orders:
        order_date = order['created_at'].date()
        if order_date not in daily_data:
            daily_data[order_date] = {'revenue': 0, 'orders': 0}
        daily_data[order_date]['revenue'] += order.get('total', 0)
        daily_data[order_date]['orders'] += 1
    
    # Generate labels for the last 7 days
    for i in range(min(days, 7)):  # Show last 7 days max
        date = end_date.date() - timedelta(days=i)
        trend_labels.insert(0, date.strftime('%a'))
        
        # Use actual data if available, otherwise 0
        if date in daily_data:
            revenue_trend.insert(0, daily_data[date]['revenue'])
            orders_trend.insert(0, daily_data[date]['orders'])
        else:
            revenue_trend.insert(0, 0)
            orders_trend.insert(0, 0)
    
    # Recent orders (last 10)
    recent_orders = orders[:10]
    
    return jsonify({
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'avg_order_value': avg_order_value,
        'total_products_sold': total_products_sold,
        'top_products': top_products,
        'payment_methods': payment_methods,
        'revenue_trend': {
            'labels': trend_labels,
            'data': revenue_trend
        },
        'orders_trend': {
            'labels': trend_labels,
            'data': orders_trend
        },
        'recent_orders': recent_orders
    })

if __name__ == '__main__':
    app.run(debug=True,port=5002)
