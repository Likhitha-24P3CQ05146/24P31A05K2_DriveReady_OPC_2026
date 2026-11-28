# Task 2: LangGraph Chatbot with Tools

## Agentic AI Workshop – Day 6

### Project Overview

This project demonstrates an AI-powered chatbot built using **LangGraph and Groq LLM**. The chatbot can answer user questions and retrieve information from external sources using Wikipedia and Arxiv tools.

It demonstrates how an AI agent can decide when to use external tools and how LangGraph manages the conversation workflow.

### Technologies Used

- Python
- LangGraph
- LangChain
- Groq LLM (`openai/gpt-oss-120b`)
- Wikipedia API
- Arxiv API

### Features

1. **Groq LLM Integration:** Uses Groq's language model to understand user questions and generate responses.
2. **Wikipedia Search:** Retrieves information about general topics from Wikipedia.
3. **Arxiv Research Search:** Searches for academic research papers related to science, technology, and machine learning.
4. **Tool Integration:** Connects Wikipedia and Arxiv tools with the language model.
5. **LangGraph Workflow:** Uses a chatbot node and a tool node to manage execution.
6. **Conditional Routing:** Automatically decides whether to call a tool or return the final response.
7. **Interactive Chatbot:** Allows users to ask multiple questions until they type `exit` or `quit`.

### Workflow

1. User enters a question.
2. The chatbot node processes the question using the Groq LLM.
3. The LLM decides whether an external tool is required.
4. Conditional routing checks whether the chatbot has requested a tool.
5. If required, the tool node executes Wikipedia or Arxiv search.
6. The tool result is sent back to the chatbot.
7. The chatbot generates and displays the final response.

### Project Structure

```text
Day-6/
│
├── task2.py
└── task2_README.md
```

### Installation

Install the required Python packages:

```bash
pip install langgraph langsmith langchain langchain-groq langchain-community wikipedia "arxiv<2.0.0"
```

### Groq API Key Setup

Create a Groq API key and configure it as an environment variable.

**Windows PowerShell:**

```powershell
$env:GROQ_API_KEY="your_groq_api_key"
```

Do not share or upload your API key to GitHub.

### Run the Project

Execute the following command:

```bash
python task2.py
```

### Sample Questions

**Wikipedia:**
```text
Explain Artificial Intelligence using Wikipedia.
```

**Arxiv:**
```text
Search Arxiv for research papers about Deep Learning.
```

**General Question:**
```text
What is Machine Learning?
```

To stop the chatbot:

```text
exit
```

### Learning Outcomes

- Understanding LangGraph and its workflow.
- Integrating Groq LLM with LangChain.
- Creating and using external search tools.
- Implementing chatbot and tool nodes.
- Understanding conditional routing in agentic AI applications.
- Building an interactive AI chatbot.

### Conclusion

This project successfully demonstrates a tool-enabled chatbot using LangGraph, Groq, Wikipedia, and Arxiv. It shows how an AI agent can use external information sources to provide more informative responses.

---

**Developed as part of the Agentic AI Workshop – Day 6, Task 2.**