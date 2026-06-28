# College Fee & Scholarship Discovery Agent

A multi-agent AI application designed to help students discover, check eligibility for, and compile required documents for Indian college fees and scholarships. 

The system leverages a **Multi-Agent Orchestrator** using **Agent-to-Agent (A2A)** protocols for dynamic behavior shifting and standardizes database operations using the **Model Context Protocol (MCP)**.

---

## 🌟 Features
* **Interactive Chat Interface**: Converse with specialized agents that guide you through your profile setup, scholarship search, and document check-ups.
* **Autonomous Profile Collector**: Collects academic grades (CGPA), financial status (annual income), state of domicile, and candidate category.
* **Smart Scholarship Eligibility Engine**: Filters, ranks, and matches scholarships based on dynamic demographic and performance criteria.
* **Compliance & Document Advisor**: Evaluates missing documents, lists compliance requirements, and provides step-by-step instructions (e.g., Tahsildar-signed income certificate vs. basic pay slips).
* **Persistent Long-Term Memory**: Remembers your preferences, career goals, and changes across chat sessions to avoid redundant questions.

---

## 🏗️ System Architecture

The application is split into a **Vite/React frontend** and a **FastAPI backend**. The core intelligence layer is modeled as a state machine using specialized agents:

```mermaid
graph TD
    User[User Chat Input] --> Orchestrator[A2A Orchestrator]
    Orchestrator -->|Profile Complete < 100%| Collector[Profile Collector Agent]
    Orchestrator -->|Profile Complete / Search Intent| Finder[Scholarship Finder Agent]
    Orchestrator -->|Document & Applicaton Questions| Advisor[Advisor Agent]
    
    Collector & Finder & Advisor -->|Model Context Protocol| MCPServer[FastMCP Server]
    MCPServer -->|Read/Write Profile| DB[(SQLite Database)]
    MCPServer -->|Read/Write Semantic Memory| DB
    MCPServer -->|Query Scholarships| DB
```

### 1. Agent-to-Agent (A2A) Coordination
Coordinated dynamically by the `A2AOrchestrator` based on user messages and profile state metrics:
* **Profile Collector Agent**: Gathers demographic, academic, and financial variables.
* **Scholarship Finder Agent**: Interrogates the database for matching scholarships and details matching/missing criteria.
* **Advisor Agent**: Checks compliance rules for documents and details application step guidelines.

### 2. Model Context Protocol (MCP)
Powered by `FastMCP`, allowing the LLM (Gemini 2.5 Flash) to call python functions as structured tools seamlessly:
* `get_student_profile` / `save_student_profile`
* `get_student_memories` / `save_student_memory` / `delete_student_memory`
* `search_scholarships` / `get_scholarship_details`

---

## 🛠️ Tech Stack

### Backend
* **Runtime**: Python 3.10+
* **Framework**: FastAPI (Asynchronous API, Native OpenAPI Generation)
* **Database**: SQLite (SQLAlchemy ORM)
* **AI Model**: Google Gemini (via `google-genai` SDK)
* **Security**: JWT stateless authentication, bcrypt password hashing

### Frontend
* **Build Tool**: Vite
* **Library**: React 19
* **Icons**: Lucide React
* **Styling**: Vanilla CSS

---

## 📁 Project Structure

```text
Capstone Project/
├── backend/
│   ├── app/
│   │   ├── agents/          # Agent implementation & Orchestrator (A2A)
│   │   ├── db/              # Database models, connection, and seed scripts
│   │   ├── mcp/             # FastMCP tool declarations
│   │   ├── routers/         # Auth, profile, and chat endpoints
│   │   ├── utils/           # Security helper functions (JWT/hashing)
│   │   └── main.py          # FastAPI Application entrypoint
│   ├── .env                 # API keys & Configuration (locally excluded)
│   ├── requirements.txt     # Python Dependencies
│   └── skill.md             # Long-term memory & anti-hallucination guidelines
│
├── frontend/
│   ├── src/
│   │   ├── assets/          # Static assets
│   │   ├── api.js           # Fetch configuration wrapper
│   │   ├── App.jsx          # React Main application UI
│   │   ├── index.css        # Core styles
│   │   └── main.jsx         # React Entry point
│   ├── index.html
│   ├── package.json         # Node Dependencies
│   └── vite.config.js       # Vite configuration
│
└── .gitignore               # Root git ignore patterns
```

---

## 🚀 Setup & Installation

### Prerequisite
Ensure you have **Python 3.10+** and **Node.js (v18+)** installed.

### 1. Backend Setup
1. Open a terminal and navigate to the backend folder:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file inside the `backend` folder and add your Gemini API Key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   DATABASE_URL=sqlite:///./college_agent.db
   SECRET_KEY=generate_a_secure_jwt_secret_key_here
   LLM_PROVIDER=gemini
   ```

### 2. Frontend Setup
1. Open a second terminal window or navigate to the frontend folder:
   ```bash
   cd ../frontend
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```

---

## 🏃 Running the Application

### Option A: Running separately (Manual)
* **Backend**: Run this from the `backend` directory:
  ```bash
  python -m app.main
  ```
  *The backend API will run at http://localhost:8000.*

* **Frontend**: Run this from the `frontend` directory:
  ```bash
  npm run dev
  ```
  *The frontend app will run at http://localhost:5173.*

### Option B: Running both together (Windows PowerShell)
From the root project folder, you can run this single command to spin up both servers in their own background windows:
```powershell
Start-Process powershell -ArgumentList "-NoExit", "-Command", "python -m app.main" -WorkingDirectory "backend"; Start-Process powershell -ArgumentList "-NoExit", "-Command", "npm run dev" -WorkingDirectory "frontend"
```

---

## 🧪 Testing

### Test Credentials
You can log in to the web interface directly using the default test account:
* **Email**: `new_student_test@example.com`
* **Password**: `password123`

### Automated Integration Script
You can test the entire agentic pipeline (registration, profile collection, scholarship lookup, and advisory chat) by running the local API test script:
```bash
python -m venv venv
# Make sure requests is installed: pip install requests
python .gemini/antigravity-ide/scratch/test_api.py
```
