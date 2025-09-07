# Chainlit MCP Agent

A Chainlit-based chat application that integrates LangGraph agents with Model Context Protocol (MCP) tools, enabling AI assistants to interact with external tools and services through a conversational interface.

## Features

- **LangGraph Integration**: Uses LangGraph's ReAct agents for robust tool-calling and reasoning
- **MCP Tool Support**: Connects to MCP servers to extend agent capabilities
- **Multiple LLM Support**: Compatible with Ollama (local) and Google Gemini models
- **Persistent Conversations**: Maintains conversation history across interactions
- **Real-time Chat Interface**: Clean, responsive Chainlit web UI

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Chainlit UI   │────│  LangGraph       │────│   MCP Tools     │
│                 │    │  ReAct Agent     │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                       ┌──────────────────┐
                       │   LLM Provider   │
                       │  (Ollama/Gemini) │
                       └──────────────────┘
```

## Prerequisites

### Local LLM (Ollama)
1. **Install Ollama**: Download from [ollama.ai](https://ollama.ai)
2. **Pull a model**:
   ```bash
   ollama pull llama3.1:8b
   ```
3. **Configure environment** (optional):
   ```bash
   export OLLAMA_CONTEXT_LENGTH="131072"
   export OLLAMA_KV_CACHE_TYPE="q4_0"
   ```

### Google Gemini (Alternative)
Set up API key:
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

### MCP Server
Ensure your MCP server is running. Example for IntelliJ IDEA MCP server:
```bash
# Your MCP server should be accessible at:
# http://127.0.0.1:64342/sse
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd chainlit-mcp-agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Create system prompt file**:
   ```bash
   # system-prompt.txt should exist in the project root
   # See the included example or customize as needed
   ```

## Configuration

### Model Selection
Edit `chainlit-app.py` to choose your preferred model:

```python
# For Ollama (local)
model = ChatOllama(
    model="llama3.1:8b",
    temperature=0.1,
    base_url="http://127.0.0.1:11434",
    num_ctx=131072,
)

# For Google Gemini (cloud)
model = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    temperature=0.1,
)
```

### MCP Server Configuration
Update the MCP client configuration:

```python
mcp_tools = await MultiServerMCPClient({
    "your-server-name": SSEConnection(
        url="http://your-mcp-server:port/sse", 
        transport="sse"
    )
}).get_tools()
```

## Usage

### Starting the Application
```bash
python chainlit-app.py
```

The application will be available at `http://localhost:8000`

### Example Interactions
- **"What files are open?"** - Uses MCP tools to check IDE state
- **"Show me the project structure"** - Explores the codebase
- **"Help me debug this function"** - Analyzes code and provides suggestions
- **"Write a Python script for..."** - Generates code with explanations

## Project Structure

```
├── chainlit-app.py          # Main Chainlit application
├── system-prompt.txt        # Agent system prompt
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── .env                    # Environment variables (optional)
```

## Dependencies

Key packages (see `requirements.txt` for full list):
- `chainlit` - Web UI framework
- `langgraph` - Agent orchestration
- `langchain-mcp-adapters` - MCP integration
- `langchain-ollama` - Ollama integration
- `langchain-google-genai` - Google Gemini integration

## Troubleshooting

### Tool Calling Issues
- **Model compatibility**: Ensure your model supports tool calling (Llama3.1+ or Gemini)
- **Context window**: Set appropriate `num_ctx` for your model
- **MCP connection**: Verify your MCP server is running and accessible

### Memory Issues (Ollama)
- Use KV cache quantization: `OLLAMA_KV_CACHE_TYPE="q4_0"`
- Reduce context length if hitting VRAM limits
- Monitor GPU memory usage with `nvidia-smi`

### Common Fixes
```bash
# Restart Ollama service
ollama serve

# Check MCP server status
curl http://127.0.0.1:64342/sse

# Verify model is loaded
ollama list
```

## Development

### Adding New MCP Servers
1. Start your MCP server
2. Add server configuration to the `MultiServerMCPClient`
3. Restart the Chainlit application

### Customizing the Agent
- Modify `system-prompt.txt` to change agent behavior
- Adjust model parameters for different response characteristics
- Add custom tools by extending the MCP server
