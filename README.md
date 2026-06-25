# AI-Powered Automated Question Paper Generator

> **Two backends available — choose one:**
> - 🟢 **Flask / Python** (`app.py`) — uses SQLite, ReportLab, python-docx
> - 🟡 **Node.js / Express** (`server/index.js`) — uses MongoDB, PDFKit, docx
>
> Both backends expose the **same REST API** and work with the same React frontend.

A full-stack web application for educational institutions to automatically generate balanced, curriculum-aligned examination papers using AI/LLM capabilities.

## 🚀 Features

| Feature | Description |
|---|---|
| **AI Question Generation** | Uses OpenAI GPT to create questions from syllabus topics; falls back to smart templates |
| **Question Bank** | 15+ pre-loaded questions with full CRUD, search, and filtering |
| **Paper Generator** | Multi-step wizard: subject → sections → generate → export |
| **Bloom's Taxonomy** | Every question tagged with Remember/Understand/Apply/Analyze/Evaluate/Create |
| **Difficulty Levels** | Easy / Medium / Hard with marks distribution |
| **Question Types** | MCQ, Short Answer, Long Answer, Case Study, Numerical |
| **PDF Export** | Professional formatted exam paper + answer key |
| **Word Export** | Editable `.docx` with full formatting |
| **Role-based Access** | Admin (full access) + Faculty (generate/manage) |
| **Dashboard** | Live charts: difficulty distribution, Bloom's coverage, papers per subject |
| **MongoDB Ready** | Works with MongoDB; falls back to in-memory demo data |

## 📁 Project Structure

```
edu-ibm/
├── server/
│   ├── index.js               # Express server entry
│   ├── middleware/auth.js      # JWT auth middleware
│   ├── models/                 # Mongoose schemas (User, Subject, Question, Paper)
│   ├── routes/                 # REST API routes
│   │   ├── auth.js             # Login / register / me
│   │   ├── subjects.js         # CRUD subjects
│   │   ├── questions.js        # CRUD question bank
│   │   ├── papers.js           # CRUD question papers
│   │   ├── generate.js         # AI paper + question generation
│   │   ├── export.js           # PDF + Word export
│   │   └── dashboard.js        # Stats endpoint
│   └── services/
│       ├── aiService.js        # OpenAI + template generation
│       ├── pdfService.js       # PDFKit paper rendering
│       └── wordService.js      # docx paper rendering
├── client/                    # React 18 frontend
│   ├── src/
│   │   ├── App.js             # Router + auth guards
│   │   ├── api.js             # Axios client
│   │   ├── context/           # Auth + Toast contexts
│   │   ├── components/Layout.js
│   │   └── pages/
│   │       ├── Login.js
│   │       ├── Dashboard.js
│   │       ├── Questions.js
│   │       ├── Papers.js
│   │       ├── PaperView.js
│   │       ├── GeneratePaper.js
│   │       ├── GenerateQuestions.js
│   │       ├── Subjects.js
│   │       └── Users.js
└── package.json
```

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.10+ **or** Node.js 18+
- OpenAI API Key (optional — uses template fallback without it)

---

### 🐍 Option A — Flask / Python (recommended)

#### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

#### 2. Configure environment
```bash
copy .env.example .env
```
Edit `.env` — the important keys:
```env
PORT=5000
JWT_SECRET=your_super_secret_key_here
OPENAI_API_KEY=sk-...          # optional
DATABASE_URL=sqlite:///qpgenerator.db   # default SQLite
CLIENT_URL=http://localhost:3000
```

#### 3. Run the Flask server
```bash
python app.py
```
The server auto-creates the SQLite database and seeds all demo data on first run.

#### 4. Run the React frontend (separate terminal)
```bash
cd client
npm install
npm start
```

---

### 🟡 Option B — Node.js / Express

#### 1. Install dependencies
```bash
npm install
cd client && npm install && cd ..
```

#### 2. Configure environment
```bash
copy .env.example .env
```
```env
PORT=5000
MONGODB_URI=mongodb://localhost:27017/qpgenerator
JWT_SECRET=your_super_secret_key_here
OPENAI_API_KEY=sk-...
NODE_ENV=development
CLIENT_URL=http://localhost:3000
```

#### 3. Run both together
```bash
npm run dev
```

Or separately:
```bash
npm run dev:server    # Backend on :5000
npm run dev:client    # Frontend on :3000
```

---

### 5. Access the App

Open **http://localhost:3000**

**Demo Login Credentials:**

| Role | Email | Password |
|---|---|---|
| Admin | admin@university.edu | password |
| Faculty | faculty@university.edu | password |

## 📖 Usage Guide

### Generate a Question Paper

1. Navigate to **✨ Generate Paper**
2. **Step 1** — Select subject, exam type, duration, title
3. **Step 2** — Build sections with difficulty/type/Bloom's criteria per row
4. Click **🚀 Generate** — system picks from question bank (+ AI fill if enabled)
5. **Step 3** — View, download PDF, download Word, or export Answer Key

### AI Question Generation

1. Go to **🤖 AI Generate Questions**
2. Select subject, unit, topic
3. Choose type, difficulty, Bloom's level, count
4. Click **Generate** — AI creates tailored questions
5. Review, select desired questions, click **💾 Save to Bank**

### Export Options

| Button | Output |
|---|---|
| 📄 PDF | Formatted exam paper (no answers) |
| 📝 Word | Editable .docx exam paper |
| 🔑 Answer Key PDF | Paper with correct answers highlighted |

## 🤖 AI Configuration

The system has **two modes**:

**With OpenAI API Key** (`OPENAI_API_KEY` in `.env`):
- Uses GPT-3.5-turbo to generate context-aware questions
- Questions are specific to the syllabus topic provided

**Without API Key (Template Mode)**:
- Generates questions using intelligent templates
- Templates vary by Bloom's level and question type
- Fully functional for demonstration

## 📊 Pre-loaded Demo Data

3 subjects with full syllabi:
- **CS301** — Data Structures & Algorithms (5 units, 14+ questions)
- **CS302** — Database Management Systems (5 units, 3+ questions)
- **CS303** — Operating Systems (5 units, 3+ questions)

## 🗄️ Database

- **MongoDB** — Full persistence when available
- **In-memory fallback** — Works without MongoDB for demo/testing
- Collections: `users`, `subjects`, `questions`, `papers`

## 🔐 Role Permissions

| Feature | Faculty | Admin |
|---|---|---|
| View Dashboard | ✅ | ✅ |
| Question Bank | ✅ | ✅ |
| Generate Papers | ✅ | ✅ |
| AI Generation | ✅ | ✅ |
| Subjects CRUD | ✅ | ✅ |
| Approve Papers | ❌ | ✅ |
| Manage Users | ❌ | ✅ |

## 🏗️ Tech Stack

**Backend:** Node.js, Express, MongoDB/Mongoose, JWT, PDFKit, docx, OpenAI SDK  
**Frontend:** React 18, React Router 6, Recharts, Axios  
**Export:** PDFKit (PDF), docx library (Word)
