# CBR Alcohol Backend

![Python](https://img.shields.io/badge/Python-3.12.10-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red.svg)
![Alembic](https://img.shields.io/badge/Alembic-Migrations-orange.svg)
![MySQL](https://img.shields.io/badge/MySQL-Database-blue.svg)
![License](https://img.shields.io/badge/License-Academic-green.svg)

Backend service for a **Case-Based Reasoning (CBR) Alcohol Prediction System** built using **FastAPI**, **SQLAlchemy**, **Alembic**, and **Machine Learning** utilities.

This project provides:
- Alcohol risk diagnosis endpoint
- Dataset preprocessing pipeline
- Case Base management
- Dynamic K evaluation
- Machine learning utilities
- Database migration support using Alembic

---

# Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Pre-requirements](#pre-requirements)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Database Migration](#database-migration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Development Workflow](#development-workflow)
- [Common Alembic Commands](#common-alembic-commands)
- [Troubleshooting](#troubleshooting)
- [Contributors](#contributors)

---

# Features

- FastAPI REST API
- SQLAlchemy ORM
- Alembic Database Migration
- Machine Learning preprocessing
- KNN & Cosine Similarity
- Dataset upload & preprocessing
- Dynamic K evaluation
- MySQL database support
- Environment variable configuration

---

# Tech Stack

| Technology | Description |
|---|---|
| Python 3.12.10 | Main programming language |
| FastAPI | Backend framework |
| SQLAlchemy | ORM |
| Alembic | Database migration |
| MySQL | Database |
| Scikit-Learn | Machine learning |
| Pandas | Data processing |
| NumPy | Numerical computing |

---

# Project Structure

```bash
cbr-alcohol-backend/
│
├── alembic/                    # Database migration configuration
│   ├── versions/               # Migration files
│   └── env.py                  # Alembic environment configuration
│
├── app/                        # Main application directory
│   ├── __init__.py
│   ├── main.py                 # FastAPI entry point
│   │
│   ├── api/                    # API routes/endpoints
│   │   ├── __init__.py
│   │   ├── public.py
│   │   ├── admin_dataset.py
│   │   ├── admin_casebase.py
│   │   └── admin_eval.py
│   │
│   ├── core/                   # Core configuration
│   │   ├── __init__.py
│   │   └── config.py
│   │
│   ├── database/               # Database connection setup
│   │   ├── __init__.py
│   │   └── session.py
│   │
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── dataset.py
│   │   ├── case_base.py
│   │   └── diagnosis.py
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── case_base_schema.py
│   │   └── diagnosis_schema.py
│   │
│   └── services/               # Business logic
│       ├── __init__.py
│       ├── ml_pipeline.py
│       ├── cbr_engine.py
│       └── evaluation.py
│
├── requirements.txt
├── alembic.ini
├── .env.example
└── README.md
```

---

# Pre-requirements

Before starting, make sure the following software is installed on your machine:

- Python 3.12.10
- pip
- MySQL Server
- Git

Check installation:

```bash
python --version
pip --version
mysql --version
git --version
```

---

# Installation

## 1. Clone Repository

```bash
git clone https://github.com/naufal-dzaki/cbr-alcohol-backend.git
```

## 2. Enter Project Directory

```bash
cd cbr-alcohol-backend
```

---

# Virtual Environment Setup

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Configuration

## Duplicate `.env.example`

### Windows

```bash
copy .env.example .env
```

### Linux / macOS

```bash
cp .env.example .env
```

---

## Configure `.env`

Example:

```env
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=cbr_alcohol
```

Adjust the values according to your local MySQL configuration.

---

# Database Migration

This project uses **Alembic** for database version control and migration management.

---

## Generate Migration

Run this command after modifying models:

```bash
alembic revision --autogenerate -m "your migration message"
```

Example:

```bash
alembic revision --autogenerate -m "create diagnosis table"
```

---

## Apply Migration

```bash
alembic upgrade head
```

This command will apply all latest migrations to the database.

---

## Rollback Migration

Rollback 1 migration:

```bash
alembic downgrade -1
```

Rollback to specific revision:

```bash
alembic downgrade <revision_id>
```

---

## Check Current Migration

```bash
alembic current
```

---

## View Migration History

```bash
alembic history
```

---

# Running the Application

Run FastAPI development server:

```bash
uvicorn app.main:app --reload
```

Server will run at:

```txt
http://127.0.0.1:8000
```

---

# API Documentation

FastAPI automatically generates interactive API documentation.

## Swagger UI

```txt
http://127.0.0.1:8000/docs
```

---

## ReDoc

```txt
http://127.0.0.1:8000/redoc
```

---

# Development Workflow

## Initial Setup

```bash
git clone https://github.com/naufal-dzaki/cbr-alcohol-backend.git

cd cbr-alcohol-backend

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

copy .env.example .env

alembic upgrade head

uvicorn app.main:app --reload
```

---

## After Updating Database Models

1. Modify SQLAlchemy models
2. Generate migration

```bash
alembic revision --autogenerate -m "update table"
```

3. Apply migration

```bash
alembic upgrade head
```

---

# Common Alembic Commands

| Command | Description |
|---|---|
| `alembic revision --autogenerate -m "message"` | Generate migration |
| `alembic upgrade head` | Apply latest migration |
| `alembic downgrade -1` | Rollback 1 migration |
| `alembic current` | Show current migration |
| `alembic history` | Show migration history |

---

# Troubleshooting

## MySQL Connection Error

Make sure:
- MySQL server is running
- Database already exists
- `.env` configuration is correct

---

## ModuleNotFoundError

Try reinstalling dependencies:

```bash
pip install -r requirements.txt
```

---

## Alembic Empty Migration

Ensure all models are imported inside:

```python
alembic/env.py
```

Example:

```python
from app.models import dataset
from app.models import case_base
from app.models import diagnosis
```

---

# License

This project is intended for academic and educational purposes.
