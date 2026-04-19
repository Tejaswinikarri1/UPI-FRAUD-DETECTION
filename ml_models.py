import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import os
import logging

class FraudMLModel:
    """Machine Learning model for fraud detection"""
    
    def __init__(self):
        self.transaction_model = None
        self.anomaly_detector = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        
    def create_synthetic_training_data(self):
        """Create synthetic training data for demonstration purposes"""
        np.random.seed(42)
        n_samples = 10000
        
        # Generate synthetic transaction features
        data = {
            'amount': np.random.lognormal(3, 1.5, n_samples),
            'hour': np.random.randint(0, 24, n_samples),
            'day_of_week': np.random.randint(0, 7, n_samples),
            'sender_age_days': np.random.randint(1, 3650, n_samples),
            'receiver_age_days': np.random.randint(1, 3650, n_samples),
            'transaction_count_last_hour': np.random.poisson(2, n_samples),
            'amount_last_hour': np.random.lognormal(2, 1, n_samples),
            'is_weekend': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
            'is_night_time': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        }
        
        df = pd.DataFrame(data)
        
        # Create fraud labels based on suspicious patterns
        fraud_conditions = (
            (df['amount'] > df['amount'].quantile(0.95)) |  # Very high amounts
            (df['transaction_count_last_hour'] > 10) |      # Too many transactions
            (df['is_night_time'] == 1) & (df['amount'] > df['amount'].quantile(0.8)) |  # Night + high amount
            (df['sender_age_days'] < 7) & (df['amount'] > 1000)  # New account + high amount
        )
        
        df['is_fraud'] = fraud_conditions.astype(int)
        
        # Add some noise to make it more realistic
        noise_indices = np.random.choice(df.index, size=int(0.1 * len(df)), replace=False)
        df.loc[noise_indices, 'is_fraud'] = 1 - df.loc[noise_indices, 'is_fraud']
        
        return df
    
    def train_models(self):
        """Train the fraud detection models"""
        logging.info("Training fraud detection models...")
        
        # Create synthetic training data
        df = self.create_synthetic_training_data()
        
        # Prepare features
        feature_columns = ['amount', 'hour', 'day_of_week', 'sender_age_days', 
                          'receiver_age_days', 'transaction_count_last_hour', 
                          'amount_last_hour', 'is_weekend', 'is_night_time']
        
        X = df[feature_columns]
        y = df['is_fraud']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train Random Forest for supervised learning
        self.transaction_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.transaction_model.fit(X_train, y_train)
        
        # Train Isolation Forest for anomaly detection
        self.anomaly_detector = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        self.anomaly_detector.fit(X_train[y_train == 0])  # Train only on normal transactions
        
        # Evaluate models
        y_pred = self.transaction_model.predict(X_test)
        logging.info("Classification Report:")
        logging.info(classification_report(y_test, y_pred))
        
        self.is_trained = True
        logging.info("Models trained successfully!")
        
        return True
    
    def predict_fraud(self, transaction_features):
        """Predict if a transaction is fraudulent"""
        if not self.is_trained:
            self.train_models()
        
        # Prepare features
        features = np.array([[
            transaction_features.get('amount', 0),
            transaction_features.get('hour', 12),
            transaction_features.get('day_of_week', 1),
            transaction_features.get('sender_age_days', 365),
            transaction_features.get('receiver_age_days', 365),
            transaction_features.get('transaction_count_last_hour', 1),
            transaction_features.get('amount_last_hour', 0),
            transaction_features.get('is_weekend', 0),
            transaction_features.get('is_night_time', 0),
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Get predictions
        fraud_prob = self.transaction_model.predict_proba(features_scaled)[0][1]
        is_fraud_supervised = fraud_prob > 0.5
        
        # Anomaly detection
        anomaly_score = self.anomaly_detector.decision_function(features_scaled)[0]
        is_anomaly = self.anomaly_detector.predict(features_scaled)[0] == -1
        
        # Combined decision
        is_fraud = is_fraud_supervised or is_anomaly
        confidence = max(fraud_prob, abs(anomaly_score))
        
        return {
            'is_fraud': is_fraud,
            'confidence': confidence,
            'fraud_probability': fraud_prob,
            'anomaly_score': anomaly_score,
            'reasons': self._get_fraud_reasons(transaction_features, is_fraud_supervised, is_anomaly)
        }
    
    def _get_fraud_reasons(self, features, is_fraud_supervised, is_anomaly):
        """Get reasons for fraud prediction"""
        reasons = []
        
        if features.get('amount', 0) > 10000:
            reasons.append("Very high transaction amount")
        
        if features.get('transaction_count_last_hour', 0) > 5:
            reasons.append("Multiple transactions in short time")
        
        if features.get('is_night_time', 0) == 1 and features.get('amount', 0) > 5000:
            reasons.append("High amount transaction during night time")
        
        if features.get('sender_age_days', 365) < 30:
            reasons.append("Transaction from very new account")
        
        if is_anomaly:
            reasons.append("Transaction pattern is anomalous")
        
        if is_fraud_supervised:
            reasons.append("ML model indicates high fraud probability")
        
        return reasons
    
    def save_models(self, model_dir='models'):
        """Save trained models to disk"""
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
        
        if self.is_trained:
            joblib.dump(self.transaction_model, os.path.join(model_dir, 'transaction_model.pkl'))
            joblib.dump(self.anomaly_detector, os.path.join(model_dir, 'anomaly_detector.pkl'))
            joblib.dump(self.scaler, os.path.join(model_dir, 'scaler.pkl'))
            logging.info("Models saved successfully!")
    
    def load_models(self, model_dir='models'):
        """Load trained models from disk"""
        try:
            self.transaction_model = joblib.load(os.path.join(model_dir, 'transaction_model.pkl'))
            self.anomaly_detector = joblib.load(os.path.join(model_dir, 'anomaly_detector.pkl'))
            self.scaler = joblib.load(os.path.join(model_dir, 'scaler.pkl'))
            self.is_trained = True
            logging.info("Models loaded successfully!")
            return True
        except FileNotFoundError:
            logging.warning("Model files not found. Training new models...")
            return False
