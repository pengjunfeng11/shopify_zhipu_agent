from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Optional, List
import json
from backend import store, Product

# --- Tool Input Schemas (Optional but Good Practice) ---
# LangChain @tool decorator can infer from type hints, but explicit Pydantic models
# act as better documentation for the LLM.

class CreateProductInput(BaseModel):
    title: str = Field(description="The name of the product.")
    price: float = Field(description="The price of the product.")
    description: str = Field(default="", description="A short description of the product.")

class ProductIdInput(BaseModel):
    product_id: str = Field(description="The unique ID of the product.")

class UpdatePriceInput(BaseModel):
    product_id: str = Field(description="The unique ID of the product.")
    new_price: float = Field(description="The new price to set.")

class UpdateDescInput(BaseModel):
    product_id: str = Field(description="The unique ID of the product.")
    new_description: str = Field(description="The new description text.")

class InventoryInput(BaseModel):
    product_id: str = Field(description="The unique ID of the product.")
    quantity: int = Field(description="The inventory quantity.")

class SearchInput(BaseModel):
    query: str = Field(description="The search term (e.g., 'shirt', 'hat').")

# --- Tools ---

@tool("create_product", args_schema=CreateProductInput)
def create_product_tool(title: str, price: float, description: str = "") -> str:
    """Create a new product in the store. Returns the new Product ID."""
    product = store.create_product(title, price, description)
    return json.dumps({"product_id": product.id, "message": f"Product '{title}' created successfully."})

@tool("get_product_details", args_schema=ProductIdInput)
def get_product_details_tool(product_id: str) -> str:
    """Get full details of a specific product by its ID."""
    product = store.get_product(product_id)
    if not product:
        return json.dumps({"error": "Product not found."})
    return product.model_dump_json()

@tool("update_product_price", args_schema=UpdatePriceInput)
def update_product_price_tool(product_id: str, new_price: float) -> str:
    """Update the price of an existing product."""
    product = store.update_product(product_id, price=new_price)
    if not product:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": f"Price updated to {new_price}", "product_id": product_id})

@tool("update_product_description", args_schema=UpdateDescInput)
def update_product_description_tool(product_id: str, new_description: str) -> str:
    """Update the description of an existing product."""
    product = store.update_product(product_id, description=new_description)
    if not product:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": "Description updated.", "product_id": product_id})

@tool("delete_product", args_schema=ProductIdInput)
def delete_product_tool(product_id: str) -> str:
    """Delete a product from the store."""
    success = store.delete_product(product_id)
    if success:
        return json.dumps({"message": "Product deleted successfully."})
    return json.dumps({"error": "Product not found."})

@tool("list_all_products")
def list_all_products_tool() -> str:
    """List all available products in the store (returns IDs and titles)."""
    products = store.get_all_products()
    # Return a simplified list to save context tokens
    summary = [{"id": p.id, "title": p.title, "price": p.price, "status": p.status} for p in products]
    return json.dumps(summary)

@tool("search_products", args_schema=SearchInput)
def search_products_tool(query: str) -> str:
    """Search for products by title or description."""
    products = store.search_products(query)
    if not products:
        return json.dumps({"message": "No products found matching query."})
    summary = [{"id": p.id, "title": p.title} for p in products]
    return json.dumps(summary)

@tool("set_inventory", args_schema=InventoryInput)
def set_inventory_tool(product_id: str, quantity: int) -> str:
    """Set the exact inventory count for a product."""
    item = store.set_inventory(product_id, quantity)
    if not item:
        return json.dumps({"error": "Product not found, cannot set inventory."})
    return json.dumps({"message": f"Inventory set to {quantity}", "product_id": product_id})

@tool("restock_inventory", args_schema=InventoryInput)
def restock_inventory_tool(product_id: str, quantity: int) -> str:
    """Add stock to the existing inventory (increase by quantity)."""
    item = store.adjust_inventory(product_id, quantity)
    if not item:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": f"Added {quantity} units. New total: {item.quantity}", "product_id": product_id})

@tool("decrement_inventory", args_schema=InventoryInput)
def decrement_inventory_tool(product_id: str, quantity: int) -> str:
    """Remove stock from inventory (decrease by quantity)."""
    item = store.adjust_inventory(product_id, -quantity)
    if not item:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": f"Removed {quantity} units. New total: {item.quantity}", "product_id": product_id})

@tool("check_inventory_level", args_schema=ProductIdInput)
def check_inventory_level_tool(product_id: str) -> str:
    """Check the current inventory level for a product."""
    item = store.get_inventory(product_id)
    if not item:
        return json.dumps({"error": "Inventory info not found."})
    return json.dumps({"product_id": product_id, "quantity": item.quantity, "location": item.location})

@tool("publish_product", args_schema=ProductIdInput)
def publish_product_tool(product_id: str) -> str:
    """Publish a product (make it visible/active) in the store."""
    product = store.set_product_status(product_id, "active")
    if not product:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": "Product published (active).", "product_id": product_id})

@tool("unpublish_product", args_schema=ProductIdInput)
def unpublish_product_tool(product_id: str) -> str:
    """Unpublish a product (make it hidden/draft)."""
    product = store.set_product_status(product_id, "draft")
    if not product:
        return json.dumps({"error": "Product not found."})
    return json.dumps({"message": "Product unpublished (draft).", "product_id": product_id})

# List of all tools to be exported
ALL_TOOLS = [
    create_product_tool,
    get_product_details_tool,
    update_product_price_tool,
    update_product_description_tool,
    delete_product_tool,
    list_all_products_tool,
    search_products_tool,
    set_inventory_tool,
    restock_inventory_tool,
    decrement_inventory_tool,
    check_inventory_level_tool,
    publish_product_tool,
    unpublish_product_tool
]
