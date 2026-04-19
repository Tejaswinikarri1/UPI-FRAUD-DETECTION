import re
import logging
from typing import Dict, List

class UPIValidator:
    """UPI ID validation service"""
    
    def __init__(self):
        # Known legitimate UPI domains
        self.known_domains = {
            'ybl': 'PhonePe',
            'oksbi': 'State Bank of India',
            'okaxis': 'Axis Bank',
            'okicici': 'ICICI Bank',
            'okhdfc': 'HDFC Bank',
            'paytm': 'Paytm',
            'ibl': 'IDBI Bank',
            'cnrb': 'Canara Bank',
            'upi': 'Generic UPI',
            'gpay': 'Google Pay',
            'amazon': 'Amazon Pay',
            'fbl': 'Federal Bank',
            'pnb': 'Punjab National Bank',
            'boi': 'Bank of India',
            'unionbank': 'Union Bank of India',
            'indianbank': 'Indian Bank',
            'centralbank': 'Central Bank of India',
            'syndicate': 'Syndicate Bank',
            'vijayabank': 'Vijaya Bank',
            'denabank': 'Dena Bank',
            'corpbank': 'Corporation Bank',
            'allbank': 'Allahabad Bank',
            'andb': 'Andhra Bank',
            'kvb': 'Karur Vysya Bank',
            'iob': 'Indian Overseas Bank',
            'psb': 'Punjab & Sind Bank',
            'uco': 'UCO Bank',
            'cbin': 'Central Bank of India',
            'mahb': 'Bank of Maharashtra'
        }
        
        # Suspicious username patterns
        self.suspicious_patterns = [
            r'^[0-9]+$',  # Only numbers
            r'^[a-z]+[0-9]{3,}$',  # Letters followed by many numbers
            r'^test',  # Test accounts
            r'^fake',  # Fake accounts
            r'^demo',  # Demo accounts
            r'^temp',  # Temporary accounts
            r'[0-9]{10,}',  # Very long number sequences
            r'^[a-z]{1,2}[0-9]{6,}$',  # Short letters + long numbers
            r'^\w*admin\w*$',  # Admin-like usernames
            r'^\w*bank\w*$',  # Bank-like usernames (suspicious if not official)
        ]
    
    def validate_upi_id(self, upi_id: str) -> Dict:
        """Validate UPI ID and return detailed analysis"""
        
        upi_id = upi_id.strip().lower()
        
        # Basic format validation
        format_result = self._validate_format(upi_id)
        if not format_result['is_valid']:
            return {
    'is_valid': False,   # ✅ ADD THIS
    'is_valid_format': False,
    'is_known_domain': False,
    'is_suspicious': True,
    'domain': None,
    'username': None,
    'message': format_result['message'],
    'confidence': 1.0
}
        
        # Extract parts
        username, domain = upi_id.split('@', 1)
        
        # Domain validation
        domain_result = self._validate_domain(domain)
        
        # Username validation
        username_result = self._validate_username(username)
        
        # Overall assessment
        is_suspicious = (
            not domain_result['is_known'] or 
            username_result['is_suspicious'] or
            self._check_blacklist(upi_id)
        )
        
        # Calculate confidence score
        confidence = self._calculate_confidence(domain_result, username_result, is_suspicious)
        
        # Generate message
        message = self._generate_message(domain_result, username_result, is_suspicious)
        
        return {
    'is_valid': True,   # ✅ ADD THIS (VERY IMPORTANT)
    'is_valid_format': True,
    'is_known_domain': domain_result['is_known'],
    'is_suspicious': is_suspicious,
    'domain': domain,
    'username': username,
    'domain_info': domain_result,
    'username_info': username_result,
    'message': message,
    'confidence': confidence
}
    def _validate_format(self, upi_id: str) -> Dict:
        """Validate basic UPI ID format"""
        
        # Basic regex for UPI ID format
        pattern = r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+$'
        
        if not re.match(pattern, upi_id):
            return {
                'is_valid': False,
                'message': 'Invalid UPI ID format. Should be username@domain'
            }
        
        if '@' not in upi_id:
            return {
                'is_valid': False,
                'message': 'UPI ID must contain @ symbol'
            }
        
        parts = upi_id.split('@')
        if len(parts) != 2:
            return {
                'is_valid': False,
                'message': 'UPI ID should have exactly one @ symbol'
            }
        
        username, domain = parts
        
        if len(username) < 3:
            return {
                'is_valid': False,
                'message': 'Username part is too short (minimum 3 characters)'
            }
        
        if len(username) > 50:
            return {
                'is_valid': False,
                'message': 'Username part is too long (maximum 50 characters)'
            }
        
        if len(domain) < 2:
            return {
                'is_valid': False,
                'message': 'Domain part is too short'
            }
        
        return {
            'is_valid': True,
            'message': 'Valid format'
        }
    
    def _validate_domain(self, domain: str) -> Dict:
        """Validate UPI domain"""
        
        domain = domain.lower()
        
        is_known = domain in self.known_domains
        bank_name = self.known_domains.get(domain, 'Unknown')
        
        # Check for suspicious domain patterns
        suspicious_domain_patterns = [
            r'^[0-9]+$',  # Only numbers
            r'.*fake.*',
            r'.*test.*',
            r'.*demo.*',
            r'.*temp.*'
        ]
        
        is_suspicious_domain = any(re.match(pattern, domain) for pattern in suspicious_domain_patterns)
        
        return {
            'is_known': is_known,
            'bank_name': bank_name,
            'is_suspicious': is_suspicious_domain,
            'domain': domain
        }
    
    def _validate_username(self, username: str) -> Dict:
        """Validate UPI username for suspicious patterns"""
        
        username = username.lower()
        
        suspicious_indicators = []
        suspicion_score = 0.0
        
        # Check against suspicious patterns
        for pattern in self.suspicious_patterns:
            if re.match(pattern, username):
                suspicious_indicators.append(f"Matches suspicious pattern: {pattern}")
                suspicion_score += 0.3
        
        # Additional checks
        if len(set(username)) < 3:  # Very few unique characters
            suspicious_indicators.append("Username has very few unique characters")
            suspicion_score += 0.2
        
        if username.count('.') > 3:  # Too many dots
            suspicious_indicators.append("Username contains too many dots")
            suspicion_score += 0.1
        
        if username.count('_') > 3:  # Too many underscores
            suspicious_indicators.append("Username contains too many underscores")
            suspicion_score += 0.1
        
        # Check for repetitive patterns
        if self._has_repetitive_pattern(username):
            suspicious_indicators.append("Username has repetitive patterns")
            suspicion_score += 0.2
        
        is_suspicious = suspicion_score > 0.3
        
        return {
            'is_suspicious': is_suspicious,
            'suspicion_score': min(suspicion_score, 1.0),
            'indicators': suspicious_indicators,
            'username': username
        }
    
    def _has_repetitive_pattern(self, username: str) -> bool:
        """Check if username has repetitive patterns"""
        
        # Check for same character repeated more than 3 times
        for char in set(username):
            if username.count(char) > len(username) * 0.4:
                return True
        
        # Check for simple repetitive patterns like 'abcabc'
        half_len = len(username) // 2
        if half_len > 2:
            first_half = username[:half_len]
            second_half = username[half_len:half_len*2]
            if first_half == second_half:
                return True
        
        return False
    
    def _check_blacklist(self, upi_id: str) -> bool:
        """Check if UPI ID is in blacklist"""
        
        # This would typically check against a database of known fraudulent UPI IDs
        # For now, using some hardcoded examples
        blacklisted_patterns = [
            r'.*scam.*',
            r'.*fraud.*',
            r'.*cheat.*',
            r'.*hacker.*'
        ]
        
        return any(re.search(pattern, upi_id.lower()) for pattern in blacklisted_patterns)
    
    def _calculate_confidence(self, domain_result: Dict, username_result: Dict, is_suspicious: bool) -> float:
        """Calculate confidence score for the validation"""
        
        confidence = 0.5  # Base confidence
        
        if domain_result['is_known']:
            confidence += 0.3
        else:
            confidence -= 0.2
        
        if username_result['is_suspicious']:
            confidence -= username_result['suspicion_score']
        else:
            confidence += 0.2
        
        if is_suspicious:
            confidence -= 0.3
        
        return max(min(confidence, 1.0), 0.0)  # Clamp between 0 and 1
    
    def _generate_message(self, domain_result: Dict, username_result: Dict, is_suspicious: bool) -> str:
        """Generate human-readable validation message"""
        
        messages = []
        
        if domain_result['is_known']:
            messages.append(f"Domain '{domain_result['domain']}' belongs to {domain_result['bank_name']}")
        else:
            messages.append(f"Domain '{domain_result['domain']}' is not a known UPI provider")
        
        if username_result['is_suspicious']:
            messages.append("Username appears suspicious")
            if username_result['indicators']:
                messages.extend(username_result['indicators'])
        else:
            messages.append("Username appears normal")
        
        if is_suspicious:
            messages.append("⚠️ This UPI ID may be fraudulent")
        else:
            messages.append("✅ This UPI ID appears legitimate")
        
        return ". ".join(messages)
    
    def get_domain_info(self, domain: str) -> Dict:
        """Get information about a UPI domain"""
        
        domain = domain.lower()
        return {
            'domain': domain,
            'is_known': domain in self.known_domains,
            'bank_name': self.known_domains.get(domain, 'Unknown'),
            'all_known_domains': list(self.known_domains.keys())
        }
