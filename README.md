# TwinCity AI – Smart City Digital Twin Simulator

## 1. Project Title

**TwinCity AI – Smart City Digital Twin Simulator**

## 2. Project Description

TwinCity AI is a full-stack smart city digital twin simulation platform that helps monitor and analyze urban conditions through an interactive dashboard.

The application combines frontend technologies, a Python FastAPI backend, Supabase PostgreSQL database, and Machine Learning to simulate city traffic, monitor different city zones, generate alerts, visualize analytics, and predict traffic volume.

The system demonstrates how Full Stack Development, Artificial Intelligence, Machine Learning, and cloud database technologies can work together in a smart city environment.

## 3. Problem Statement

Modern cities face challenges such as traffic congestion, increasing pollution, inefficient energy consumption, and difficulty monitoring urban conditions.

Traditional monitoring systems may not provide an integrated platform for visualizing city conditions and predicting traffic patterns.

TwinCity AI addresses this problem by providing a centralized digital simulation platform for monitoring city zones, analyzing traffic conditions, and generating Machine Learning-based traffic predictions.

## 4. Project Objectives

- Develop an interactive smart city dashboard.
- Simulate and monitor multiple city zones.
- Analyze traffic volume and congestion.
- Predict traffic volume using Machine Learning.
- Visualize city analytics through charts.
- Generate alerts for city conditions.
- Implement user registration and login.
- Store and retrieve application data using Supabase.
- Develop REST APIs using FastAPI.
- Provide a responsive and user-friendly interface.

## 5. Project Features

- Smart city monitoring dashboard.
- Five simulated city zones.
- Traffic simulation and monitoring.
- Traffic volume prediction using Machine Learning.
- AI prediction dashboard.
- City analytics and visualization.
- City alert management.
- User registration and login.
- Authentication using Supabase Auth.
- PostgreSQL database integration.
- REST API communication between frontend and backend.
- Swagger API documentation.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| HTML5 | Frontend structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| Python | Backend programming |
| FastAPI | REST API development |
| Uvicorn | Backend server |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine Learning |
| Random Forest Regressor | Traffic prediction |
| Supabase | Cloud database and authentication |
| PostgreSQL | Relational database |
| Swagger UI | API testing and documentation |
| Git and GitHub | Version control and project hosting |

## 7. Frontend Architecture and Technologies

The frontend is developed using HTML, CSS, and JavaScript.

### Frontend Components

- `index.html` – Main smart city dashboard.
- `login.html` – User login interface.
- `register.html` – User registration interface.
- `css/style.css` – Dashboard styling and responsive layout.
- `js/script.js` – Dashboard functionality and backend API communication.

### Frontend Responsibilities

- Display city monitoring information.
- Show traffic statistics and analytics.
- Display AI-based traffic predictions.
- Visualize information using charts.
- Communicate with FastAPI endpoints.
- Provide login and registration interfaces.
- Display city alerts and simulation results.

## 8. Backend Architecture and Technologies

The backend is developed using Python and FastAPI.

### Backend Components

- `main.py` – Main FastAPI application and REST API endpoints.
- `auth.py` – User registration, login, and token verification.
- `db.py` – Supabase database operations.
- `train_model.py` – Machine Learning model training.
- `traffic_model.pkl` – Trained Machine Learning model.
- `model_evaluation.txt` – Model evaluation information.
- `twincity_traffic_training.csv` – Traffic training dataset.

### Backend Responsibilities

- Handle frontend API requests.
- Process city simulation information.
- Perform traffic predictions.
- Manage authentication requests.
- Store and retrieve database records.
- Provide API responses in JSON format.

## 9. Supabase Database Integration

Supabase is integrated as the cloud database and authentication platform.

The application uses Supabase PostgreSQL to store city-related information and Supabase Authentication to manage user accounts.

### Database Operations

