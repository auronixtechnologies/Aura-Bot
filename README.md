# College AI Chatbot SaaS

A multi-tenant Chatbot platform designed specifically for educational institutions. This platform allows a central administrator to manage multiple college "tenants," each with their own isolated data and subdomains.

## 🚀 Quick Start

### 1. Infrastructure (Docker)
Ensure Docker is running, then start the database and cache services:
```bash
docker-compose up -d
```

### 2. Backend Setup
Navigate to the `backend` directory and set up the environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

**Database Seeding:**
Initialize the database with the default Superadmin credentials:
```bash
python seed.py
```
*   **Username:** `Admin`
*   **Password:** `Aura@123`

**Run Backend:**
```bash
python main.py
```

**Run Celery Workers (For Async Document Ingestion & Chunking):**
Navigate to the `backend` directory, activate the virtual environment, and run:
```bash
celery -A workers.celery_app worker --loglevel=info -P solo
```

### 3. Frontend Setup
Navigate to the `frontend` directory and start the dev server:
```bash
cd frontend
npm install
npm run dev
```

---

## 🗄️ Database Management

### Accessing the Database (Postgres)
To interact directly with the database via the terminal, use the following Docker command:

```bash
docker exec -it chatbot_db psql -U postgres -d chatbot
```

**Common SQL Commands:**
- List all tenants: `SELECT * FROM tenants;`
- List all users: `SELECT * FROM users;`
- Toggle tenant status: `UPDATE tenants SET is_active = true WHERE subdomain = 'stanford';`

### Database Credentials (.env)
The system uses the following default credentials (configured in `backend/.env`):
- **User:** `postgres`
- **Password:** `password`
- **Database:** `chatbot`
- **Host:** `127.0.0.1`
- **Port:** `5432`

---

## 🏗️ Architecture

- **Backend:** FastAPI (Python)
- **Frontend:** React 19 + Vite + Tailwind CSS v4
- **Database:** PostgreSQL 16 (with pgvector for future AI capabilities)
- **Cache:** Redis 7
- **Styling:** Modern dark/light mode via CSS variables & HSL colors

## 🛠️ Project Phases
- [x] **Phase 1:** Superadmin Foundation & Multi-tenant Architecture.
- [x] **Phase 2:** Tenant Onboarding & Management (Add/Delete Colleges).
- [ ] **Phase 3:** Subdomain-based Routing & Tenant isolation.
- [ ] **Phase 4:** Chatbot Knowledge Base & Integration.
