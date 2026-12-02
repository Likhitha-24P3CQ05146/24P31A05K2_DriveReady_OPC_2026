# Sweet Crumbs – AI-Powered Bakery Order Automation

## Project Overview

Sweet Crumbs is an AI-powered bakery assistant that automates customer interactions and cake ordering through a Telegram bot.

It uses multiple AI agents to handle customer enquiries, collect order details, prepare promotional posts, and manage order approvals. Once an order is approved, the system generates an invoice, saves the order in Google Sheets, and sends an email notification to the bakery owner.

## Key Features

- **Telegram Bot:** Allows customers to interact with the bakery.
- **AI Sales Agent:** Answers customer questions and collects order details.
- **AI Marketing Agent:** Creates promotional content for social media.
- **Order Approval:** Allows the bakery owner to approve or reject orders.
- **Invoice Generation:** Automatically generates an invoice after approval.
- **Google Sheets Integration:** Stores customer order details.
- **Gmail Integration:** Sends invoice emails to the bakery owner.

## Technologies Used

- Python
- LangChain and LangGraph
- Groq LLM
- Telegram Bot API
- Google Sheets API
- Gmail SMTP
- ChromaDB

## Project Structure

```text
Day-9/
│
├── bot.py
├── agents.py
├── tools.py
├── team.py
├── requirements.txt
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Likhitha-24P3CQ05146/24P31A05K2_DriveReady_OPC_2026.git
```

2. Navigate to the project folder:

```bash
cd Day-9
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Configure the required API keys and credentials in the `.env` file.

7. Add the Google service account credentials locally as `credentials.json`.

## Run the Project

Start the Telegram bot using:

```bash
python bot.py
```

The bot will start and receive Telegram messages.

## Workflow

1. Customer sends a message through Telegram.
2. Sales agent collects the order information.
3. Supervisor manages the workflow.
4. Bakery owner receives an approval request.
5. After approval, an invoice is generated.
6. Order details are saved in Google Sheets.
7. Invoice is sent through Gmail.

## Security

- API keys and passwords are stored in environment variables.
- Google service account credentials are kept private.
- `.env` and `credentials.json` are excluded from GitHub using `.gitignore`.

## Project Outcome

Successfully developed an AI-powered bakery automation system that connects Telegram, multiple AI agents, Google Sheets, and Gmail to simplify bakery order management.
