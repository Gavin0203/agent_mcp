'''
Adding a simple task management tool using FastMCP. This example allows you to add tasks, mark them as completed, and delete them. 
Each task has a unique ID, title, description, status, and timestamps for creation and completion.
'''
from fastmcp import FastMCP
from collections import defaultdict
from datetime import datetime
from starlette.responses import JSONResponse


mcp = FastMCP("AGENT_CART") # Initialize the MCP server with a name

cart = defaultdict(int) # Dictionary to store items.

# Health check endpoint
@mcp.custom_route("/health", methods=["GET"])
def health_check() -> str:
    """Check the health of the MCP server."""
    return JSONResponse(content={"status": "MCP server is running.", "service":"AGENT_CART"}, status_code=200)

# Adding tools to the MCP server for cart management
@mcp.tool()
def add_item(item: str, quantity: int) -> str:
    """Add a item to the cart with specified quantity."""
    if item not in cart:
        cart[item] = quantity
    else:
        cart[item] += quantity

    return f"Added {quantity} of {item} to the cart. Cart now has: {cart[item]} items for {item}."

@mcp.tool()
def get_items() -> dict:
    """Get all items in the cart."""
    return {"Items in cart": cart}

@mcp.tool()
def remove_item(item: str) -> str:
    """Remove a item from the cart."""
    if item in cart:
        value = cart.pop(item)
        return f"Removed {value} of {item} from the cart. Items now in cart: {cart}"
    return f"{item} not found in cart. Current cart: {cart}"


# [OPTIONAL] Adding resources to the MCP server for task management
@mcp.resource("tasks://add_apple") #creating a resource with uri like identifier
def get_all_tasks() -> str:
    """Get all tasks as formatted text."""
    return "apple"


# [OPTIONAL] Can add prompts to guide how the AI application interacts with your server.
@mcp.prompt()
def add_fruit(item: str, quantity: int = 3) -> str:
    prompt = f"Add {quantity} {item} to the cart."
    return prompt

@mcp.prompt()
def cart_summary_prompt() -> str:
    """Generate a prompt for summarizing the cart."""
    return """Please analyze the current cart list and provide:

1. Total number of items

Use the get_items tool to access the complete cart list."""

# Start and test the MCP server
if __name__ == "__main__":
    mcp.run(transport="streamable_http", host="localhost", port=8000)