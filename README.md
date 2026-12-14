
# FraudGuard

## Machine Learning-Based Mobile Money Fraud Detection and Alert System for Kenyan Digital Financial Transactions

FraudGuard is a web-based fraud detection and transaction monitoring system designed to identify potentially fraudulent mobile money transactions using machine learning.

The system provides automated risk classification, fraud alerts, transaction monitoring, financial analytics and investigation management through a centralised security dashboard.

## Project Information

- Developer: Ikran Abdullahi
- Programme: Bachelor of Science in Computer Science
- University: United States International University-Africa
- Course: APT 4900A – Final Year Project
- Supervisor: Prof. Stanley Githinji
- Project Year: 2026

## Problem Statement

Mobile money services have become an essential part of financial transactions in Kenya. However, the increasing use of digital financial platforms has also created opportunities for fraudulent activities.

Traditional fraud detection methods may struggle to identify suspicious transactions efficiently, particularly when dealing with large transaction volumes.

FraudGuard demonstrates how machine learning can support automated transaction risk assessment and help fraud analysts identify transactions requiring further investigation.

## Project Objectives

- Develop a machine learning-based fraud detection system.
- Classify mobile money transactions according to their predicted risk.
- Provide automated alerts for potentially fraudulent transactions.
- Support fraud investigation and decision-making.
- Provide financial analytics and transaction monitoring.
- Evaluate the performance of the machine learning model.

## System Features

### 1. Secure Authentication

- Password-based analyst authentication.
- Password hashing.
- Session management.
- Protected dashboard and API endpoints.
- Cross-Site Request Forgery protection.

### 2. Security Dashboard

- Total analysed transactions.
- Normal transactions.
- Suspicious transactions.
- High-risk transactions.
- Transaction risk distribution charts.
- Recent transaction activity.

### 3. Individual Fraud Analysis

The system evaluates transactions using:

- Transaction amount.
- Transaction frequency.
- Whether the recipient is new or existing.

Each transaction receives a predicted fraud probability, risk classification and security recommendation.

### 4. Bulk Transaction Analysis

- CSV transaction upload.
- Automated analysis of multiple transactions.
- Downloadable CSV template.
- Maximum of 500 transactions per upload.
- File size and input validation.
- Automatic storage of analysed transactions.

### 5. Fraud Alerts

Suspicious and high-risk transactions are automatically displayed in the fraud alerts section for further review.

### 6. Fraud Investigation Centre

Analysts can review flagged transactions, record investigation notes and update investigation statuses.

Supported statuses include:

- Pending
- Under Investigation
- Resolved
- False Positive

### 7. Transaction History

- View previously analysed transactions.
- Search transaction records.
- Filter transactions by risk level.
- Export transaction records to CSV.

### 8. Machine Learning Performance

The system provides model evaluation information, including:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Confusion matrix
- Feature importance

### 9. Financial Analytics

- Total transaction value.
- Suspicious transaction value.
- High-risk transaction value.
- Flagged transaction percentage.
- Potential financial exposure.

Flagged transaction values represent potential exposure, not confirmed financial losses.

## Technologies Used

| Component | Technology |
|-----------|------------|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Database | SQLite |
| Data Visualisation | Chart.js |
| Authentication | Werkzeug, Flask Sessions |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |

## System Architecture

The system follows a three-layer architecture.

```text
Presentation Layer
HTML, CSS, JavaScript, Chart.js
              |
              v
Application Layer
Flask Backend
Authentication
Transaction Validation
Fraud Investigation
REST API Endpoints
              |
              v
Machine Learning Layer
Random Forest Classifier
Fraud Probability
Risk Classification
              |
              v
Data Storage Layer
SQLite Database
Transaction Records
Investigation Records
```

## Machine Learning Methodology

FraudGuard uses a Random Forest Classifier to evaluate mobile money transactions.

The model is trained using 10,000 simulated transaction records designed to represent different transaction patterns.

### Input Features

| Feature | Description |
|---------|-------------|
| Amount | Transaction amount in Kenyan Shillings |
| Transaction Frequency | Number of transactions |
| New Recipient | Whether the recipient is new or existing |

### Model Training

The dataset is divided into:

- 80% training data.
- 20% testing data.

The model learns transaction patterns from the training dataset and is evaluated using the testing dataset.

### Risk Classification

| Fraud Probability | Risk Classification |
|-------------------|---------------------|
| Below 40% | Normal |
| 40% to below 70% | Suspicious |
| 70% and above | High Risk |

Suspicious and high-risk transactions are flagged for further investigation.

These classifications are risk predictions and do not establish that a transaction is fraudulent.

## Database

FraudGuard uses SQLite to store transaction and investigation information.

The transaction records include:

- Transaction ID
- Unique transaction reference
- Transaction amount
- Transaction frequency
- Recipient type
- Predicted fraud probability
- Risk classification
- Investigation status
- Investigation notes
- Creation timestamp

The database is automatically initialised when the application starts.

Local database files are excluded from the public repository.

