from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("shop")

BASE_URL = "http://127.0.0.1:8000"


def call_api(method: str, endpoint: str, **kwargs):
    try:
        response = requests.request(
            method,
            f"{BASE_URL}{endpoint}",
            timeout=5,
            **kwargs
        )

        response.raise_for_status()

        if response.content:
            return response.json()

        return {"message": "Operation successful"}

    except requests.exceptions.HTTPError:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        return {
            "error": f"HTTP {response.status_code}: {detail}"
        }

    except requests.exceptions.ConnectionError:
        return {
            "error": "REST-API ist nicht erreichbar."
        }

    except requests.exceptions.Timeout:
        return {
            "error": "Zeitüberschreitung bei der Anfrage."
        }

    except requests.exceptions.RequestException as error:
        return {
            "error": str(error)
        }

@mcp.tool()
def search_products() -> list:
    """Gibt alle verfügbaren Produkte zurück."""
    return call_api("GET", "/products")

@mcp.tool()
def get_product(product_id:int) -> dict:
    """Liefert ein einzelnes Produkt anhand seiner ID."""

    return call_api("GET", f"/products/{product_id}")

@mcp.tool()
def create_product(name: str, price: float) -> dict:
    """Erstellt ein neues Produkt im Shop."""

    return call_api(
        "POST",
        "/products",
        json={
            "name": name,
            "price": price
        }
    )

@mcp.tool()
def delete_product(product_id:int) -> dict:
    """löscht  ein einzelnes Produkt anhand seiner ID."""

    return call_api("DELETE", f"/products/{product_id}")


@mcp.tool()
def update_product(product_id: int, price: float) -> dict:
    """Ändert den Preis eines bestehenden Produkts."""

    return call_api(
        "PATCH",
        f"/products/{product_id}",
        json={
            "price": price
        }
    )


if __name__ == "__main__":
    mcp.run()
