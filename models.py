from datetime import datetime, timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=True)
    last_name = db.Column(db.String(50), nullable=True)
    phone = db.Column(db.String(15), nullable=True)
    is_email_verified = db.Column(db.Boolean, default=False)
    email_verification_token = db.Column(db.String(6), nullable=True)
    email_verification_expires = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='user', lazy=True)
    upi_validations = db.relationship('UPIValidation', backref='user', lazy=True)
    screenshot_validations = db.relationship('ScreenshotValidation', backref='user', lazy=True)
    qr_validations = db.relationship('QRValidation', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def set_email_verification(self, token):
        """Set email verification token with expiry"""
        self.email_verification_token = token
        self.email_verification_expires = datetime.utcnow() + timedelta(minutes=10)
    
    def verify_email_token(self, token):
        """Verify email token and mark email as verified"""
        if (self.email_verification_token == token and 
            self.email_verification_expires and 
            datetime.utcnow() < self.email_verification_expires):
            self.is_email_verified = True
            self.email_verification_token = None
            self.email_verification_expires = None
            return True
        return False
    
    def get_stats(self):
        # Use db queries instead of relationship properties
        total_transactions = Transaction.query.filter_by(user_id=self.id).count()
        fraudulent_transactions = Transaction.query.filter_by(user_id=self.id, is_fraud=True).count()
        total_upi_checks = UPIValidation.query.filter_by(user_id=self.id).count()
        fraudulent_upi = UPIValidation.query.filter_by(user_id=self.id, is_suspicious=True).count()
        total_screenshot_checks = ScreenshotValidation.query.filter_by(user_id=self.id).count()
        fraudulent_screenshots = ScreenshotValidation.query.filter_by(user_id=self.id, is_fraud=True).count()
        total_qr_checks = QRValidation.query.filter_by(user_id=self.id).count()
        fraudulent_qr = QRValidation.query.filter_by(user_id=self.id, is_fraud=True).count()
        
        return {
            'total_transactions': total_transactions,
            'fraudulent_transactions': fraudulent_transactions,
            'total_upi_checks': total_upi_checks,
            'fraudulent_upi': fraudulent_upi,
            'total_screenshot_checks': total_screenshot_checks,
            'fraudulent_screenshots': fraudulent_screenshots,
            'total_qr_checks': total_qr_checks,
            'fraudulent_qr': fraudulent_qr,
            'fraud_rate': (fraudulent_transactions / total_transactions * 100) if total_transactions > 0 else 0
        }

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    sender_upi = db.Column(db.String(100), nullable=False)
    receiver_upi = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_fraud = db.Column(db.Boolean, default=False)
    fraud_score = db.Column(db.Float, default=0.0)
    fraud_reasons = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected

class UPIValidation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    upi_id = db.Column(db.String(100), nullable=False)
    is_valid_format = db.Column(db.Boolean, default=False)
    is_known_domain = db.Column(db.Boolean, default=False)
    is_suspicious = db.Column(db.Boolean, default=False)
    domain = db.Column(db.String(50), nullable=True)
    username = db.Column(db.String(50), nullable=True)
    validation_result = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class ScreenshotValidation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    ocr_text = db.Column(db.Text, nullable=True)
    extracted_amount = db.Column(db.Float, nullable=True)
    extracted_upi = db.Column(db.String(100), nullable=True)
    extracted_timestamp = db.Column(db.DateTime, nullable=True)
    is_fraud = db.Column(db.Boolean, default=False)
    fraud_indicators = db.Column(db.Text, nullable=True)
    confidence_score = db.Column(db.Float, default=0.0)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class QRValidation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    qr_data = db.Column(db.Text, nullable=True)
    qr_type = db.Column(db.String(50), nullable=True)
    upi_id = db.Column(db.String(100), nullable=True)
    payee_name = db.Column(db.String(200), nullable=True)
    amount = db.Column(db.Float, nullable=True)
    is_fraud = db.Column(db.Boolean, default=False)
    fraud_score = db.Column(db.Float, default=0.0)
    fraud_indicators = db.Column(db.Text, nullable=True)
    validation_result = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class FraudAlert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    alert_type = db.Column(db.String(50), nullable=False)  # upi_validation, screenshot, transaction, qr_validation
    message = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