- Insert city zone information.
- Retrieve city zone records.
- Delete city zone records.
- Insert traffic records.
- Retrieve traffic records.
- Insert city alerts.
- Retrieve city alerts.

The Python backend communicates with Supabase using the Supabase Python client.

## 10. Database Schema / Tables

The project includes the following PostgreSQL tables.

### Table 1: city_zones

| Column | Data Type | Description |
|---|---|---|
| id | BIGINT | Primary key |
| zone_name | TEXT | Unique city zone name |
| vehicles | INTEGER | Vehicle count |
| congestion | NUMERIC | Congestion level |
| energy_usage | NUMERIC | Energy consumption |
| pollution | NUMERIC | Pollution level |
| created_at | TIMESTAMPTZ | Record creation time |

### Table 2: traffic_records

| Column | Data Type | Description |
|---|---|---|
| id | BIGINT | Primary key |
| zone_name | TEXT | City zone |
| traffic_volume | INTEGER | Traffic volume |
| weather | TEXT | Weather condition |
| recorded_at | TIMESTAMPTZ | Record timestamp |

### Table 3: city_alerts

| Column | Data Type | Description |
|---|---|---|
| id | BIGINT | Primary key |
| zone_name | TEXT | Related city zone |
| alert_type | TEXT | Alert category |
| message | TEXT | Alert message |
| severity | TEXT | Alert severity |
| created_at | TIMESTAMPTZ | Alert timestamp |

### Table 4: profiles

| Column | Data Type | Description |
|---|---|---|
| id | UUID | References auth.users |
| full_name | TEXT | User full name |
| role | TEXT | User role |
| created_at | TIMESTAMPTZ | Account creation time |

Row Level Security (RLS) is enabled on the public tables with policies for authenticated access.

## 11. Authentication and Authorization

TwinCity AI uses Supabase Authentication.

Authentication features include:

- User registration using email and password.
- User login.
- Email confirmation when enabled.
- Access token generation.
- Refresh token generation.
- Backend token verification.
- Protected database API endpoints.
- User logout through frontend session clearing.

The FastAPI backend verifies access tokens before allowing access to protected database endpoints.

## 12. API Endpoints and Documentation

The backend exposes REST APIs through FastAPI.

### Authentication APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Authenticate a user |
| GET | `/api/auth/me` | Retrieve authenticated user information |

### Database APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/database/zones` | Retrieve city zones |
| POST | `/api/database/zones` | Insert or update a city zone |
| DELETE | `/api/database/zones/{zone_name}` | Delete a city zone |
| GET | `/api/database/traffic` | Retrieve traffic records |
| POST | `/api/database/traffic` | Insert traffic records |
| GET | `/api/database/alerts` | Retrieve city alerts |
| POST | `/api/database/alerts` | Insert city alerts |

### API Documentation

FastAPI provides interactive API documentation through Swagger UI.

Local documentation URL:

`http://127.0.0.1:8000/docs`

The documentation allows developers to inspect, execute, and test available API endpoints.

Other simulation and analytics endpoints are also provided by the main FastAPI application.

## 13. AI Integration Details

TwinCity AI integrates a locally trained Machine Learning model for traffic volume prediction.

### Machine Learning Model

- Algorithm: Random Forest Regressor.
- Library: Scikit-learn.
- Number of estimators: 150.
- Maximum depth: 14.
- Input features: 13.
- Target variable: `traffic_volume`.

### Input Features

1. Weather condition.
2. Hour.
3. Day of week.
4. Month.
5. Temperature.
6. Rainfall.
7. Snowfall.
8. Cloud coverage.
9. Holiday indicator.
10. Previous one-hour traffic volume.
11. Previous three-hour traffic volume.
12. Previous twenty-four-hour traffic volume.
13. Rolling three-hour average traffic volume.

### Model Evaluation

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 158.68 |
| R² Score | 0.95 |
| Estimators | 150 |
| Maximum Depth | 14 |
| Input Features | 13 |

