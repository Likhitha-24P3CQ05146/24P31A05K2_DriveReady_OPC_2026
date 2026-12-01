# Day-7 Bakery Agent

## Project Overview
The Bakery Agent is an AI-powered chatbot built using Python, LangChain, LangGraph and Groq AI.

It helps customers place cake orders by collecting their details, calculating the total price and requesting owner approval before confirming an order.

## Features
- Accepts customer cake orders through a chatbot.
- Extracts customer name, cake type, quantity, pickup date and eggless preference.
- Automatically calculates the order price.
- Requests owner approval before confirming an order.
- Saves approved orders in a CSV file.
- Handles rejected orders without saving them.
- Maintains a separate thread for each customer order.

## Technologies Used
- Python
- LangChain
- LangGraph
- Groq AI
- Pydantic
- Python-dotenv
- CSV

## Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

## Project Structure

```text
Day-7/
│
├── app.py
├── graph.py
├── tools.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── orders.csv
│
└── tests/
    └── test.csv
```

## Installation and Setup

### 1. Create a virtual environment

```bash
python -m venv agenticai
```

### 2. Activate the environment (Windows PowerShell)

```powershell
.\agenticai\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project folder:

```text
GROQ_API_KEY=your_groq_api_key
```

Keep your API key private. Do not upload the `.env` file to GitHub.

### 5. Run the application

```bash
python app.py
```

## How It Works

1. The customer enters a cake order.
2. The AI extracts the order details.
3. The system calculates the total price.
4. The owner receives an approval request.
5. If the owner enters `yes`, the order is confirmed and saved in `data/orders.csv`.
6. If the owner enters `no`, the order is declined and is not saved.

## Testing

The project was tested with multiple customer orders.

- Tested plum cake, chocolate cake and cupcake orders.
- Verified price calculations.
- Checked eggless preference extraction.
- Tested owner approval.
- Tested owner rejection.
- Verified that approved orders were saved in the CSV file.

The `tests/test.csv` file also contains sample customer questions and expected answers for reference. These questions are not yet connected to an automated test runner.

## Security

The `.gitignore` file excludes:

- `.env`
- `agenticai/`
- `.venv/`
- `__pycache__/`
- Python compiled files

## Conclusion

The Day-7 Bakery Agent demonstrates how an AI-powered agent can automate customer order collection, price calculation and owner approval using LangGraph and Groq AI.