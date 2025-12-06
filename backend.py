from typing import Dict, List, Optional
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

# --- Models ---
class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str = ""
    price: float = 0.0
    vendor: str = "MyShop"
    product_type: str = "General"
    created_at: datetime = Field(default_factory=datetime.now)
    status: str = "draft" # active, draft, archived

    def __repr__(self):
        return f"<Product {self.id} '{self.title}' Price: {self.price} Status: {self.status}>"

class InventoryItem(BaseModel):
    product_id: str
    quantity: int = 0
    location: str = "Warehouse A"

    def __repr__(self):
        return f"<Inventory {self.product_id} Qty: {self.quantity}>"

# --- Mock Store ---
class MockShopifyStore:
    def __init__(self):
        self.products: Dict[str, Product] = {}
        self.inventory: Dict[str, InventoryItem] = {}
        # Pre-populate with some dummy data for searching
        self.create_product("Sample T-Shirt", 19.99, "A comfortable cotton t-shirt")
        self.create_product("Cool Hat", 15.00, "A stylish baseball cap")

    # Product Methods
    def create_product(self, title: str, price: float, description: str = "") -> Product:
        product = Product(title=title, price=price, description=description)
        self.products[product.id] = product
        # Initialize inventory automatically
        self.inventory[product.id] = InventoryItem(product_id=product.id, quantity=0)
        return product

    def get_product(self, product_id: str) -> Optional[Product]:
        return self.products.get(product_id)

    def search_products(self, query: str) -> List[Product]:
        """Search products by title or description."""
        results = []
        query = query.lower()
        for p in self.products.values():
            if query in p.title.lower() or query in p.description.lower():
                results.append(p)
        return results

    def get_all_products(self) -> List[Product]:
        return list(self.products.values())

    def update_product(self, product_id: str, **kwargs) -> Optional[Product]:
        if product_id not in self.products:
            return None
        product = self.products[product_id]
        # Pydantic's copy(update=...) is deprecated in v2, using model_copy or creating new instance
        # For simplicity, we just create a new dict and re-validate
        current_data = product.model_dump()
        current_data.update(kwargs)
        # Re-validate
        new_product = Product(**current_data)
        self.products[product_id] = new_product
        return new_product

    def delete_product(self, product_id: str) -> bool:
        if product_id in self.products:
            del self.products[product_id]
            if product_id in self.inventory:
                del self.inventory[product_id]
            return True
        return False

    # Inventory Methods
    def set_inventory(self, product_id: str, quantity: int) -> Optional[InventoryItem]:
        if product_id not in self.products:
            return None
        if product_id not in self.inventory:
            self.inventory[product_id] = InventoryItem(product_id=product_id, quantity=quantity)
        else:
            self.inventory[product_id].quantity = quantity
        return self.inventory[product_id]

    def get_inventory(self, product_id: str) -> Optional[InventoryItem]:
        return self.inventory.get(product_id)

    def adjust_inventory(self, product_id: str, adjustment: int) -> Optional[InventoryItem]:
        if product_id not in self.inventory:
            # Try to init if product exists
            if product_id in self.products:
                self.inventory[product_id] = InventoryItem(product_id=product_id, quantity=0)
            else:
                return None
        
        self.inventory[product_id].quantity += adjustment
        return self.inventory[product_id]

    # Publishing
    def set_product_status(self, product_id: str, status: str) -> Optional[Product]:
        # status: 'active' (published) or 'draft' (hidden)
        return self.update_product(product_id, status=status)

# Singleton instance
store = MockShopifyStore()
