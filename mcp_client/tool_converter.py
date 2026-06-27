def convert_mcp_tools_to_openai(mcp_tools):
    """
    Convert MCP tools into Chat Completions
    function-calling format.
    """

    tools = []

    for tool in mcp_tools:

        tools.append(
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,
                }
            }
        )

    return tools