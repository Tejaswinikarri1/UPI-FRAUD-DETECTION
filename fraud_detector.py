import re
import logging
from datetime import datetime, timedelta
from ml_models import FraudMLModel

class FraudDetector:
    """Main fraud detection service"""
    
    def __init__(self):
        self.ml_model = FraudMLModel()
        # Try to load existing models, otherwise train new ones
        if not self.ml_model.load_models():
            self.ml_model.train_models()
    
    def analyze_transaction(self, transaction_data):
        """Analyze a transaction for fraud indicators"""
        
        # Extract features for ML model
        features = self._extract_transaction_features(transaction_data)
        
        # Get ML prediction
        ml_result = self.ml_model.predict_fraud(features)
        
        # Apply rule-based checks
        rule_result = self._apply_fraud_rules(transaction_data)
        
        # Combine results
        is_fraud = ml_result['is_fraud'] or rule_result['is_fraud']
        confidence = max(ml_result['confidence'], rule_result['confidence'])
        
        all_reasons = ml_result['reasons'] + rule_result['reasons']
        
        return {
            'is_fraud': is_fraud,
            'confidence': confidence,
            'fraud_score': confidence,
            'reasons': all_reasons,
            'ml_prediction': ml_result,
            'rule_prediction': rule_result
        }
    
    def analyze_screenshot_data(self, ocr_data):
        """Analyze screenshot OCR data for fraud indicators"""
        
        fraud_indicators = []
        confidence = 0.0
        
        # Check for common fraud patterns in OCR text
        text = ocr_data.get('text', '').lower()
        
        # Pattern 1: Suspicious text patterns
        suspicious_patterns = [
            r'fake.*payment',
            r'test.*transaction',
            r'demo.*upi',
            r'sample.*payment',
            r'edited.*screenshot',
            r'photoshop',
            r'modified'
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, text):
                fraud_indicators.append(f"Suspicious text pattern detected: {pattern}")
                confidence += 0.3
        
        # Pattern 2: Inconsistent timestamp
        extracted_time = ocr_data.get('transaction_time')
        if extracted_time:
            time_diff = abs((datetime.now() - extracted_time).total_seconds())
            if time_diff > 86400 * 7:  # More than 7 days old
                fraud_indicators.append("Screenshot appears to be from an old transaction")
                confidence += 0.2
        
        # Pattern 3: Suspicious amounts
        amount = ocr_data.get('amount', 0)
        if amount and (amount > 100000 or amount == 0):
            if amount > 100000:
                fraud_indicators.append("Unusually high transaction amount")
                confidence += 0.4
            else:
                fraud_indicators.append("Zero or invalid amount detected")
                confidence += 0.5
        
        # Pattern 4: Invalid UPI format in screenshot
        upi_id = ocr_data.get('upi_id', '')
        if upi_id and not self._is_valid_upi_format(upi_id):
            fraud_indicators.append("Invalid UPI ID format in screenshot")
            confidence += 0.3
        
        # Pattern 5: Missing critical information
        critical_fields = ['amount', 'upi_id', 'transaction_time']
        missing_fields = [field for field in critical_fields if not ocr_data.get(field)]
        if len(missing_fields) > 1:
            fraud_indicators.append(f"Missing critical transaction details: {', '.join(missing_fields)}")
            confidence += 0.4
        
        # Pattern 6: Poor image quality indicators
        if len(text) < 20:  # Very little text extracted
            fraud_indicators.append("Poor image quality or heavily edited screenshot")
            confidence += 0.3
        
        is_fraud = confidence > 0.5
        confidence = min(confidence, 1.0)  # Cap at 1.0
        
        return {
            'is_fraud': is_fraud,
            'confidence': confidence,
            'indicators': fraud_indicators,
            'extracted_data': ocr_data
        }
    
    def _extract_transaction_features(self, transaction_data):
        """Extract features for ML model from transaction data"""
        
        timestamp = transaction_data.get('timestamp', datetime.now())
        
        return {
            'amount': float(transaction_data.get('amount', 0)),
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'sender_age_days': transaction_data.get('sender_age_days', 365),
            'receiver_age_days': transaction_data.get('receiver_age_days', 365),
            'transaction_count_last_hour': transaction_data.get('transaction_count_last_hour', 1),
            'amount_last_hour': transaction_data.get('amount_last_hour', 0),
            'is_weekend': 1 if timestamp.weekday() >= 5 else 0,
            'is_night_time': 1 if timestamp.hour < 6 or timestamp.hour > 22 else 0,
        }
    
    def _apply_fraud_rules(self, transaction_data):
        """Apply rule-based fraud detection"""
        
        reasons = []
        confidence = 0.0
        
        amount = float(transaction_data.get('amount', 0))
        timestamp = transaction_data.get('timestamp', datetime.now())
        
        # Rule 1: Very high amounts
        if amount > 50000:
            reasons.append("Transaction amount exceeds normal limits")
            confidence += 0.4
        
        # Rule 2: Round number amounts (often suspicious)
        if amount > 1000 and amount % 1000 == 0:
            reasons.append("Suspicious round number amount")
            confidence += 0.2
        
        # Rule 3: Night time high-value transactions
        if (timestamp.hour < 6 or timestamp.hour > 23) and amount > 10000:
            reasons.append("High-value transaction during unusual hours")
            confidence += 0.3
        
        # Rule 4: Weekend high-value transactions
        if timestamp.weekday() >= 5 and amount > 25000:
            reasons.append("High-value weekend transaction")
            confidence += 0.2
        
        # Rule 5: Very small amounts (testing)
        if 0 < amount < 1:
            reasons.append("Unusually small transaction amount")
            confidence += 0.3
        
        is_fraud = confidence > 0.5
        confidence = min(confidence, 1.0)
        
        return {
            'is_fraud': is_fraud,
            'confidence': confidence,
            'reasons': reasons
        }
    
    def _is_valid_upi_format(self, upi_id):
        """Check if UPI ID has valid format"""
        pattern = r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+$'
        return bool(re.match(pattern, upi_id))
    
    def get_fraud_trends(self, user_id, days=30):
        """Get fraud trends for a user over specified days"""
        # This would typically query the database for actual trends
        # For now, returning sample data structure
        return {
            'total_transactions': 150,
            'fraud_detected': 12,
            'fraud_rate': 8.0,
            'trend': 'increasing',  # increasing, decreasing, stable
            'daily_stats': []  # Would contain daily fraud statistics
        }
