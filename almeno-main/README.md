# 🏦 Alemeno Credit Approval System

A Django-based web application for automating and managing **credit/loan approval** workflows.  
This system evaluates customer data, processes loan applications, and supports asynchronous operations using **Celery** and **Redis**.  

---

## 🚀 Features

- 📊 Customer and loan data ingestion from Excel files  
- 🧠 Automated credit approval logic  
- ⚙️ Background task handling using Celery  
- 🐳 Containerized setup with Docker & Docker Compose  
- 🧾 REST API endpoints for managing customer and loan data  
- 🔐 Modular and scalable Django project structure  

---

## 🧰 Tech Stack

| Component | Technology |
|------------|-------------|
| Backend | Django (Python) |
| Task Queue | Celery |
| Message Broker | Redis |
| Database | SQLite / PostgreSQL (configurable) |
| Deployment | Docker, Docker Compose |
| Data Source | Excel files (`customer_data.xlsx`, `loan_data.xlsx`) |

---

## 📦 Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/kushwaha-sanjay-2004/Alemeno-Credit-Approval-System-Task.git
cd Alemeno-Credit-Approval-System-Task/credit_approvalSystem
```

### 2️⃣ Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate   # On Linux/Mac
venv\Scripts\activate      # On Windows
```

### 3️⃣ Install dependencies
```bash
pip install -r requirement.txt
```

### 4️⃣ Apply migrations
```bash
python manage.py migrate
```

### 5️⃣ Load initial data
```bash
python manage.py ingest_initial_data
```

### 6️⃣ Run the development server
```bash
python manage.py runserver
```

Then open the app in your browser at:  
👉 `http://127.0.0.1:8000/`

---

## 🐳 Docker Setup

Run the application in containers with a single command:
```bash
docker-compose up --build
```

This automatically sets up:
- Django backend  
- Redis for Celery  
- Worker and scheduler services  

---

## ⚙️ Environment Variables

You can configure these in a `.env` file:
```
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
REDIS_URL=redis://redis:6379/0
```

---

## 📬 API Endpoints (Examples)

| Method | Endpoint | Description |
|--------|-----------|-------------|
| GET | `/api/customers/` | List all customers |
| POST | `/api/customers/` | Add new customer |
| GET | `/api/loans/` | List all loans |
| POST | `/api/loans/approve/` | Approve a loan application |

---

## 🧑‍💻 Project Structure
```
credit_approvalSystem/
│
├── credit_app/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── tasks.py
│   ├── urls.py
│   └── management/commands/
│       └── ingest_initial_data.py
│
├── credit_approvalSystem/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
│
├── Dockerfile
├── docker-compose.yml
├── requirement.txt
├── customer_data.xlsx
├── loan_data.xlsx
└── manage.py
```

---

## 📈 Future Improvements
- Integrate a Machine Learning model for risk prediction  
- Add authentication and user roles  
- Include frontend dashboard with React or Vue  
- Improve validation and reporting  

---

## 🧑‍🏫 Author
**Sanjay Kushwaha**  
🔗 [GitHub Profile](https://github.com/kushwaha-sanjay-2004)
