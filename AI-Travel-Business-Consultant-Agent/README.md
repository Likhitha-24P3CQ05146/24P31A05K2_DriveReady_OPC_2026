<!-- Section	What it explains
1. Project Overview	Introduction to your AI Travel Business Consultant.
2. Project Objectives	Goals of developing the project.
3. Key Features	Main functionalities of the project.
4. Technologies Used	Python, Groq, LangChain, LangGraph, Streamlit, etc.
5. Project Structure	Files and folders in your project.
6. Installation and Setup	Steps to install and run the project.
7. Example User Queries	Questions users can ask the AI.
8. How the AI Agent Works	Complete workflow of the application.
9. Financial Calculation	Example of profit and revenue calculation.
10. Security and Limitations	Security measures and project limitations.
11. Future Enhancements	Features that can be added later.
12. Conclusion	Final summary of the project. -->
# ✈️ AI Travel Business Consultant Agent

An AI-powered business intelligence assistant designed to help travel agencies and tourism entrepreneurs make better business decisions using market research, tour package planning, financial calculations, and AI-generated recommendations.

## 📌 1. Project Overview

The **AI Travel Business Consultant Agent** is an intelligent AI agent that supports travel businesses in planning and improving their tour packages.

Instead of manually researching destinations, estimating package costs, and calculating profits, users can ask questions in natural language and receive structured business recommendations.

The agent uses Groq-powered LLM capabilities, LangChain, and LangGraph to understand user queries and select suitable tools to complete tasks.

## 🎯 2. Project Objectives

- Simplify travel business planning.
- Research tourist destinations and tourism trends.
- Support tour package planning and itinerary creation.
- Calculate tour package costs, revenue, profit, and profit margin.
- Calculate break-even selling prices.
- Provide practical marketing and business recommendations.
- Help travel agencies make informed business decisions.

## 🚀 3. Key Features

### 1. Travel Market Research
- Search for popular tourist destinations.
- Find destination-related travel information.
- Research tourism trends and travel opportunities.
- Display relevant information with source links.

### 2. Tour Package Planning
- Support tour package planning.
- Suggest destinations and tourist attractions.
- Generate travel ideas and itinerary recommendations.

### 3. Financial Analysis
- Calculate total tour package costs.
- Estimate total revenue.
- Calculate profit or loss.
- Calculate profit margin.
- Determine break-even selling prices.

### 4. AI Business Recommendations
- Provide travel business suggestions.
- Recommend possible marketing strategies.
- Suggest ways to improve tour packages.
- Support business planning and decision-making.

### 5. Interactive Chat Interface
- Simple Streamlit-based interface.
- Ask questions using natural language.
- Receive organized responses.
- Continue conversations with the AI agent.

## 🛠️ 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq API | AI language model |
| LangChain | Tool integration and agent development |
| LangGraph | AI agent workflow |
| Streamlit | Interactive user interface |
| DuckDuckGo Search (DDGS) | Travel market web search |
| ChromaDB | Vector database dependency for future knowledge retrieval |
| python-dotenv | Environment variable management |

## 📂 5. Project Structure

```text
AI-Travel-Business-Consultant-Agent/
│
├── app.py
├── telegram_bot.py
├── team.py
├── agents.py
├── tools.py
├── integrations.py
├── graph.py
├── requirements.txt
├── README.md
├── .env
├── .gitignore
├── data/
│   ├── travel_destinations.csv
│   ├── tour_packages.csv
│   ├── travel_costs.csv
│   └── travel_bookings.csv
└── .venv/
```

### File Description

- **app.py** – Creates the Streamlit Customer & Owner Portal interface and handles conversations and booking approvals.
- **telegram_bot.py** – Runs the Telegram bot for customer AI chat, `/book` booking requests, and owner approval buttons.
- **team.py** – LangGraph supervisor workflow routing queries to Travel, Finance, Marketing, or Booking agents.
- **agents.py** – Defines the specialized Travel, Finance, Marketing, and Booking agents.
- **tools.py** – Contains destination, package, cost, market research, finance, and booking tools.
- **integrations.py** – Syncs approved bookings to Google Sheets and sends confirmation emails via Gmail.
- **graph.py** – Configures the shared Groq LLM instance.
- **requirements.txt** – Contains the Python packages required for the project.
- **.env** – Stores API credentials and bot/integration settings securely on the local machine.
- **.gitignore** – Prevents sensitive and unnecessary files from being uploaded to GitHub.
- **README.md** – Provides project documentation.

