#!/usr/bin/env python3

import chainlit as cl
from langchain_core.language_models import BaseLanguageModel
from langchain_core.messages.human import HumanMessage
from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient, SSEConnection
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import create_react_agent


@cl.on_chat_start
async def on_chat_start():
  model: BaseLanguageModel = ChatOllama(
      # model="llama3.1:8b", # works ok
      model="mistral-nemo:12b",
      temperature=0,
      reasoning=False,
      num_ctx=131072,
      base_url="http://127.0.0.1:11434"  # default Ollama URL
  )

  # model: BaseLanguageModel = ChatGoogleGenerativeAI(
  #    model= "gemini-2.5-pro",
  #    temperature=1.0,
  # )

  mcp_tools: list[BaseTool] = await MultiServerMCPClient(
      {
        "intellij-idea": SSEConnection(url="http://127.0.0.1:64342/sse",
                                       transport="sse")
      }
  ).get_tools()

  for i, tool in enumerate(mcp_tools):
    print(f"MCP tool: ${tool}")

  with open('system-prompt.txt', 'r') as f:
    system_prompt = f.read()

  agent = create_react_agent(
      model,
      mcp_tools,
      prompt=system_prompt,
      checkpointer=InMemorySaver()
  )
  cl.user_session.set("agent", agent)
  print(f"agent input schema: ${agent.input_schema}")


@cl.on_message
async def on_message(msg: cl.Message):
  agent: CompiledStateGraph = cl.user_session.get("agent")
  if not agent:
    await cl.Message(content="Agent not ready yet, please wait.").send()
    return

  print(f"session id ${cl.context.session.id}")
  inputs = {'messages': [HumanMessage(content=msg.content)]}
  config = {"configurable": {"thread_id": cl.context.session.id}}

  response = await agent.ainvoke(inputs, config, print_mode="values")

  print(f"Final state messages count: {len(response['messages'])}")
  for i, message in enumerate(response['messages']):
    print(f"Message {i}: {type(message).__name__} - {message.content[:100]}...")

  # The final, user-facing answer is the content of the last message in the state.
  final_answer_message = response['messages'][-1]

  # Send only the extracted content string to the UI.
  await cl.Message(content=final_answer_message.content).send()


if __name__ == "__main__":
  from chainlit.cli import run_chainlit

  run_chainlit(__file__)
