import os
import time
from agent import get_agent
from backend import store

def test_multi_step_workflow():
    print("--- Starting Multi-Step Workflow Test ---")
    
    # Check for API Key
    if not os.environ.get("ZHIPUAI_API_KEY") and not os.environ.get("OPENAI_API_KEY"):
        print("SKIPPING TEST: No ZHIPUAI_API_KEY or OPENAI_API_KEY found in environment.")
        print("Please export ZHIPUAI_API_KEY='your_key' and run this script again.")
        return

    agent = get_agent()
    
    # Complex user query
    query = "Create a product named 'Ergonomic Keyboard' with price 120.50. Then set its inventory to 42 and publish it immediately."
    print(f"Query: {query}")
    
    print("Invoking Agent...")
    try:
        # Using invoke for a synchronous run
        result = agent.invoke(
            {"messages": [("user", query)]},
            config={"configurable": {"thread_id": "test_thread"}}
        )
        
        print("\n--- Agent Execution Complete ---")
        print(f"Final Response: {result['messages'][-1].content}\n")
        
        # --- Verification ---
        print("--- Verifying Backend State ---")
        
        # 1. Search for the product
        products = store.search_products("Ergonomic Keyboard")
        if not products:
            print("FAILED: Product 'Ergonomic Keyboard' not found in store.")
            return
        
        product = products[0]
        print(f"PASSED: Product created with ID: {product.id}")
        
        # 2. Check Price
        if abs(product.price - 120.50) < 0.01:
             print(f"PASSED: Price is {product.price}")
        else:
             print(f"FAILED: Price mismatch. Expected 120.50, got {product.price}")

        # 3. Check Inventory
        inventory = store.get_inventory(product.id)
        if inventory and inventory.quantity == 42:
            print(f"PASSED: Inventory is {inventory.quantity}")
        else:
            qty = inventory.quantity if inventory else "None"
            print(f"FAILED: Inventory mismatch. Expected 42, got {qty}")
            
        # 4. Check Status (Published)
        if product.status == "active":
            print(f"PASSED: Product status is '{product.status}'")
        else:
            print(f"FAILED: Product status mismatch. Expected 'active', got '{product.status}'")

    except Exception as e:
        print(f"An error occurred during execution: {e}")

if __name__ == "__main__":
    test_multi_step_workflow()
