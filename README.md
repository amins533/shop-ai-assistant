# shop-ai-assistant
AI-powered shop assistant using Ollama, MCP, FastAPI and SQLite.
# Shop AI Assistant

An AI-powered shop management application built with Python, Ollama, MCP, FastAPI, and SQLite.

The application allows users to interact with shop data through a local AI assistant. Users can search for products, retrieve product information, perform price calculations, and manage products through natural language.

## Features

- **AI Assistant:** Uses Ollama with the Llama 3.2 model to understand natural-language requests.
- **Graphical User Interface:** Desktop interface built with Tkinter and ttkbootstrap.
- **Product Management:** Create, retrieve, update, and delete products.
- **REST API:** FastAPI provides endpoints for product operations.
- **MCP Integration:** A Model Context Protocol server exposes shop functionality as tools for the AI agent.
- **Database:** SQLite stores product information, including unique product IDs.
- **Confirmation System:** Requires user confirmation before creating, updating, or deleting products.
- **Price Calculations:** Calculates price reductions and other changes without automatically modifying stored data.

## Technologies

- Python 3.12
- Ollama – Llama 3.2
- Model Context Protocol (MCP)
- FastAPI
- SQLite
- Tkinter
- ttkbootstrap
- Requests

## Architecture

```text
User
  |
  v
Tkinter GUI / CLI Agent
  |
  v
Ollama (Llama 3.2)
  |
  v
MCP Client
  |
  v
MCP Server
  |
  v
FastAPI REST API
  |
  v
SQLite Database
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/shop-ai-assistant.git
cd shop-ai-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv env
source env/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Download Ollama from [ollama.com](https://ollama.com/).

Pull the required model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before starting the application.

## Running the Application

The REST API must be running before using the GUI or AI agent.

### 1. Start the API

```bash
python -m uvicorn main:app --reload
```

The API documentation is available at:

http://127.0.0.1:8000/docs

### 2. Start the graphical interface

Open another terminal, activate the virtual environment, and run:

```bash
python gui.py
```

### 3. Optional: Start the CLI agent

```bash
python agent.py
```

## Project Structure

```text
shop-ai-assistant/
│
├── agent.py           # Command-line AI agent
├── gui.py             # Graphical user interface
├── main.py            # FastAPI REST API
├── mcp_server.py      # MCP server and shop tools
├── database.py        # SQLite database setup
├── client.py          # REST API test client
├── ollama_test.py     # Ollama connection test
│
├── requirements.txt   # Python dependencies
├── .gitignore         # Excluded files
└── README.md          # Project documentation
```

## Notes

- Ollama runs locally and uses the Llama 3.2 model.
- The SQLite database is initialized automatically when the API starts.
- Product changes require explicit user confirmation.
- The MCP server is launched automatically by the AI agent.
- The application is intended as a local demonstration project.

## Author

Developed as a personal project to explore local AI agents, tool integration, REST APIs, and database-driven applications.
<img width="1714" height="1460" alt="grafik" src="https://github.com/user-attachments/assets/e007ef25-86f1-4650-abc5-c4009075a79e" />
<img width="692" height="412" alt="grafik" src="https://github.com/user-attachments/assets/211c45e1-ff17-483c-b47f-c0f5e7100645" />

