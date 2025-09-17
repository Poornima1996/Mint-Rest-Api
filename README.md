# Mint Product REST API

A comprehensive FastAPI-based REST API for managing products with CSV data source. This API provides full CRUD operations with a unique hybrid delete system, dual file persistence, and comprehensive error handling.

## 🚀 Features

- **List Products**: Get paginated list of products with optional brand filtering
- **Get Product**: Retrieve a single product by ID with consistent UUID generation
- **Create Product**: Add new products with automatic slug generation and dual file persistence
- **Hybrid Delete**: Advanced delete system combining soft delete (API) and hard delete (user file)
- **Dual File Persistence**: Saves data to both API file and user's original file
- **Consistent Product IDs**: UUID5-based deterministic ID generation
- **OpenAPI Documentation**: Interactive API documentation with Swagger UI
- **Docker Support**: Complete containerization with Docker and Docker Compose
- **Comprehensive Error Handling**: Proper HTTP status codes and validation

## 📁 Project Structure

```
Mint_api/
├── app/
│   ├── __init__.py
│   └── main.py              # Main FastAPI application (179 lines)
├── products.csv             # API data source (25 products)
├── products file.csv        # Original user data (24 products)
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker container configuration
├── docker-compose.yml      # Docker Compose setup
├── run.py                  # Simple server startup script
└── README.md               # This comprehensive documentation
```

## 🛠️ Setup and Installation

### Prerequisites
- Python 3.11+ installed
- Your CSV file named `products file.csv` in the project root

### CSV File Format
Your `products file.csv` file should contain product data with the following format:
```csv
SKU,Brand Name,Product Slug,Product Title,Quantity
2842534,Tommy,high-split-solid-shirt,High split shirt,101
2842633,Tommy,tall-stripped-black-shirt,Tall stripped black shirt,77
```

### Option 1: Local Development

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   python run.py
   ```

3. **Access the API**:
   - API: http://localhost:8000
   - Interactive docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Option 2: Docker (Bonus Feature)

1. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

2. **Or build and run with Docker directly**:
   ```bash
   docker build -t mint-product-api .
   docker run -p 8000:8000 mint-product-api
   ```

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. List Products
**GET** `/products`

Returns a paginated list of products with filtering capabilities.

**Query Parameters:**
- `limit` (optional): Number of products to return (default: 10, max: 100)
- `skip` (optional): Number of products to skip for pagination (default: 0)
- `brand_name` (optional): Filter products by brand name (case-insensitive)

**Response Fields:**
- `id`: Unique product identifier (UUID5-based)
- `sku`: Product SKU
- `product_title`: Product title
- `brand_name`: Brand name
- `product_slug`: Product slug

**Example:**
```bash
# Get first 10 products
GET /products

# Get 5 products, skip first 10
GET /products?limit=5&skip=10

