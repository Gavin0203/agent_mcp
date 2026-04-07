# Agent-MCP: LangChain AI Agents with Model Context Protocol

A demonstration project showcasing how to build a very simple intelligent AI agents using LangChain integrated with FastMCP (Model Context Protocol) servers. This project implements a shopping cart management system with multiple agent workflows—adding items, summarizing cart contents, and removing items—all controlled by AI agents powered by GPT-4o.

## Project Overview

This project demonstrates a modern architecture for building AI agents with access to custom tools and resources:

- **FastMCP Server** (`mcp_server.py`): Exposes cart management tools, resources, and prompts
- **LangChain Agent** (`agent.py`): Implements three workflows:
  - `main()` - Add items to cart
  - `summary()` - Analyze and summarize cart contents  
  - `clean_cart()` - Execute custom queries for flexible cart operations
- **Testing Framework** (`test_mcp.py`): Validates MCP server functionality and tool availability

## Architecture

```
┌─────────────────────────────────────┐
│   GPT-4o Language Model             │
│   (LangChain powered)               │
└──────────────┬──────────────────────┘
               │
        ┌──────▼──────────────┐
        │  LangChain Agent    │
        │  (agent.py)         │
        └──────┬──────────────┘
               │
    ┌──────────┴──────────────┐
    │ MultiServerMCPClient    │
    │ (HTTP Transport)        │
    └──────────┬──────────────┘
               │
        ┌──────▼──────────────────┐
        │   FastMCP Server        │
        │   (mcp_server.py)       │
        │   - Tools               │
        │   - Resources           │
        │   - Prompts             │
        └───────────────────────┘
```

## Components

### 1. **MCP Server** ([mcp_server.py](source/mcp_server.py))

A FastMCP server named "AGENT_CART" that exposes:

**Tools** (callable functions):
- `add_item(item: str, quantity: int)` - Add items to cart with quantity
- `get_items()` - Retrieve all items in the cart
- `remove_item(item: str)` - Remove items from the cart

**Resources** (readable data):
- `tasks://add_apple` - Returns "apple" for demonstration

**Prompts** (dynamic instruction generation):
- `add_fruit(item: str, quantity: int)` - Generates prompts for adding fruits
- `cart_summary_prompt()` - Generates cart analysis prompts

**Endpoints**:
- `GET /health` - Server health check endpoint

### 2. **Agent Client** ([agent.py](source/agent.py))

A LangChain-based agent client with three main functions:

**`main()` function**:
1. Initializes `MultiServerMCPClient` to connect to the FastMCP server via HTTP
2. Retrieves resources (e.g., items to add to cart)
3. Gets the `add_fruit` prompt that guides the agent's behavior
4. Fetches available tools from the MCP server
5. Creates a LangChain agent powered by GPT-4o
6. Invokes the agent to add items to the cart

**`summary()` function**:
1. Connects to the FastMCP server
2. Retrieves the `cart_summary_prompt` for analysis
3. Creates an agent to analyze and summarize cart contents
4. Returns the analysis

**`clean_cart(query: str)` function**:
1. Accepts a flexible query string parameter for custom operations
2. Connects to the FastMCP server
3. Creates an agent with the provided query
4. Executes the query (e.g., "remove the apple from the cart and tell me the items left")
5. Prints and returns the response

**Environment Validation**:
- Checks for `OPENAI_API_KEY` in environment variables on startup
- Raises `ValueError` if key is missing

**Key Features**:
- Parses and displays tool call information (names, IDs, arguments)
- Extracts and prints AI-generated messages from the agent response
- Provides structured output processing
- Supports multiple agent workflows via separate async functions
- Flexible query-based operations for custom cart management

### 3. **Test Suite** ([test_mcp.py](source/test_mcp.py))

A testing module that validates:
- Server availability and tool catalog
- Tool invocation (adding items to tasks)
- Resource availability and content
- Task management operations (add and delete)

## Setup & Installation

### Prerequisites

- Python 3.8+
- Virtual environment (included: `venv-mcp/`)
- OpenAI API key with GPT-4o access

### Installation

1. **Activate the virtual environment**:
   ```bash
   # Windows
   .\venv-mcp\Scripts\activate
   ```

