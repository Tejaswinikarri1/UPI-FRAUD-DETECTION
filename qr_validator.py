import cv2
import numpy as np
from PIL import Image
import io
import re
from upi_validator import UPIValidator

# ✅ FIXED: Proper safe import for pyzbar (handles DLL errors too)
try:
    from pyzbar import pyzbar
    # test if usable
    pyzbar.decode
    PYZBAR_AVAILABLE = True
except Exception:
    PYZBAR_AVAILABLE = False
    pyzbar = None
    print("Warning: pyzbar/zbar not properly installed. QR disabled.")


class QRCodeValidator:
    def __init__(self):
        self.upi_validator = UPIValidator()
        
    def validate_qr_code(self, image_data):
        """
        Validate QR code from image data
        """
        try:
            image = Image.open(io.BytesIO(image_data))
            
            # ✅ If QR not available → safe return
            if not PYZBAR_AVAILABLE:
                return {
                    'success': False,
                    'error': 'QR feature disabled (zbar not installed)',
                    'results': []
                }
            
            opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            qr_codes = pyzbar.decode(opencv_image)
            
            results = []
            for qr_code in qr_codes:
                try:
                    qr_data = qr_code.data.decode('utf-8')
                    analysis = self._analyze_qr_data(qr_data)
                    results.append(analysis)
                except Exception as e:
                    print(f"Error processing QR code: {e}")
                    continue
            
            return {
                'success': True,
                'results': results,
                'total_codes': len(qr_codes)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'results': []
            }
    
    def _analyze_qr_data(self, qr_data):
        result = {
            'raw_data': qr_data,
            'type': 'unknown',
            'upi_info': None,
            'is_fraud': False,
            'fraud_score': 0.0,
            'fraud_indicators': [],
            'fraud_level': 'Low'
        }
        
        if self._is_upi_qr(qr_data):
            result['type'] = 'UPI'
            result['upi_info'] = self._parse_upi_data(qr_data)
            
            if result['upi_info'] and result['upi_info'].get('pa'):
                upi_validation = self.upi_validator.validate_upi_id(result['upi_info']['pa'])
                result['upi_validation'] = upi_validation
                
                fraud_analysis = self._calculate_fraud_score(result)
                result.update(fraud_analysis)
        
        elif self._is_url_qr(qr_data):
            result['type'] = 'URL'
            result.update(self._analyze_url(qr_data))
        
        elif self._is_text_qr(qr_data):
            result['type'] = 'TEXT'
            result.update(self._analyze_text(qr_data))
        
        return result
    
    def _is_upi_qr(self, data):
        patterns = [r'upi://pay', r'pa=[\w\.-]+@[\w\.-]+']
        return any(re.search(p, data, re.IGNORECASE) for p in patterns)
    
    def _is_url_qr(self, data):
        return bool(re.search(r'https?://|www\.', data, re.IGNORECASE))
    
    def _is_text_qr(self, data):
        return len(data) > 0 and not self._is_upi_qr(data) and not self._is_url_qr(data)
    
    def _parse_upi_data(self, data):
        params = {
            'pa': r'pa=([\w\.-]+@[\w\.-]+)',
            'pn': r'pn=([^&]+)',
            'am': r'am=([\d.]+)',
        }
        
        result = {}
        for k, p in params.items():
            m = re.search(p, data, re.IGNORECASE)
            if m:
                result[k] = m.group(1)
        return result
    
    def _calculate_fraud_score(self, result):
        score = 0.0
        indicators = []
        
        upi = result.get('upi_info', {})
        
        if upi.get('am'):
            try:
                amt = float(upi['am'])
                if amt == 1.0:
                    score += 0.3
                    indicators.append('₹1 suspicious')
            except:
                pass
        
        level = 'High' if score >= 0.7 else 'Medium' if score >= 0.4 else 'Low'
        
        return {
            'fraud_score': score,
            'fraud_indicators': indicators,
            'fraud_level': level,
            'is_fraud': score >= 0.5
        }
    
    def _analyze_url(self, data):
        score = 0.5 if 'bit.ly' in data else 0.2
        return {
            'fraud_score': score,
            'fraud_indicators': ['Suspicious URL'],
            'fraud_level': 'Medium',
            'is_fraud': score >= 0.5
        }
    
    def _analyze_text(self, data):
        score = 0.5 if 'free' in data.lower() else 0.2
        return {
            'fraud_score': score,
            'fraud_indicators': ['Suspicious text'],
            'fraud_level': 'Medium',
            'is_fraud': score >= 0.5
        }