# Shopify Store Manager Agent (Zhipu AI + LangChain)

This project demonstrates an autonomous agent capable of executing multi-step workflows in a single turn using **Zhipu AI (GLM-4)** and **LangChain/LangGraph**.

It simulates a Shopify-like e-commerce environment where the agent can create products, update prices, manage inventory, and publish items based on complex natural language requests.

## Features

- **Mock Backend**: In-memory simulation of a product and inventory database (`backend.py`).
- **Structured Tools**: 10+ Pydantic-validated tools for precise arguments (`tools.py`).
- **Multi-Step Planning**: The agent can handle dependencies (e.g., creating a product -> getting its ID -> updating its stock) automatically (`agent.py`).
- **Interactive CLI**: A rich terminal interface for chatting with the agent (`main.py`).

## Prerequisites

- Python 3.10+
- A Zhipu AI API Key (BigModel)

## Installation

1. Clone the repository (or navigate to the directory).
2. Install dependencies:

```bash
# Using pip
pip install -r requirements.txt

# OR using uv (recommended)
uv sync
```

*(Note: The `requirements.txt` is implied by the `uv add` commands executed during setup. Main packages are `langchain`, `langchain-openai`, `pydantic`, `rich`, `python-dotenv`)*

## Configuration

Create a `.env` file in the root directory and add your API Key:

```ini
ZHIPUAI_API_KEY=your_api_key_here
```

Alternatively, you can export it in your shell:

```bash
export ZHIPUAI_API_KEY=your_api_key_here
```

## Usage

### Interactive Mode

Run the main chat interface:

```bash
python main.py
```

**Example Prompt:**
> "Create a new 'Neon Gaming Sign' for $45.00, add a description 'Bright LED sign', set the inventory to 200 units, and publish it."

### Automated Test

Run the verification script to see the agent perform a predefined complex task and verify the database state:

```bash
python test_agent.py
```

## Project Structure

- `backend.py`: The mock database logic (Products, Inventory).
- `tools.py`: LangChain tool definitions wrapping the backend.
- `agent.py`: Agent initialization using Zhipu GLM-4 and LangGraph.
- `main.py`: CLI entry point.
- `test_agent.py`: Automated testing script.