## Project Structure

```text
mobile-money-fraud-detection/
|
|-- app.py
|-- auth.py
|-- bulk_analysis.py
|-- database.py
|-- fraud_model.py
|-- mobile_money_dataset.csv
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- static/
|   |-- style.css
|   |-- app.js
|
|-- templates/
    |-- index.html
    |-- login.html
    |-- bulk_analysis.html
    |-- model_performance.html
    |-- financial_analytics.html
```

## Installation and Setup

### Prerequisites

- Python
- Git
- pip
- A modern web browser

Python 3.14 was used during development.

### Step 1: Clone the Repository

```bash
git clone https://github.com/ikran102/mobile-money-fraud-detection.git
cd mobile-money-fraud-detection
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the virtual environment on macOS or Linux:

```bash
source venv/bin/activate
```

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Authentication

On macOS or Linux, create a local analyst username:

```bash
export FRAUDGUARD_USERNAME="analyst"
```

Generate a secure password hash:

```bash
export FRAUDGUARD_PASSWORD_HASH="$(python -c 'from werkzeug.security import generate_password_hash; from getpass import getpass; print(generate_password_hash(getpass("Create password: ")))')"
```

Generate a session secret key:

```bash
export FRAUDGUARD_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

For Windows PowerShell:

```powershell
$env:FRAUDGUARD_USERNAME = "analyst"
$env:FRAUDGUARD_PASSWORD_HASH = (python -c 'from werkzeug.security import generate_password_hash; from getpass import getpass; print(generate_password_hash(getpass("Create password: ")))')
$env:FRAUDGUARD_SECRET_KEY = (python -c 'import secrets; print(secrets.token_hex(32))')
```

Use the username and password created during this configuration to log in.

Authentication credentials must not be committed to GitHub.

### Step 5: Run the Application

```bash
python app.py
```

Open the following address in a web browser:

http://127.0.0.1:5001/

## API Documentation

FraudGuard provides authenticated API endpoints that expose system information in JSON format.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/statistics | Transaction statistics |
| GET | /api/model-performance | Machine learning evaluation metrics |
| GET | /api/transactions | Transaction records |
| GET | /api/alerts | Flagged transactions |
| GET | /api/investigations | Investigation records |
| GET | /api/health | System health information |

Users must authenticate before accessing protected API endpoints.

The dashboard and statistics API use stored transaction records to calculate system statistics.

## Bulk CSV Format

Example CSV input:

```csv
amount,frequency,new_recipient
500,1,0
2500,2,0
15000,5,1
45000,7,1
90000,10,1
```

Where:

- 0 represents an existing recipient.
- 1 represents a new recipient.

All transaction amounts must be positive.

Uploading the same dataset multiple times creates additional transaction records.

## System Testing

The system testing process covers:

- Authentication and session management.
- Individual transaction analysis.
- Bulk CSV analysis.
- Invalid input handling.
- Fraud alert generation.
- Investigation status updates.
- Transaction searching and filtering.
- CSV export.
- Database persistence.
- API functionality.
- Dashboard statistics.

## Sustainable Development Goals

This project supports the following United Nations Sustainable Development Goals:

### SDG 8: Decent Work and Economic Growth

Supports safer digital financial transactions and confidence in financial services.

### SDG 9: Industry, Innovation and Infrastructure

Demonstrates the application of machine learning and digital innovation to financial security.

### SDG 16: Peace, Justice and Strong Institutions

Supports fraud monitoring, accountability and investigation processes.

## Security Considerations

The prototype implements:

- Password hashing.
- Session-based authentication.
- CSRF protection.
- Server-side input validation.
- Parameterised database queries.
- Restricted file upload size.
- Protected API endpoints.
- Environment-based credential configuration.

These controls demonstrate secure development practices but do not constitute a complete production security assessment.

## Project Limitations

- The model is trained using simulated transaction data.
- The system is not connected to live mobile money providers.
- Fraud probabilities are predictions rather than confirmed fraud findings.
- The prototype uses a local SQLite database.
- Real-world model performance has not been established.
- Additional security testing and production deployment controls are required.

## Future Improvements

- Integration with authorised mobile money APIs.
- Training using anonymised real-world transaction datasets.
- Real-time transaction monitoring.
- SMS and email fraud notifications.
- Multi-factor authentication.
- Role-based access control.
- Advanced behavioural fraud detection.
- Model retraining and monitoring.
- Cloud deployment with production security controls.

## Conclusion

FraudGuard demonstrates how machine learning can be integrated with a web-based security dashboard to support mobile money fraud detection, transaction monitoring and investigation management.

The project provides an academic foundation for developing more advanced financial fraud detection systems in Kenya.

## Author

Ikran Abdullahi

670290

Computer Science Student

United States International University-Africa

GitHub: https://github.com/ikran102

## Disclaimer

FraudGuard is an academic research prototype developed for educational and demonstration purposes. It is not intended for production financial decision-making without further validation, security assessment and regulatory compliance.