2. **Install dependencies** (or use the existing venv-mcp):
   ```bash
   pip install python-dotenv langchain langchain-openai langchain-mcp-adapters fastmcp
   ```

3. **Configure environment**:
   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```
   
   **Note**: The agent will validate this key on startup and raise an error if it's missing.

## Usage

### Start the MCP Server

```bash
# Terminal 1: Start the FastMCP server
python source/mcp_server.py
# Server will run on http://localhost:8000
```

### Run the Agent

```bash
# Terminal 2: Run the agent client
python source/agent.py
```

The agent execution includes three workflows:

**1. Add Item to Cart**:
- Connects to the MCP server
- Retrieves the `add_fruit` prompt
- Executes agent to add apples to cart
- Displays tool calls and AI responses

**2. Summarize Cart**:
- Retrieves the `cart_summary_prompt`
- Executes agent to analyze cart contents
- Displays summary results

**3. Clean/Remove Items**:
- Sends custom query: "remove the apple from the cart and tell me the items left in the cart"
- Uses `clean_cart()` function with flexible query parameter
- Displays final cart state

### Run Tests

```bash
python source/test_mcp.py
```

Tests validate:
- Available tools
- Adding and removing items
- Resource content retrieval

## Example Output

```
--------Adding an item to the cart contents--------
Tool Name: add_item
Arguments: {"item": "apple", "quantity": 3}

AI Message: Added 3 apples to the cart successfully.

--------Summary of the cart--------
Tool Name: get_items
Arguments: {}

AI Message: Your cart currently contains 3 apples in total.

--------Getting the items from the cart--------
Tool Name: remove_item
Arguments: {"item": "apple"}

AI Message: Removed all apples from the cart. Your cart is now empty.
```

## Key Concepts

### Model Context Protocol (MCP)

MCP is a standardized protocol for AI applications to interact with external tools and data sources. It provides:
- **Tools**: Functions that AI models can call
- **Resources**: Data sources the AI can read
- **Prompts**: Templates for influencing AI behavior

### FastMCP

A lightweight Python framework for building MCP servers with:
- Decorator-based tool registration (`@mcp.tool()`)
- Resource management (`@mcp.resource()`)
- Prompt generation (`@mcp.prompt()`)
- Built-in HTTP transport

### LangChain Agent

An AI agent framework that:
- Uses language models (GPT-4o) as the decision engine
- Orchestrates tool calls in an agentic loop
- Processes tool outputs and generates responses
- Supports async workflows

## Project Structure

```
Agent-MCP/
├── source/
│   ├── agent.py          # LangChain agent client
│   ├── mcp_server.py     # FastMCP server implementation
│   └── test_mcp.py       # MCP server tests
├── tests/
│   └── unit.py           # Unit tests (empty)
├── venv-mcp/             # Python virtual environment
└── README.md             # This file
```

## Technologies Used

- **Python 3.x** - Core language
- **LangChain** - AI agent framework
- **FastMCP** - MCP server implementation
- **OpenAI GPT-4o** - Language model
- **asyncio** - Async operations
- **python-dotenv** - Environment management

## Dependencies Located in `venv-mcp/Lib/site-packages/`

- langchain, langchain-openai, langchain-mcp-adapters
- fastmcp
- httpx (for HTTP client)
- pydantic (data validation)
- click, typer (CLI tools)
- jsonpatch, jsonpointer (JSON utilities)
- cryptography, authlib (security)
- And 30+ supporting packages

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "OPENAI_API_KEY not found in environment variables" | Create `.env` file in project root with valid OpenAI API key |
| MCP server connection error | Ensure server is running on `http://localhost:8000` |
| Module not found errors | Activate venv-mcp and verify packages are installed |
| Tool not available | Verify MCP server is running and registering tools |

## License

This is a demonstration project. Modify and use as needed for your use case.

## References

- [Model Context Protocol (MCP) Spec](https://modelcontextprotocol.io)
- [FastMCP Documentation](https://github.com/jlooney/fastmcp)
- [LangChain Documentation](https://docs.langchain.com)
- [OpenAI API Documentation](https://platform.openai.com/docs)
