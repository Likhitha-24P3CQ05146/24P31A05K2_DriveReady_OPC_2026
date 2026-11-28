
"""
Task 2: LangGraph Chatbot with Tools
Agentic AI Workshop - Day 6

Features:
1. Groq LLM integration
2. Wikipedia search tool
3. Arxiv research tool
4. LangGraph chatbot workflow
5. Conditional routing between chatbot and tools

Compatible with Google Colab and VS Code.
"""

import os
from typing import Annotated, TypedDict

import arxiv

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_community.tools import (
    WikipediaQueryRun,
    ArxivQueryRun
)
from langchain_community.utilities import (
    WikipediaAPIWrapper,
    ArxivAPIWrapper
)

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


# -----------------------------------------
# 1. Get Groq API Key
# -----------------------------------------

def get_groq_api_key():

    # Google Colab
    try:
        from google.colab import userdata
        api_key = userdata.get("GROQ_API_KEY")

        if api_key:
            return api_key

    except Exception:
        pass

    # VS Code / Local Environment
    api_key = os.getenv("GROQ_API_KEY")

    if api_key:
        return api_key

    raise ValueError(
        "GROQ_API_KEY not found. "
        "Set it in Colab Secrets or as a VS Code environment variable."
    )


GROQ_API_KEY = get_groq_api_key()


# -----------------------------------------
# 2. Initialize Groq LLM
# -----------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    groq_api_key=GROQ_API_KEY,
    temperature=0
)

print("Groq LLM initialized successfully!")


# -----------------------------------------
# 3. Create Wikipedia Tool
# -----------------------------------------

wikipedia_wrapper = WikipediaAPIWrapper(
    top_k_results=2,
    doc_content_chars_max=2000
)

wikipedia_tool = WikipediaQueryRun(
    api_wrapper=wikipedia_wrapper
)

print("Wikipedia tool created successfully!")


# -----------------------------------------
# 4. Create Arxiv Tool
# -----------------------------------------

# Use HTTPS for Arxiv API requests
arxiv.Client.query_url_format = (
    "https://export.arxiv.org/api/query?{}"
)

arxiv_wrapper = ArxivAPIWrapper(
    top_k_results=2,
    doc_content_chars_max=2000
)

arxiv_tool = ArxivQueryRun(
    api_wrapper=arxiv_wrapper
)

print("Arxiv tool created successfully!")


# -----------------------------------------
# 5. Combine Tools
# -----------------------------------------

tools = [
    wikipedia_tool,
    arxiv_tool
]

print("\nAvailable Tools:")

for selected_tool in tools:
    print("-", selected_tool.name)

print("Total tools:", len(tools))


# -----------------------------------------
# 6. Define Chatbot State
# -----------------------------------------

class ChatbotState(TypedDict):
    messages: Annotated[list, add_messages]


print("\nChatbot state created successfully!")


# -----------------------------------------
# 7. Create Chatbot Node
# -----------------------------------------

llm_with_tools = llm.bind_tools(tools)


def chatbot(state: ChatbotState):

    response = llm_with_tools.invoke(
        state["messages"]
    )

    return {
        "messages": [response]
    }


print("Chatbot node created successfully!")


# -----------------------------------------
# 8. Create Tool Node
# -----------------------------------------

tool_node = ToolNode(tools)

print("Tool node created successfully!")


# -----------------------------------------
# 9. Conditional Routing
# -----------------------------------------

def route_tools(state: ChatbotState):

    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return END


print("Conditional routing created successfully!")


# -----------------------------------------
# 10. Build LangGraph Workflow
# -----------------------------------------

workflow = StateGraph(ChatbotState)

workflow.add_node("chatbot", chatbot)

workflow.add_node("tools", tool_node)

workflow.add_edge(START, "chatbot")

workflow.add_conditional_edges(
    "chatbot",
    route_tools,
    {
        "tools": "tools",
        END: END
    }
)

workflow.add_edge("tools", "chatbot")

app = workflow.compile()

print("\nLangGraph chatbot workflow compiled successfully!")


# -----------------------------------------
# 11. Run Chatbot
# -----------------------------------------

def run_chatbot(question: str):

    if not question.strip():
        print("Please enter a valid question.")
        return

    response = app.invoke({
        "messages": [
            HumanMessage(content=question)
        ]
    })

    return response["messages"][-1].content


# -----------------------------------------
# 12. Main Function
# -----------------------------------------

def main():

    print("\n====================================")
    print("      LANGGRAPH CHATBOT WITH TOOLS")
    print("====================================")

    print("\nAvailable Tools:")
    print("1. Wikipedia Search")
    print("2. Arxiv Research Paper Search")

    print("\nType 'exit' to stop the chatbot.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("\nChatbot stopped. Thank you!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:

            answer = run_chatbot(question)

            print("\nChatbot Response:")
            print(answer)

        except Exception as error:

            print("\nAn error occurred:", error)

            print(
                "Please check your internet connection, "
                "Groq API availability and API rate limits."
            )


# -----------------------------------------
# 13. Execute Program
# -----------------------------------------

if __name__ == "__main__":
    main()
