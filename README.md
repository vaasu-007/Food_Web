# Food_Web

### Smart Food. Less Waste. More Sharing.

FoodWeb is an intelligent food inventory and surplus donation management platform designed for restaurants, hotels, canteens, supermarkets and NGOs.

It combines inventory management, machine learning-based demand forecasting, expiry risk monitoring and food donation coordination to reduce food waste and improve food resource utilization.

---

## Project Overview

FoodWeb helps businesses make smarter food management decisions by providing:

- Smart food inventory management.
- Machine learning-based demand forecasting.
- Food expiry risk monitoring.
- Purchase recommendations.
- Surplus food donation management.
- NGO coordination and collection tracking.
- Sales recording and analytics.
- Role-based authentication and access control.

## Technology Stack

| Layer            | Technologies                  |
| ---------------- | ----------------------------- |
| Frontend         | React 18, TypeScript, Vite    |
| UI Design        | Tailwind CSS                  |
| Charts           | Recharts                      |
| Backend          | Python, FastAPI               |
| Database         | MySQL                         |
| ORM              | SQLAlchemy                    |
| Migrations       | Alembic                       |
| Machine Learning | Scikit-learn, Pandas          |
| ML Algorithm     | HistGradientBoostingRegressor |
| Authentication   | JWT                           |
| Testing          | Pytest                        |

## Project Architecture

```text
Food_Web/
│
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── hooks/
│   ├── assets/
│   └── App.tsx
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── security/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── ml_models/
│   ├── tests/
│   ├── train_demand.py
│   ├── requirements.txt
│   └── .env
│
├── package.json
├── README.md
└── .gitignore
```

## Core Modules

### 1. Authentication and User Management

- User registration and login.
- JWT-based authentication.
- Role-based access control.
- Admin user verification.

### 2. Inventory Management

- Add and manage food products.
- Track inventory batches.
- Monitor stock availability.
- Record purchases, sales and wastage.
- Track product expiry dates.

### 3. Demand Forecasting

- Forecast food demand for the next seven days.
- Analyze historical sales.
- Estimate future inventory requirements.
- Reduce over-purchasing and food wastage.

### 4. Expiry Risk Monitoring

- Identify products approaching expiry.
- Calculate expiry risk using available product information.
- Support timely inventory decisions.

### 5. Purchase Recommendations

- Analyze consumption rates.
- Recommend purchase quantities.
- Help prevent overstocking and stock shortages.

### 6. Food Donation Management

- Allow businesses to list surplus food.
- Enable NGOs to request available donations.
- Support donation approval and rejection.
- Track food collection status.
- Apply food safety and hygiene verification checks.

### 7. Analytics and Notifications

- Monitor inventory activity.
- Track donation activity.
- Provide operational insights.
- Notify users about relevant events.

## Database Design

Database name: `foodweb_db`

The database contains the following tables:

| Table             | Purpose                      |
| ----------------- | ---------------------------- |
| users             | User accounts                |
| businesses        | Business information         |
| organizations     | NGO and organization details |
| products          | Food product information     |
| inventory_batches | Inventory batch tracking     |
| purchases         | Purchase records             |
| sales             | Sales records                |
| wastage           | Food wastage records         |
| donations         | Surplus food donations       |
| donation_requests | NGO donation requests        |
| collections       | Donation collection tracking |
| notifications     | User notifications           |
| alembic_version   | Database migration tracking  |

## Machine Learning

### Demand Forecasting

FoodWeb uses a HistGradientBoostingRegressor model to forecast food demand over the next seven days.

**Training dataset:** Public YAZ restaurant sales dataset (2013–2015).

**Evaluation metric:** Weighted Absolute Percentage Error (WAPE).

| Forecasting Method   |  WAPE |
| -------------------- | ----: |
| FoodWeb ML Model     | 29.8% |
| 28-Day Average       | 30.7% |
| Same-Weekday Average | 32.5% |

Lower WAPE indicates better forecasting performance.

The current model has shown a modest improvement over simple baseline methods. Further validation using real target-business sales data is required.

When sufficient historical data or a trained model is unavailable, the API falls back to a moving-average forecasting method.

### Model Training

Minimum recommended history: 112 days of daily sales for one product.

Required CSV columns:

```text
product_id
sale_date
quantity_sold
```

Training command:

```powershell
python train_demand.py --csv sales.csv
```

## Getting Started

### Prerequisites

- Python 3.12
- Node.js LTS
- MySQL Server
- Git

### 1. Clone the Repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL

cd Food_Web
```

### 2. Configure MySQL

Create the database:

```sql
CREATE DATABASE foodweb_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 3. Configure Environment Variables

Create `backend/.env`:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/foodweb_db

SECRET_KEY=YOUR_LONG_RANDOM_SECRET_KEY
```

Never commit `.env` or expose database credentials.

### 4. Install Backend Dependencies

```powershell
cd backend

py -3.12 -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

### 5. Run Database Migrations

```powershell
alembic upgrade head
```

### 6. Start FastAPI Backend

```powershell
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Start React Frontend

Open a second terminal in the project root:

```powershell
npm install

npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Endpoints

| Module          | Endpoint                 |
| --------------- | ------------------------ |
| Authentication  | `/api/auth/register`   |
| Authentication  | `/api/auth/login`      |
| User Profile    | `/api/auth/me`         |
| Admin           | `/api/admin/users`     |
| Inventory       | `/api/inventory`       |
| Predictions     | `/api/predictions`     |
| Recommendations | `/api/recommendations` |
| Donations       | `/api/donations`       |
| Analytics       | `/api/analytics`       |
| Notifications   | `/api/notifications`   |

Refer to the FastAPI OpenAPI documentation for the actual request and response schemas.

## Testing

Run the backend test suite:

```powershell
cd backend

python -m pytest -v
```

Current baseline verification:

- Health check: Passed.
- Inventory CRUD and RBAC: Passed.
- Donation safety and workflow: Passed.
- Prediction mock flags: Passed.

**Note:** These tests do not independently establish that every production MySQL workflow or frontend integration is verified.

## Project Development Status

| Module                      | Current Status    |
| --------------------------- | ----------------- |
| FastAPI Backend             | Implemented       |
| MySQL Database              | Configured        |
| Database Migrations         | Created           |
| Authentication              | Implemented       |
| Inventory API               | Implemented       |
| Donation API                | Implemented       |
| Demand Forecasting          | Implemented       |
| Expiry Risk                 | Implemented       |
| Purchase Recommendations    | Implemented       |
| Analytics API               | Implemented       |
| Notifications API           | Implemented       |
| React Frontend              | Under Integration |
| Complete End-to-End Testing | Pending           |

## Future Enhancements

- Real-time inventory synchronization.
- Complete frontend and backend integration.
- Advanced food expiry prediction.
- Improved demand forecasting using business-specific data.
- Automated purchase recommendations.
- NGO and donor location-based matching.
- Advanced analytics dashboards.
- Production deployment and monitoring.

## Disclaimer

FoodWeb's demand forecasts and expiry risk scores are estimates intended to support operational decisions. They do not constitute food safety certification. All donated food must undergo appropriate food safety checks before distribution.

---

**FoodWeb – Smart Food. Less Waste. More Sharing.**
