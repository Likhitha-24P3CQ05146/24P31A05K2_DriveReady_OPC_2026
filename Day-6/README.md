# Task 1 – Bakery Workflow using LangGraph

## Overview
This project implements an AI-powered bakery assistant using LangGraph and Groq LLM. It helps customers ask bakery-related questions, place cake orders, and receive responses based on their intent.

## Features
- **Intent Classification:** Classifies customer messages into Order, FAQ, or Other.
- **FAQ Agent:** Handles questions about bakery prices, timings, delivery and policies.
- **Order Agent:** Collects customer details and processes cake orders.
- **Bakery Tools:** Includes search_faq, get_price, is_open and log_order.
- **Conditional Routing:** Uses LangGraph to route messages to the appropriate agent.
- **Workflow Visualization:** Displays the LangGraph workflow diagram.

## Technologies Used
- Python
- LangGraph
- LangChain
- Groq LLM
- Pydantic

## Project Structure
```text
Day-6/
│
├── task1.py
└── README.md
```

## Installation

Install the required packages:

```bash
pip install langgraph langchain langchain-groq pydantic typing_extensions
```

## API Key Configuration

Set your Groq API key as an environment variable.

For Windows PowerShell:

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
```

For Google Colab, add `GROQ_API_KEY` under Colab Secrets and enable notebook access.

## Execution

Run the Python file:

```bash
python task1.py
```

## Test Cases

The workflow includes four test cases:

1. **FAQ:** Do you deliver to my area?
2. **Order:** I'm Ravi, book 2 eggless plum cakes for 24 Dec.
3. **Other:** Good morning!
4. **FAQ:** Is the plum cake nut-free?

## Workflow

```text
             START
               |
        Classify Intent
               |
       -----------------
       |       |       |
      FAQ    Order   Other
       |       |       |
   FAQ Agent Order   Greeting
       |     Agent   Response
       |       |       |
       -----------------
               |
              END
```

## Note
This project uses demonstration bakery tools with sample data. Orders are not permanently stored in a database. The FAQ tool returns predefined information.

## Conclusion
The project demonstrates how LangGraph, LangChain agents, Groq LLM and custom tools can be combined to build an intelligent bakery assistant with intent-based workflow routing.