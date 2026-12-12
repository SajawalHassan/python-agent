# AI Agent with Tool Execution

A lightweight Python library providing an interactive AI agent powered by Google Gemini (`gemini-2.5-flash`). The agent supports dynamic tool execution (function calling) and maintains conversation history across multi-turn interactions.

## Key Features

- **Gemini Powered**: Built using Google's `google-genai` SDK (`gemini-2.5-flash`).
- **Tool / Function Calling**: Easily register Python functions as executable tools for the agent.
- **Automatic Tool Registry**: Decorator-based tool registration (`@register_tool`).
- **Autonomous Tool Execution**: Handles single and sequential/multi-step tool call requests automatically.
- **Conversation History**: Retains chat history for contextual multi-turn conversations.

## File Structure

- `agent.py`: Defines the `Agent` class which initializes the Gemini client, manages system instructions, sends user prompts, and automatically handles tool call loops.
- `tools.py`: Provides tool definition structures (`ToolCall`, `ToolResult`), a tool registry, and the `@register_tool` decorator for exposing Python functions to the agent.

## Setup & Installation

1. Install required dependencies:
   ```bash
   pip install google-genai pydantic
   ```
2. Set your Gemini API key in your environment variables:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

## Usage Example

```python
from agent import Agent
from tools import register_tool

# Define custom tools using the decorator
@register_tool
def add(a: float, b: float) -> float:
    """Adds two numbers together."""
    return a + b

# Initialize the agent
agent = Agent(system_instruction="You are a helpful assistant with math capabilities.")

# Query the agent
response = agent.run("What is 15 plus 27?")
print(response)
```
