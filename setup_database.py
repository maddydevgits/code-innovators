from pymongo import MongoClient
import os
from dotenv import load_dotenv
import qrcode
import io
import base64
import hashlib
import secrets
from datetime import datetime

# Load environment variables
load_dotenv()

# MongoDB Atlas connection
MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb+srv://parvathanenimadhu:123madhu@cluster0.yaaw6.mongodb.net/codeinnovators?retryWrites=true&w=majority')
client = MongoClient(MONGODB_URI)
db = client.codeinnovators

# Clear existing data
db.products.delete_many({})
db.cart.delete_many({})
db.orders.delete_many({})
db.users.delete_many({})

# Helper functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token():
    return secrets.token_urlsafe(32)

# Create admin user
admin_user = {
    'firstName': 'Admin',
    'lastName': 'User',
    'email': 'admin@smarttrolley.com',
    'phone': '+1 (555) 123-4567',
    'password': hash_password('admin123'),
    'address': '123 Admin Street, City',
    'role': 'admin',
    'created_at': datetime.now(),
    'token': generate_token()
}

db.users.insert_one(admin_user)
print("Admin user created:")
print("Email: admin@smarttrolley.com")
print("Password: admin123")
print("Role: admin")
print()

# Sample products with QR codes
products = [
    {
        "name": "Organic Apples",
        "description": "Fresh organic apples from local farm",
        "price": 299,
        "category": "Fruits",
        "stock": 50,
        "qr_code": "APPLE001"
    },
    {
        "name": "Whole Milk",
        "description": "Fresh whole milk 1 gallon",
        "price": 209,
        "category": "Dairy",
        "stock": 30,
        "qr_code": "MILK001"
    },
    {
        "name": "Whole Wheat Bread",
        "description": "Artisan whole wheat bread",
        "price": 179,
        "category": "Bakery",
        "stock": 25,
        "qr_code": "BREAD001"
    },
    {
        "name": "Free Range Eggs",
        "description": "Dozen free range eggs",
        "price": 359,
        "category": "Dairy",
        "stock": 40,
        "qr_code": "EGGS001"
    },
    {
        "name": "Organic Spinach",
        "description": "Fresh organic spinach leaves",
        "price": 239,
        "category": "Vegetables",
        "stock": 35,
        "qr_code": "SPINACH001"
    },
    {
        "name": "Greek Yogurt",
        "description": "Plain Greek yogurt 32oz",
        "price": 389,
        "category": "Dairy",
        "stock": 20,
        "qr_code": "YOGURT001"
    },
    {
        "name": "Bananas",
        "description": "Fresh bananas per bunch",
        "price": 149,
        "category": "Fruits",
        "stock": 60,
        "qr_code": "BANANA001"
    },
    {
        "name": "Chicken Breast",
        "description": "Boneless chicken breast 2lbs",
        "price": 779,
        "category": "Meat",
        "stock": 15,
        "qr_code": "CHICKEN001"
    },
    {
        "name": "Brown Rice",
        "description": "Organic brown rice 2lbs",
        "price": 269,
        "category": "Grains",
        "stock": 45,
        "qr_code": "RICE001"
    },
    {
        "name": "Almonds",
        "description": "Raw almonds 1lb bag",
        "price": 539,
        "category": "Nuts",
        "stock": 25,
        "qr_code": "ALMONDS001"
    }
]

# Insert products into database
result = db.products.insert_many(products)
print(f"Inserted {len(result.inserted_ids)} products into the database")

# Generate QR codes for each product
print("\nGenerating QR codes...")
for product in products:
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(product["qr_code"])
    qr.make(fit=True)
    
    # Create QR code image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save QR code image
    filename = f"qr_codes/{product['qr_code']}.png"
    img.save(filename)
    print(f"Generated QR code for {product['name']}: {filename}")

print("\nDatabase setup complete!")
print("You can now run the Flask app with: python app.py")
print("\nSample QR codes have been generated in the qr_codes/ directory")
print("You can print these QR codes and scan them with the app to test the functionality.")
