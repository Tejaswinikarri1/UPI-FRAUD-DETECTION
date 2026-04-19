# UPI Fraud Detection Web Application

## Overview

This is a full-stack UPI fraud detection web application built with Python Flask, SQLAlchemy, and machine learning. The application provides multiple validation tools including UPI ID verification, screenshot analysis using OCR, and real-time fraud detection using machine learning models.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: HTML/CSS/JavaScript with Bootstrap 5 and Flask templates
- **UI Components**: Responsive web interface with mobile-first design
- **Styling**: Bootstrap with custom CSS for theming and enhanced user experience
- **JavaScript Libraries**: Chart.js for data visualization, Font Awesome for icons
- **Template Engine**: Jinja2 with Flask for server-side rendering

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Database ORM**: SQLAlchemy with Flask-SQLAlchemy extension
- **Authentication**: Flask-Login for user session management
- **Password Security**: Werkzeug for password hashing
- **File Handling**: Werkzeug utilities for secure file uploads

### Data Storage Solutions
- **Primary Database**: SQLite (default) with support for PostgreSQL via environment variables
- **ORM Models**: User, Transaction, UPIValidation, ScreenshotValidation, FraudAlert
- **Database Features**: Automatic table creation, relationship mapping, query optimization

### Authentication and Authorization
- **User Management**: Registration, login, logout functionality
- **Session Management**: Flask-Login with secure session handling
- **Password Security**: Hashed passwords using Werkzeug's security utilities
- **Route Protection**: Login required decorators for protected endpoints

## Key Components

### Fraud Detection Engine (`fraud_detector.py`)
- **ML Integration**: Combines machine learning predictions with rule-based analysis
- **Risk Assessment**: Provides confidence scores and detailed fraud reasons
- **Transaction Analysis**: Processes transaction data for fraud indicators

### Machine Learning Models (`ml_models.py`)
- **Algorithms**: Random Forest Classifier and Isolation Forest for anomaly detection
- **Features**: Transaction amount, timing patterns, user behavior analysis
- **Training Data**: Synthetic data generation for model training
- **Model Persistence**: Joblib for saving and loading trained models

### UPI Validation Service (`upi_validator.py`)
- **Domain Verification**: Validates against known legitimate UPI domains
- **Pattern Detection**: Identifies suspicious username patterns
- **Bank Integration**: Maps UPI domains to corresponding banks

### OCR Processing (`ocr_processor.py`)
- **Text Extraction**: Tesseract OCR for screenshot text analysis
- **Pattern Matching**: Regular expressions for extracting transaction details
- **Image Processing**: OpenCV and PIL for image preprocessing
- **Data Extraction**: Amount, UPI ID, transaction ID, and timestamp extraction

### Web Routes (`routes.py`)
- **User Authentication**: Registration, login, logout endpoints
- **Dashboard**: Statistics and overview functionality
- **Validation Tools**: UPI validation and screenshot analysis endpoints
- **API Endpoints**: JSON responses for dynamic content

## Data Flow

1. **User Registration/Login**: Users create accounts and authenticate via Flask-Login
2. **Dashboard Access**: Authenticated users access personalized dashboard with statistics
3. **UPI Validation**: Users submit UPI IDs for real-time validation and fraud checking
4. **Screenshot Analysis**: Users upload payment screenshots for OCR processing and verification
5. **Fraud Detection**: All inputs are analyzed using ML models and rule-based systems
6. **Results Display**: Fraud analysis results are presented with confidence scores and explanations
7. **History Tracking**: All validations are stored in the database for user history

## External Dependencies

### Python Libraries
- **Flask**: Web framework and extensions (SQLAlchemy, Login)
- **Machine Learning**: scikit-learn, numpy, pandas for ML functionality
- **Image Processing**: Pillow (PIL), OpenCV for image handling
- **OCR**: pytesseract for text extraction from images
- **Utilities**: joblib for model persistence, logging for debugging

### Frontend Libraries
- **Bootstrap 5**: CSS framework with dark theme support
- **Chart.js**: JavaScript charting library for data visualization
- **Font Awesome**: Icon library for UI elements

### System Dependencies
- **Tesseract OCR**: External OCR engine for text extraction
- **Database**: SQLite (included) or PostgreSQL (optional)

## Deployment Strategy

### Configuration
- **Environment Variables**: DATABASE_URL, SESSION_SECRET for production configuration
- **Debug Mode**: Configurable debug settings for development vs production
- **File Uploads**: Secure file handling with size limits and type validation

### Database Strategy
- **Development**: SQLite for local development and testing
- **Production**: PostgreSQL support via DATABASE_URL environment variable
- **Migration**: SQLAlchemy handles table creation and schema management

### Security Considerations
- **Password Hashing**: Secure password storage using Werkzeug
- **File Validation**: Secure file upload handling with type and size restrictions
- **Session Security**: Secure session management with configurable secret keys
- **Input Validation**: Form validation and sanitization for all user inputs

### Scalability Features
- **Database Pooling**: Connection pooling and recycling for performance
- **Model Caching**: Trained ML models are cached in memory
- **File Storage**: Organized upload directory structure
- **Logging**: Comprehensive logging for monitoring and debugging