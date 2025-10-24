# Smart Trolley - Flask MongoDB Atlas Project

A smart shopping trolley system that uses QR code scanning to add products to cart, built with Flask, MongoDB Atlas, and Tailwind CSS.

## Features

- 🛒 Product dashboard with sample products
- 📱 QR code scanner using device camera
- 🛍️ Shopping cart management
- 💳 Checkout and billing system
- 🎨 Modern UI with Tailwind CSS
- ☁️ MongoDB Atlas cloud database

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. MongoDB Atlas Setup

1. Create a MongoDB Atlas account at [mongodb.com](https://www.mongodb.com/cloud/atlas)
2. Create a new cluster
3. Create a database user with read/write permissions
4. Get your connection string
5. Create a `.env` file in the project root:

```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/smart_trolley?retryWrites=true&w=majority
SECRET_KEY=your-secret-key-here
```

Replace `username`, `password`, and `cluster` with your actual MongoDB Atlas credentials.

### 3. Setup Database

Run the database setup script to populate your MongoDB with sample products:

```bash
python setup_database.py
```

This will:
- Clear existing data
- Insert 10 sample products
- Generate QR codes for each product
- Save QR code images in the `qr_codes/` directory

### 4. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## How to Use

1. **View Products**: The dashboard displays all available products
2. **Add to Trolley**: Click "Add to Trolley" on any product
3. **Scan QR Code**: The camera will open to scan the product's QR code
4. **Verify**: The system verifies the QR code matches the product
5. **Cart Management**: View cart, remove items, or proceed to checkout
6. **Checkout**: Complete the purchase and clear the cart

## Testing QR Codes

The setup script generates QR code images in the `qr_codes/` directory. You can:
- Print these QR codes
- Display them on another device
- Scan them with the app to test functionality

## Project Structure

```
smart-trolley/
├── app.py                 # Main Flask application
├── setup_database.py      # Database setup script
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Main HTML template
├── qr_codes/             # Generated QR code images
└── .env                  # Environment variables (create this)
```

## API Endpoints

- `GET /api/products` - Get all products
- `POST /api/cart/add` - Add item to cart (requires QR verification)
- `GET /api/cart` - Get cart contents
- `POST /api/cart/remove` - Remove item from cart
- `POST /api/checkout` - Complete checkout

## Technologies Used

- **Backend**: Flask (Python)
- **Database**: MongoDB Atlas
- **Frontend**: HTML, JavaScript, Tailwind CSS
- **QR Scanning**: jsQR library
- **Camera Access**: WebRTC getUserMedia API

## Browser Compatibility

The QR scanner requires:
- Modern browser with camera access
- HTTPS connection (for camera permissions)
- WebRTC support

## Security Notes

- Replace the default secret key in production
- Use environment variables for sensitive data
- Implement proper authentication for production use
- Validate all user inputs

## Troubleshooting

1. **Camera not working**: Ensure HTTPS and camera permissions
2. **Database connection issues**: Check MongoDB Atlas connection string
3. **QR codes not scanning**: Ensure good lighting and clear QR codes
4. **Products not loading**: Run `setup_database.py` to populate the database