The trained model is saved as `traffic_model.pkl` and loaded by the backend for prediction requests.

The model is a traditional Machine Learning model rather than a generative AI or large language model.

## 14. Project Folder Structure

The main project structure is organized as follows:

```text
TwinCity-AI/
│
├── index.html
├── login.html
├── register.html
├── README.md
├── .gitignore
│
├── css/
│   └── style.css
│
├── js/
│   └── script.js
│
└── backend/
    ├── main.py
    ├── auth.py
    ├── db.py
    ├── train_model.py
    ├── traffic_model.pkl
    ├── model_evaluation.txt
    ├── twincity_traffic_training.csv
    ├── .env
    └── requirements.txt
```

The structure represents the frontend, backend, database integration, and Machine Learning components. Additional files and folders should be included according to the actual project directory.

## 15. Installation and Setup Instructions

### Prerequisites

- Python 3.12 or a compatible Python version.
- Visual Studio Code.
- Git.
- A Supabase account.
- A modern web browser.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TwinCity-AI
```

### Step 2: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Create a `.env` file in the backend folder and configure the required Supabase credentials.

### Step 4: Start the Backend

```bash
python -m uvicorn main:app --reload
```

### Step 5: Open API Documentation

Visit:

`http://127.0.0.1:8000/docs`

### Step 6: Run the Frontend

Open the project in Visual Studio Code and use Live Server to launch `login.html`.

Register an account, log in, and access the dashboard.

## 16. Environment Variables Configuration

The backend requires the following environment variables:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
SUPABASE_ANON_KEY=your_publishable_key
```

These values must be obtained from the Supabase project settings.

**Security:** Never upload `.env` files, service-role keys, access tokens, or other private credentials to GitHub.

## 17. Application Screenshots

Add screenshots of the actual working application in this section.

Recommended screenshots:

1. Main dashboard.
2. City zones monitoring.
3. Traffic simulation.
4. AI traffic prediction.
5. Analytics and charts.
6. City alerts.
7. Login page.
8. Registration page.
9. Swagger API documentation.
10. Supabase database tables.
11. Mobile responsive dashboard.

Example Markdown:

```markdown
![TwinCity AI Dashboard](screenshots/dashboard.png)
```

## 18. Deployment Details

The application is designed for separate frontend and backend deployment.

### Frontend Deployment

The frontend can be hosted using a static website hosting platform such as Netlify.

### Backend Deployment

The FastAPI backend can be hosted using a Python-compatible cloud hosting platform such as Render.

### Database Deployment

Supabase provides the hosted PostgreSQL database and authentication services.

### Deployment Status

Add the actual deployed frontend URL, backend URL, and public GitHub repository URL after successful deployment and testing.

## 19. Future Enhancements

- Integration with real-time traffic sensors.
- Live weather data integration.
- Interactive geographical city maps.
- Advanced traffic prediction models.
- Real-time monitoring of pollution and energy usage.
- More advanced traffic optimization algorithms.
- Improved alert notification system.
- Additional smart city simulation capabilities.

## 20. References and Documentation

- FastAPI Documentation: https://fastapi.tiangolo.com/
- Supabase Documentation: https://supabase.com/docs
- Scikit-learn Documentation: https://scikit-learn.org/stable/
- Pandas Documentation: https://pandas.pydata.org/docs/
- NumPy Documentation: https://numpy.org/doc/
- Chart.js Documentation: https://www.chartjs.org/docs/
- Python Documentation: https://docs.python.org/3/
- PostgreSQL Documentation: https://www.postgresql.org/docs/

---

## Project Conclusion

TwinCity AI demonstrates the integration of Full Stack Web Development, Machine Learning, REST APIs, and cloud database technologies to build a smart city digital twin simulation platform.

The project provides an interactive environment for monitoring simulated urban conditions, predicting traffic volume, and managing city-related information through a centralized dashboard.