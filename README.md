# AI-First CRM – HCP Interaction Assistant

An AI-powered Customer Relationship Management (CRM) application that enables pharmaceutical sales representatives to log Healthcare Professional (HCP) interactions using natural language. Instead of manually filling forms, users simply describe an interaction, and an AI agent extracts the required information, stores it in PostgreSQL, and provides intelligent CRM assistance.

---

# Project Overview

This project demonstrates an AI-first workflow where users interact only with an AI assistant to manage HCP interactions.

The application combines modern frontend technologies, FastAPI, LangGraph, Groq LLM, PostgreSQL, and Docker to provide an intelligent CRM experience.

---

# Features

## AI-Controlled Interaction Form

- Natural language interaction logging
- Automatic extraction of structured CRM data
- Read-only interaction form
- No manual form filling required

---

## LangGraph AI Agent

The LangGraph agent intelligently routes user requests to the appropriate tool.

### Tool 1 – Log Interaction

Extracts:

- HCP Name
- Interaction Date
- Meeting Type
- Products Discussed
- Sentiment
- Samples Distributed
- Follow-up Required
- Summary
- Notes

Stores the interaction in PostgreSQL.

Example:

```text
I met Dr. Priya yesterday.
She was interested in CardioPlus.
She requested 5 product samples.
The meeting was positive.
```

---

### Tool 2 – Edit Interaction

Updates only the requested field.

Example:

```text
Change sentiment to Neutral.
```

---

### Tool 3 – HCP History

Retrieves previous interactions.

Example:

```text
Show interaction history.
```

---

### Tool 4 – Next Best Action

Uses Groq LLM to recommend the next sales action.

Example:

```text
What should I do next?
```

---

### Tool 5 – Interaction Summary

Generates professional CRM notes.

Example:

```text
Generate CRM summary.
```

---

# Technology Stack

## Frontend

- React.js
- Redux Toolkit
- Axios
- CSS
- Inter Font

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL

## AI

- LangGraph
- Groq API
- Llama 3.3 70B Versatile

## Database

- PostgreSQL 16

## Containerization

- Docker
- Docker Compose

---

# Architecture

```
React Frontend
        │
        ▼
FastAPI Backend
        │
        ▼
LangGraph Agent
        │
 ┌──────┼─────────────┐
 │      │             │
Log   History    Next Action
 │      │             │
 └──────┴─────────────┘
        │
 PostgreSQL Database
        │
 SQLAlchemy ORM
```

---

# Project Structure

```
ai-first-crm
│
├── frontend/
│   ├── src/
│   ├── components/
│   ├── features/
│   └── store/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── database/
│   │   ├── models/
│   │   └── main.py
│   └── requirements.txt
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
└── README.md
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/<your-username>/ai-first-crm.git
cd ai-first-crm
```

---

## Configure Environment Variables

Create `backend/.env`

```env
APP_NAME=AI-First CRM Backend
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000

DATABASE_URL=postgresql://postgres:postgres@postgres:5432/crm_db

CORS_ORIGINS=*

GROQ_API_KEY=YOUR_GROQ_API_KEY
GROQ_MODEL=llama-3.3-70b-versatile
```

---

## Start Docker Containers

```bash
cd docker

docker-compose up --build
```

This starts:

- PostgreSQL
- FastAPI Backend

---

## Start Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend:

```
http://localhost:5173
```

Backend:

```
http://localhost:8000
```

Swagger:

```
http://localhost:8000/docs
```

---

# AI Workflow

1. User enters natural language.
2. LangGraph determines the intent.
3. Appropriate AI tool is selected.
4. Tool interacts with PostgreSQL.
5. Structured JSON is returned.
6. Redux updates the read-only form automatically.

---

# Screenshots

## Home Screen

![Home](screenshots/home.png)

---

## AI Interaction

![Interaction](screenshots/interaction.png)

---

## Interaction History

![History](screenshots/history.png)

---

## Next Best Action

![Next Best Action](screenshots/next-best-action.png)

---

## CRM Summary

![Summary](screenshots/summary.png)

---

## PostgreSQL Database

![Database](screenshots/database.png)

---

## Docker Containers

![Docker](screenshots/docker.png)

---

## Swagger API

![Swagger](screenshots/swagger.png)

---

# Future Improvements

- Authentication and role-based access
- Voice-to-text interaction logging
- File attachment support
- Analytics dashboard
- Advanced HCP search
- Email follow-up generation
- CI/CD pipeline
- Cloud deployment

---

# Author

**Shruthika Ramesh**

An AI-powered CRM application demonstrating end-to-end integration of React, FastAPI, LangGraph, Groq LLM, PostgreSQL, SQLAlchemy, and Docker.
