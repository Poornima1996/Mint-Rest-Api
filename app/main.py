from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
import csv
import os
from pydantic import BaseModel
import uuid

app = FastAPI(
    title="Mint Product REST API",
    description="Assignment REST API for managing products with CSV data source",
    version="1.0.0"
)

# Pydantic models
class Product(BaseModel):
    id: str
    sku: int
    brand_name: str
    product_slug: str
    product_title: str
    quantity: int

class ProductCreate(BaseModel):
    sku: int
    brand_name: str
    product_title: str
    quantity: int

class ProductList(BaseModel):
    id: str
    sku: int
    product_title: str
    brand_name: str
    product_slug: str

# Data storage
CSV_FILE = "products.csv"
ORIGINAL_CSV_FILE = "products file.csv"
deleted_products = set()

def load_products_from_csv():
    """Load products from CSV file"""
    products = []
    if not os.path.exists(CSV_FILE):
        return products
    
    with open(CSV_FILE, 'r', newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        for row in reader:
            if len(row) >= 5:
                # Generate consistent ID based on SKU
                product_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, str(row[0])))
                products.append({
                    'id': product_id,
                    'sku': int(row[0]),
                    'brand_name': row[1],
                    'product_slug': row[2],
                    'product_title': row[3],
                    'quantity': int(row[4])
                })
    return products

def save_products_to_csv(products):
    """Save products to CSV file"""
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        for product in products:
            writer.writerow([
                product['sku'],
                product['brand_name'],
                product['product_slug'],
                product['product_title'],
                product['quantity']
            ])

def save_products_to_original_csv(products):
    """Save products to original CSV file"""
    with open(ORIGINAL_CSV_FILE, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        for product in products:
            writer.writerow([
                product['sku'],
                product['brand_name'],
                product['product_slug'],
                product['product_title'],
                product['quantity']
            ])


def get_product_by_id(product_id: str):
    """Get a single product by ID"""
    products = load_products_from_csv()
    for product in products:
        if product['id'] == product_id and product_id not in deleted_products:
            return product
    return None

@app.get("/")
async def root():
    return {"message": "Product REST API", "version": "1.0.0"}

@app.get("/products", response_model=List[ProductList])
async def list_products(
    limit: int = Query(10, ge=1, le=100, description="Number of products to return"),
    skip: int = Query(0, ge=0, description="Number of products to skip"),
    brand_name: Optional[str] = Query(None, description="Filter by brand name")
):
    """List products with optional filtering and pagination"""
    products = load_products_from_csv()
    
    # Filter out deleted products
    products = [p for p in products if p['id'] not in deleted_products]
    
    # Filter by brand name if provided
    if brand_name:
        products = [p for p in products if p['brand_name'].lower() == brand_name.lower()]
    
    # Apply pagination
    products = products[skip:skip + limit]
    
    # Return only required fields for list view
    return [ProductList(**{k: v for k, v in product.items() if k != 'quantity'}) for product in products]

@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    """Get a single product by ID"""
    product = get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return Product(**product)

@app.post("/products", response_model=Product)
async def create_product(product: ProductCreate):
    """Create a new product"""
    products = load_products_from_csv()
    
    # Check if SKU already exists
    for existing_product in products:
        if existing_product['sku'] == product.sku and existing_product['id'] not in deleted_products:
            raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    
    # Create new product
    new_product = {
        'id': str(uuid.uuid4()),
        'sku': product.sku,
        'brand_name': product.brand_name,
        'product_slug': product.brand_name.lower().replace(' ', '-') + '-' + str(product.sku),
        'product_title': product.product_title,
        'quantity': product.quantity
    }
    
    products.append(new_product)
    save_products_to_csv(products)
    save_products_to_original_csv(products)
    
    return Product(**new_product)

@app.delete("/products/{product_id}")
async def delete_product(product_id: str):
    """Delete a product by ID - Soft delete from API, Hard delete from original file"""
    product = get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Soft delete: Mark as deleted in API (products.csv)
    deleted_products.add(product_id)
    
    # Hard delete: Remove from original file (products file.csv)
    products = load_products_from_csv()
    products = [p for p in products if p['id'] != product_id]
    save_products_to_original_csv(products)
    
    return {"message": "Product deleted successfully - Soft deleted from API, Hard deleted from original file."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)