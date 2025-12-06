import os
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown

from agent import get_agent
from backend import store

# Load environment variables
load_dotenv()

console = Console()

def setup_api_key():
    """Ensure API key is present."""
    if not os.environ.get("ZHIPUAI_API_KEY") and not os.environ.get("OPENAI_API_KEY"):
        console.print("[bold red]Error:[/bold red] ZHIPUAI_API_KEY is not set.")
        key = Prompt.ask("Please enter your Zhipu AI API Key", password=True)
        if key:
            os.environ["ZHIPUAI_API_KEY"] = key
        else:
            console.print("[red]API Key is required to run this demo.[/red]")
            sys.exit(1)

def run_chat_loop():
    setup_api_key()
    
    console.print(Panel.fit(
        "[bold blue]Shopify Store Manager Agent (Zhipu AI)[/bold blue]\n"
        "Powered by LangGraph & LangChain\n\n"
        "Try complex commands like:\n"
        "[green]\"Create a 'Vintage Lamp' for $80, set stock to 15, and publish it.\"[/green]",
        subtitle="Type 'exit' to quit"
    ))

    try:
        agent = get_agent()
    except Exception as e:
        console.print(f"[bold red]Failed to initialize agent:[/bold red] {e}")
        return

    while True:
        user_input = Prompt.ask("\n[bold yellow]You[/bold yellow]")
        
        if user_input.lower() in ["exit", "quit", "q"]:
            console.print("[bold blue]Goodbye![/bold blue]")
            break
            
        if not user_input.strip():
            continue

        console.print(f"\n[bold cyan]Agent is thinking...[/bold cyan]")
        
        try:
            # Invoke the agent
            # config={"configurable": {"thread_id": "1"}} allows for conversation memory if we wanted it
            # For single-turn focus, we just pass the message.
            events = agent.stream(
                {"messages": [("user", user_input)]},
                config={"configurable": {"thread_id": "demo_thread"}}
            )

            for event in events:
                # Print tool calls and intermediate steps
                if "agent" in event:
                    # Agent is deciding what to do
                    content = event["agent"]["messages"][0].content
                    if content:
                        console.print(Panel(Markdown(content), title="Agent Thought", border_style="dim")
                
                elif "tools" in event:
                    # Tool execution results
                    messages = event["tools"]["messages"]
                    for msg in messages:
                        console.print(f"[dim]Tool Output ({msg.name}): {msg.content}[/dim]")

            # Since we are streaming events, the final response is typically the last "agent" event's content
            # or we can just inspect the final state if we used .invoke()
            # But the loop above prints thoughts. Let's ensure we print the final answer cleanly.
            
        except Exception as e:
            console.print(f"[bold red]An error occurred:[/bold red] {e}")

def print_debug_store():
    """Helper to view backend state."""
    console.print("\n[bold magenta]--- Backend State ---[/bold magenta]")
    for pid, p in store.products.items():
        inv = store.inventory.get(pid)
        qty = inv.quantity if inv else "N/A"
        console.print(f"Product: [bold]{p.title}[/bold] (ID: {p.id[:8]}...) | Price: ${p.price} | Status: {p.status} | Stock: {qty}")
    console.print("---------------------\n")

if __name__ == "__main__":
    # Optional: Print initial state
    # print_debug_store()
    run_chat_loop()
    # print_debug_store()