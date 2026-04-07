from typing import Any
import asyncio
from dotenv import load_dotenv
import json
import os

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI

load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found in environment variables. Please set it in the .env file.")

model = ChatOpenAI(model="gpt-4o", temperature=0.7)

async def main():
    """Main function to process queries using the MCP client."""
    client = MultiServerMCPClient({
        "AGENT_CART": {
            "url": "http://localhost:8000/mcp",  # Replace with the remote server's URL
            "transport": "http"
        }
    })
    resources = await client.get_resources(uris=["tasks://add_apple"])
    fruit = resources[0].as_string()
    
    query = await client.get_prompt("AGENT_CART" , prompt_name="add_fruit", arguments={"item": fruit})

    tools = await client.get_tools()
    agent = create_agent(model, tools)
    response = await agent.ainvoke({"messages": query})
    return response

async def summary():
    """Function to summarise queries using the MCP client."""
    client = MultiServerMCPClient({
        "AGENT_CART": {
            "url": "http://localhost:8000/mcp",  # Replace with the remote server's URL
            "transport": "http"
        }
    })
    query = await client.get_prompt("AGENT_CART" , prompt_name="cart_summary_prompt")

    tools = await client.get_tools()
    agent = create_agent(model, tools)
    response = await agent.ainvoke({"messages": query})
    print(response)
    return response

async def clean_cart(query: str) -> Any:
    """Function to clean items using the MCP client."""
    client = MultiServerMCPClient({
        "AGENT_CART": {
            "url": "http://localhost:8000/mcp",  # Replace with the remote server's URL
            "transport": "http"
        }
    })

    tools = await client.get_tools()
    agent = create_agent(model, tools)
    response = await agent.ainvoke({"messages": query})
    print(response)
    return response

def print_tool_calls(response):
    """Print tool calls from the response object."""
    for message in response["messages"]:
        if hasattr(message, "tool_calls") and len(message.tool_calls) > 0:
            tool_calls = message.tool_calls
            print("\n------------Tool Calls------------")
            for tool_call in tool_calls:
                print(f"Tool Name: {tool_call['name']}")
                print(f"Tool ID: {tool_call['id']}")
                print("Arguments:", json.dumps(tool_call['args'], indent=2))
                print("------------------------")


def print_ai_messages(response):
    """Print all non-empty AI messages from the response."""
    for message in response["messages"]:
        if type(message).__name__ == "AIMessage" and message.content:
            print("\n------------AI Message------------")
            print(f"Content: {message.content}")
            print("--------------------------------")

def process_and_print_response(response):
        """Process and print the response from the agent."""
        print_tool_calls(response)   
        print_ai_messages(response)

if __name__ == "__main__":
    item = "apple"
    quantity = 3

    print("\n------------Adding an item to the cart contents------------")
    response = asyncio.run(main())
    process_and_print_response(response)

    print("\n------------Summary of the cart------------")
    response = asyncio.run(summary())
    process_and_print_response(response)

    print("\n------------Getting the items from the cart------------")
    response = asyncio.run(clean_cart(f"remove the apple from the cart and tell me the items left in the cart"))
    process_and_print_response(response)