## ⚙️ 6. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project folder:

```bash
cd AI-Travel-Business-Consultant-Agent
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory with your keys and settings:

```env
GROQ_API_KEY=your_groq_api_key
OWNER_PASSWORD=your_owner_portal_password

# Telegram Bot
TRAVEL_TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TRAVEL_OWNER_CHAT_ID=your_telegram_numeric_chat_id

# Google Sheets & Gmail (optional for booking approval integrations)
TRAVEL_GOOGLE_SHEET_ID=your_google_sheet_id
TRAVEL_GOOGLE_CREDENTIALS=credentials.json
TRAVEL_GMAIL_ADDRESS=your_gmail_address
TRAVEL_GMAIL_APP_PASSWORD=your_gmail_app_password
TRAVEL_OWNER_EMAIL=owner_email_for_cc
```

**Important:** Never upload your `.env` file or `credentials.json` publicly.

### Step 5: Run in Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The web app will open in your browser, usually at:

```text
http://localhost:8501
```

### Step 6: Run the Telegram Bot

In a separate terminal (with `.venv` activated or using `.venv\Scripts\python.exe`):

```powershell
.\.venv\Scripts\python.exe telegram_bot.py
```

Available Telegram commands:
- `/start` – Welcome message and command overview
- `/packages` – List available tour packages and prices
- `/destinations` – List tourist destinations and attractions
- `/book` – Guided step-by-step booking request
- `/pending` – View pending bookings with Approve/Reject buttons (Owner only)
- `/cancel` – Cancel an active booking flow
- Free-text messages – Chat directly with the AI Travel Business Consultant

## 💬 7. Example User Queries

Users can interact with the agent using questions such as:

**Travel Research**

- Find three popular tourist destinations in Andhra Pradesh.
- Suggest tourist destinations for a 3-day tour package.
- Research tourism opportunities in Araku Valley.

**Tour Package Planning**

- Suggest a 3-day tour package from Rajahmundry.
- Create an itinerary for a family trip to Visakhapatnam.
- Recommend attractions and activities for a weekend tour.

**Financial Analysis**

- Calculate the profit for a package with 20 travelers and a total cost of ₹65,000.
- Calculate the break-even selling price for my tour package.
- Estimate the profit margin when I charge ₹4,000 per person.

**Business Recommendations**

- Suggest marketing strategies for a new travel agency.
- Recommend ways to attract more tourists.
- Identify business opportunities in Andhra Pradesh tourism.

## 🧠 8. How the AI Agent Works

1. The user enters a travel business question through the Streamlit interface.
2. The question is passed to the AI agent.
3. The Groq language model understands the request.
4. LangGraph manages the agent workflow.
5. The agent selects the appropriate tool when required.
6. The selected tool performs research or financial calculations.
7. The results are returned to the AI agent.
8. The agent generates a structured response for the user.

## 🔄 9. Example Financial Calculation

Consider a tour package with the following details:

| Description | Amount |
|---|---:|
| Number of travelers | 20 |
| Total package cost | ₹65,000 |
| Selling price per person | ₹4,000 |
| Total revenue | ₹80,000 |
| Total profit | ₹15,000 |
| Profit margin | 18.75% |

The agent uses its financial calculation tool to calculate these values and present the results in an understandable format.

## 🔐 10. Security and Limitations

- API credentials are stored in the local `.env` file.
- Sensitive files are excluded through `.gitignore`.
- Travel research results depend on the availability and quality of web search results.
- Financial estimates depend on the cost and pricing information provided by the user.
- AI-generated recommendations should be reviewed before making actual business decisions.
- The project requires an internet connection for Groq API access and web research.

## 🔮 11. Future Enhancements

- Advanced competitor tour package comparison.
- Destination popularity and tourism trend analysis.
- Detailed itinerary generation.
- Hotel and transport price comparison.
- Interactive financial dashboards.
- Knowledge retrieval using ChromaDB.
- PDF business report generation.
- Advanced travel business analytics.

## 🏁 12. Conclusion

The **AI Travel Business Consultant Agent** demonstrates how AI agents and tool integration can support the travel and tourism industry.

By combining market research, financial calculations, tour planning, and business recommendations in a single application, the project aims to help travel agencies make smarter and more informed business decisions.

---

**Project Domain:** Travel and Tourism  
**Project Type:** AI Agent / Business Intelligence  
**Developed Using:** Python, Groq, LangChain, LangGraph, and Streamlit