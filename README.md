# Mini ERP Management System

A portfolio-ready ERP starter built with **Python, FastAPI, SQLAlchemy, SQLite, Jinja2 and vanilla JavaScript**.

## Modules
- Dashboard KPIs: products, customers, suppliers, orders, revenue and low-stock items
- Product and inventory management
- Customer and supplier directory
- Sales order creation and lifecycle (pending, completed, cancelled)
- Stock deduction on completion and stock restoration on cancellation
- Inventory movement ledger
- REST APIs and interactive Swagger docs

## Requirements
- Python 3.11+
- Windows 10/11, macOS or Linux
- Optional: Docker Desktop

## Windows setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Seed sample data
The application seeds demo products, customers and suppliers on first startup. To load more sample inventory, use the API:
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/seed
```

## Run tests
```powershell
pytest -v
```

## Docker
```powershell
docker compose up --build
```

## Main API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Dashboard KPIs |
| GET/POST | `/api/products` | List/create products |
| GET/POST | `/api/customers` | List/create customers |
| GET/POST | `/api/suppliers` | List/create suppliers |
| GET/POST | `/api/orders` | List/create sales orders |
| POST | `/api/orders/{id}/complete` | Complete order and deduct stock |
| POST | `/api/orders/{id}/cancel` | Cancel order and restore stock |
| GET | `/api/inventory/movements` | Stock movement ledger |
| POST | `/api/seed` | Add demo data if database is empty |

## Business rules
- Product SKU must be unique.
- New orders require an existing customer and sufficient available stock.
- Completing an order deducts each line's quantity from inventory.
- Cancelling a completed order restores its quantities.
- Repeating complete/cancel operations is rejected to prevent duplicate stock movements.
- The demo uses SQLite and a simple single-user workflow. Add authentication, role-based access, audit hardening, database migrations and concurrency controls before production use.


