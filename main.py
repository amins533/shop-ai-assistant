from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from database import get_connection, init_db

app = FastAPI()
@app.on_event("startup")
def startup():
    init_db()

class Product(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(ge=0)

class ProductUpdate(BaseModel):
    price: float = Field(ge=0)


@app.get("/products")
def get_products():
    connection = get_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM products"
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

@app.get("/products/{product_id}")
def get_product(product_id: int):
    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return dict(row)

    finally:
        connection.close()


@app.post("/products", status_code=201)
def create_product(product: Product):
    connection = get_connection()

    try:
        cursor = connection.execute(
            "INSERT INTO products (name, price) VALUES (?,?)",
            (product.name, product.price)
        )
        connection.commit()

        row = connection.execute(
            "SELECT * FROM products WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

        return dict(row)
    
    finally:
        connection.close()

@app.patch("/products/{product_id}")
def update_product(product_id: int, update: ProductUpdate):
    connection = get_connection()

    try:
        cursor = connection.execute(
        "UPDATE products SET price = ? WHERE id = ?",
            (update.price, product_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code = 404,
                detail= "Product not found"
            )
        
        row = connection.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()
        return dict(row)

    finally:
        connection.close()
        


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    connection = get_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM products WHERE id =?",
            (product_id,)
        )
        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )
        
        return {"message": "Product deleted"}
        
    finally:
        connection.close()