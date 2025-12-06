import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from tools import ALL_TOOLS

# Zhipu AI GLM-4 Configuration

def get_agent():
    # Try to get key from ZHIPUAI_API_KEY, fallback to OPENAI_API_KEY if user set that instead
    api_key = os.environ.get("ZHIPUAI_API_KEY") or os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        print("Warning: ZHIPUAI_API_KEY not found in environment variables.")
        # We will let it fail later if called, or user will be prompted in main.py

    llm = ChatOpenAI(
        model="glm-4",
        openai_api_key=api_key,
        openai_api_base="https://open.bigmodel.cn/api/paas/v4/",
        temperature=0.1, # Low temperature for precise tool usage
        streaming=True
    )

    # The system prompt is crucial for complex multi-step behavior
    system_prompt = """You are an intelligent Shopify Store Manager Agent powered by Zhipu AI.
Your goal is to help the user manage their e-commerce store efficiently.
You have access to a suite of tools for managing products and inventory.

CRITICAL INSTRUCTIONS:
1. **Multi-Step Execution**: You are designed to complete complex workflows in a single conversation turn.
   - If a user request involves multiple actions (e.g., "Create X, set price Y, and stock Z"), you MUST execute them in the logical order.
   - **Dependency Handling**: When a tool returns a new ID (like `create_product`), you MUST capture that ID and use it for subsequent tool calls (like `set_inventory` or `publish_product`).

2. **Workflow Examples**:
   - *User*: "I want to sell a new Blue Jeans for $50 with 100 stock."
   - *You*: Call `create_product` -> Get ID -> Call `set_inventory` with that ID -> Call `publish_product` with that ID -> Reply to user.

3. **Error Handling**:
   - If you need an ID but don't have it, use `search_products` or `list_all_products` to find it first.
   - If a tool fails, retry with corrected parameters or explain the issue.

4. **Final Response**:
   - After finishing all tool executions, provide a clear, human-readable summary of the actions taken.
"""

    # Create the agent using LangGraph's prebuilt ReAct agent
    # This handles the loop: LLM -> Tools -> LLM -> ... automatically
    agent_executor = create_react_agent(llm, ALL_TOOLS, state_modifier=system_prompt)
    
    return agent_executor
