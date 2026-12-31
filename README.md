# DataPilot AI 🤖

### Ask Your Business Data in Simple English

DataPilot AI is an AI-powered Business Intelligence application that allows users to ask questions about business data using natural language.

Instead of manually writing SQL queries, users can ask questions in simple English. The application retrieves relevant database knowledge, generates SQL queries, executes them against SQL Server, and provides meaningful business insights.

## 🚀 Key Features

- **Natural Language to SQL:** Convert English questions into SQL queries.
- **Advanced Hybrid RAG:** Combines semantic search and keyword search.
- **BGE Base Embeddings:** Uses BAAI/bge-base-en-v1.5 for semantic retrieval.
- **Cross-Encoder Reranking:** Improves the relevance of retrieved knowledge.
- **LangGraph Workflow:** Coordinates the AI query-processing workflow.
- **SQL Validation:** Validates generated SQL before execution.
- **Live Database Integration:** Retrieves actual records from SQL Server.
- **AI-Powered Answers:** Explains database results in simple English.
- **Dataset Explorer:** Explore available database tables and sample records.
- **Streamlit Interface:** Interactive web-based chat application.

## 🏗️ Project Architecture

```text
User Question
     |
     v
Streamlit Frontend
     |
     v
LangGraph Workflow
     |
     v
Hybrid RAG Retrieval
  |              |
Semantic       BM25
Search         Search
  |              |
  +------ RRF ---+
         |
         v
Cross-Encoder Reranking
         |
         v
Gemini LLM
         |
         v
SQL Generation
         |
         v
SQL Validation
         |
         v
SQL Server Database
         |
         v
Business Answer Generation
         |
         v
Final Answer + SQL Explanation
```

## 📸 Application Screenshots

### DataPilot AI – Application Interface

![DataPilot AI Screenshot 1](screenshot/Screenshot%202026-12-31%20122453.png)

### Business Question and AI Response

![DataPilot AI Screenshot 2](screenshot/Screenshot%202026-12-31%20123318.png)

### DataPilot AI – Database Analysis

![DataPilot AI Screenshot 3](screenshot/Screenshot%202026-12-31%20135543.png)

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python |
| LLM | Google Gemini |
| LLM Framework | LangChain |
| Agent Workflow | LangGraph |
| RAG | Advanced Hybrid RAG |
| Embeddings | BAAI/bge-base-en-v1.5 |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Reranking | Cross-Encoder |
| Database | Microsoft SQL Server |
| Database Connection | PyODBC |
| Frontend | Streamlit |
| Version Control | Git and GitHub |

## 📂 Project Structure

```text
DataPilot_AI/
│
├── agent/
├── config/
├── database/
├── knowledge/
├── llm/
├── prompts/
├── rag/
│
├── app.py
├── requirements.txt
├── test_answer.py
├── test_validator.py
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sathyanarayanan-B/DataPilot-AI.git
cd DataPilot-AI
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 4. Configure SQL Server

Make sure SQL Server is installed and running.

Configure your database connection in:

```text
database/connection.py
```

The project currently uses the `DataWarehouseAnalytics` database.

### 5. Run the application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 💡 Example Business Questions

- Which product generated the highest revenue?
- What is the total revenue?
- Which country has the most customers?
- What is the average selling price?
- Which five product categories generate the most revenue?

## 🎯 Project Objective

The objective of DataPilot AI is to make business data analysis easier by combining Large Language Models, Retrieval-Augmented Generation, intelligent workflow orchestration, and SQL databases.

Users can interact with their business data without needing to manually write SQL queries.

## 👨‍💻 Developer

**Sathyanarayanan B**

GitHub: https://github.com/Sathyanarayanan-B

---

*DataPilot AI – Turning Natural Language into Business Intelligence.*