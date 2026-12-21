import requests

response = requests.get("http://127.0.0.1:8000/products")

print("Status:", response.status_code)

products = response.json()

for product in products:
    print(product["name"], "-", product["price"], "€")
    
new_product = {
    "name": "Ladergerät",
    "price": 14.99
}

response = requests.post(
    "http://127.0.0.1:8000/products",
    json=new_product
)
print("Status:", response.status_code)
print("Neues Produkt", response.json())