# Filter by brand
GET /products?brand_name=Tommy
```

#### 2. Get Product
**GET** `/products/{product_id}`

Retrieves a single product by its ID.

**Path Parameters:**
- `product_id`: Unique product identifier (UUID)

**Response Fields:**
- `id`: Unique product identifier
- `sku`: Product SKU
- `brand_name`: Brand name
- `product_slug`: Product slug
- `product_title`: Product title
- `quantity`: Available quantity

**Example:**
```bash
GET /products/748208e6-b8e9-5f0a-8e88-a54d3c9b12d6
```

#### 3. Create Product
**POST** `/products`

Creates a new product with automatic ID and slug generation.

**Request Body:**
```json
{
  "sku": 12345,
  "brand_name": "Apple",
  "product_title": "iPhone 15 Pro",
  "quantity": 50
}
```

**Response:** Returns the created product with generated ID and slug.

**Features:**
- Auto-generates unique UUID for product ID
- Creates URL-friendly slug from brand name and SKU
- Saves to both CSV files (dual persistence)
- Validates for duplicate SKUs

#### 4. Delete Product (Hybrid Delete System)
**DELETE** `/products/{product_id}`

Advanced delete system with dual behavior.

**Path Parameters:**
- `product_id`: Unique product identifier

**Delete Behavior:**
- **Soft Delete**: Product is hidden from API responses but remains in `products.csv`
- **Hard Delete**: Product is completely removed from `products file.csv`
- **Backup Strategy**: `products.csv` serves as backup for data recovery

**Example:**
```bash
DELETE /products/748208e6-b8e9-5f0a-8e88-a54d3c9b12d6
```

**Response:**
```json
{
  "message": "Product deleted successfully - Soft deleted from API, Hard deleted from original file."
}
```

### Error Responses

- **400 Bad Request**: Invalid request data or duplicate SKU
- **404 Not Found**: Product not found or deleted
- **422 Unprocessable Entity**: Validation error

## 🗄️ Data Model

### Product Attributes
- **Product ID**: Auto-generated UUID5 (deterministic based on SKU)
- **SKU**: Integer - Product Stock Keeping Unit
- **Brand Name**: String - Product brand
- **Product Slug**: String - URL-friendly identifier (auto-generated or from CSV)
- **Product Title**: String - Product name
- **Quantity**: Integer - Available stock quantity

### Data Persistence Strategy
- **API File**: `products.csv` - Main data source for API operations
- **Original File**: `products file.csv` - User's original data file
- **Synchronization**: New products are saved to both files
- **Backup**: API file serves as backup for deleted products

## 🔧 Technical Details

### Framework & Dependencies
- **Framework**: FastAPI 0.104.1
- **Python Version**: 3.11+
- **Server**: Uvicorn with standard extras
- **Validation**: Pydantic 2.5.0
- **Data Source**: CSV files with UTF-8 encoding

### Advanced Features
- **Consistent Product IDs**: Uses UUID5 with SKU as seed for deterministic IDs
- **Hybrid Delete System**: Combines soft and hard delete strategies
- **Dual File Persistence**: Maintains data in both API and user files
- **Comprehensive Validation**: Input validation with Pydantic models
- **Error Handling**: Proper HTTP status codes and descriptive error messages

### Performance Optimizations
- **Efficient Data Loading**: Optimized CSV reading with proper encoding
- **Memory Management**: In-memory tracking for deleted products
- **Response Optimization**: List endpoint returns only essential fields

## 🧪 Testing the API

### Interactive Documentation
Visit http://localhost:8000/docs for the built-in Swagger UI where you can:
- Test all endpoints directly
- See request/response examples
- View API schema and validation rules

### Manual Testing Commands

**List Products:**
```bash
curl http://localhost:8000/products
```

**Get Single Product:**
```bash
curl http://localhost:8000/products/{product_id}
```

**Create Product:**
```bash
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"sku": 99999, "brand_name": "Test Brand", "product_title": "Test Product", "quantity": 100}'
```

**Delete Product:**
```bash
curl -X DELETE http://localhost:8000/products/{product_id}
```

### PowerShell Commands (Windows)
```powershell
# List products
Invoke-RestMethod -Uri "http://localhost:8000/products" -Method GET

# Create product
$body = @{
    sku = 99999
    brand_name = "Test Brand"
    product_title = "Test Product"
    quantity = 100
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/products" -Method POST -Body $body -ContentType "application/json"
```

## Docker Configuration

### Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
COPY products.csv .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  product-api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./products.csv:/app/products.csv
    environment:
      - PYTHONPATH=/app
```

## 📊 Assignment Requirements Fulfillment

### ✅ Required Functionality
- **List Products**: ✅ Pagination (limit/skip), filtering by brand, 10 default limit
- **Get Product**: ✅ Single product retrieval by ID
- **Create Product**: ✅ All required fields with validation
- **Auto-generated IDs**: ✅ UUID5-based consistent product IDs

### ✅ Bonus Features
- **Delete Endpoint**: ✅ Advanced hybrid delete system
- **Docker Integration**: ✅ Complete containerization with Docker and Docker Compose
- **OpenAPI Documentation**: ✅ Interactive Swagger UI documentation

### ✅ Technical Requirements
- **Python 3**: ✅ Modern Python 3.11+ with type hints
- **Self-contained**: ✅ Easy setup and run with single command
- **Documentation**: ✅ Comprehensive README and OpenAPI docs
- **Code Structure**: ✅ Clean, modular design with proper separation of concerns
- **Coding Standards**: ✅ PEP8 compliant with proper error handling

## 🔍 Development Notes

### Key Design Decisions
- **Consistent Product IDs**: UUID5 ensures same SKU always generates same ID
- **Hybrid Delete System**: Balances data safety with user control
- **Dual File Persistence**: Maintains both API and user data files
- **Soft Delete Tracking**: In-memory set for efficient deleted product filtering

### File Management
- **API File**: `products.csv` - Standard naming for code compatibility
- **User File**: `products file.csv` - Preserves original user filename
- **Synchronization**: Create operations update both files
- **Backup Strategy**: API file serves as backup for deleted products

### Error Handling Strategy
- **Validation**: Pydantic models ensure data integrity
- **HTTP Status Codes**: Proper REST API status code usage
- **Descriptive Messages**: Clear error descriptions for debugging
- **Graceful Degradation**: Handles missing files and malformed data