# Automotive DMS Synthetic Data Engine (GenAI-Powered)

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75C2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E23337?style=for-the-badge&logo=pydantic&logoColor=white)
![Anaconda](https://img.shields.io/badge/Anaconda-%2344A833.svg?style=for-the-badge&logo=anaconda&logoColor=white)
![Git](https://img.shields.io/badge/git-%23F05033.svg?style=for-the-badge&logo=git&logoColor=white)

An enterprise-grade, high-performance synthetic data generation engine built with **FastAPI** and **Gemini 3.5 Flash**. This service simulates production-grade API payloads matching the distinct structural formatting styles of the top three US Automotive Dealer Management Systems (DMS): **CDK Global (Fortellis style)**, **Reynolds & Reynolds (Mainframe style)**, and **Dealertrack (REST API style)**.

This engine functions as a decoupled, standalone component designed to feed realistic daily transaction cycles (Sales, Service, and Customer profiles) directly into downstream Big Data Pipelines and Databricks Medallion Architectures. All generated vehicles are mapped exclusively to the **Toyota** vehicle matrix.

---

## 🚀 Key Architectural Features

* **Modular Provider Subsystems:** Isolated generation modules (`cdk_sales`, `cdk_service`, `cdk_customer`, `reynolds`, `dealertrack`) abstracted behind a clean package architecture using `__init__.py`.
* **Structured GenAI Context:** Leverages the modern `google-genai` SDK and Pydantic models to force **Gemini 3.5 Flash** to return deterministic, type-safe structural layouts tracking complex automotive workflows (such as mechanics diagnoses, customer complaints, and vehicle sales negotiations).
* **Automated Data Standardizations:** Features strict 10-digit telephone masking `(XXX) XXX-XXXX` and automated nested financial math logic (parts + labor + tax computation) ensuring data readiness for future warehouse entity resolution.

---

## 🛠️ Tech Stack & Libraries

* **Core Framework:** `FastAPI` (Asynchronous Python Web App Lifecycle)
* **ASGI Server Worker:** `Uvicorn` (High-performance production HTTP server wrapper)
* **LLM Engine Infrastructure:** `google-genai` (Modern unified SDK supporting Gemini 3.5 Flash)
* **Data Mocking & Constraints:** `Pydantic v2` (Strict runtime type verification) & `Faker` (Localized mock data string provider)
* **Environment Configuration:** `python-dotenv` (Decoupled system variable management)

---

## ⚙️ Local Installation & Setup

### 1. Clone and Navigate to the Repository
```bash
git clone <your-github-repo-url>
cd dms-datagenerator-api

2. Configure Your Conda Environment
Bash
conda create --name dms-data-api python=3.10 -y
conda activate dms-data-api
3. Install Required Dependencies
Bash
pip install -r requirements.txt
4. Setup Secrets & Environment Variables
Create a .env file at the root level of the project:

Code snippet
GEMINI_API_KEY=your_actual_gemini_api_key_here
🏎️ Running the Server
Boot up the local Uvicorn deployment worker with auto-reload toggled on:

Bash
uvicorn main:app --reload
The server will initialize at http://127.0.0.1:8000.

📊 API Endpoint Matrix
Interactive Documentation Gateway
Access the auto-generated Swagger UI to map and execute live query payloads instantly:

Swagger UI Documentation: http://127.0.0.1:8000/docs

Query Routing Parameters
Generate CDK Customer Profile:
GET /api/v1/generate?dms=cdk&endpoint=customer

Generate CDK Service Repair Invoice:
GET /api/v1/generate?dms=cdk&endpoint=service

Generate CDK Sales Deal Record:
GET /api/v1/generate?dms=cdk&endpoint=sales

Generate Unified Reynolds & Reynolds Record:
GET /api/v1/generate?dms=reynolds

Generate Unified Dealertrack REST Record:
GET /api/v1/generate?dms=dealertrack
```

Deployed on render.com

testing:
```
https://genai-automotive-dms-simulator.onrender.com/api/v1/generate?dms=cdk&dealerId=143
```