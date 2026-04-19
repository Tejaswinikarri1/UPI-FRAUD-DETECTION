import pytesseract
import cv2
import numpy as np
import re
import os
import logging
from PIL import Image
from datetime import datetime
from typing import Dict, Optional

class OCRProcessor:
    """OCR processing service for UPI screenshot validation"""
    
    def __init__(self):
        # Configure Tesseract path if needed (uncomment for Windows)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # UPI-related patterns for text extraction
        self.amount_patterns = [
            r'₹\s*(\d+(?:,\d+)*(?:\.\d{2})?)',
            r'Rs\.?\s*(\d+(?:,\d+)*(?:\.\d{2})?)',
            r'INR\s*(\d+(?:,\d+)*(?:\.\d{2})?)',
            r'(\d+(?:,\d+)*(?:\.\d{2})?)\s*₹',
        ]
        
        self.upi_patterns = [
            r'([a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+)',
            r'UPI ID:?\s*([a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+)',
            r'To:?\s*([a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+)',
            r'From:?\s*([a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+)',
        ]
        
        self.transaction_id_patterns = [
            r'Transaction ID:?\s*([A-Z0-9]{10,})',
            r'Txn ID:?\s*([A-Z0-9]{10,})',
            r'Reference:?\s*([A-Z0-9]{10,})',
            r'UTR:?\s*([A-Z0-9]{10,})',
        ]
        
        self.date_patterns = [
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4})',
            r'([A-Za-z]{3,9}\s+\d{1,2},?\s+\d{2,4})',
        ]
        
        self.time_patterns = [
            r'(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp][Mm])?)',
        ]
    
    def process_screenshot(self, image_path: str) -> Dict:
        """Process UPI payment screenshot and extract information"""
        
        try:
            # Load and preprocess image
            processed_image = self._preprocess_image(image_path)
            
            # Extract text using OCR
            raw_text = pytesseract.image_to_string(processed_image, config='--psm 6')
            
            # Extract structured data
            extracted_data = self._extract_payment_info(raw_text)
            extracted_data['raw_text'] = raw_text
            extracted_data['image_path'] = image_path
            
            logging.info(f"OCR processing completed for {image_path}")
            return extracted_data
            
        except Exception as e:
            logging.error(f"Error processing screenshot {image_path}: {str(e)}")
            return {
                'error': str(e),
                'text': '',
                'amount': None,
                'upi_id': None,
                'transaction_id': None,
                'transaction_time': None,
                'confidence': 0.0
            }
    
    def _preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR results"""
        
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("Could not load image")
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Apply morphological operations to clean up
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Resize image if too small
        height, width = cleaned.shape
        if height < 300 or width < 300:
            scale_factor = max(300 / height, 300 / width)
            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        return cleaned
    
    def _extract_payment_info(self, text: str) -> Dict:
        """Extract payment information from OCR text"""
        
        text_clean = text.replace('\n', ' ').replace('\r', ' ')
        
        # Extract amount
        amount = self._extract_amount(text_clean)
        
        # Extract UPI IDs
        upi_ids = self._extract_upi_ids(text_clean)
        primary_upi = upi_ids[0] if upi_ids else None
        
        # Extract transaction ID
        transaction_id = self._extract_transaction_id(text_clean)
        
        # Extract date and time
        transaction_time = self._extract_datetime(text_clean)
        
        # Extract merchant/recipient name
        recipient_name = self._extract_recipient_name(text_clean)
        
        # Calculate confidence based on extracted information
        confidence = self._calculate_extraction_confidence(
            amount, primary_upi, transaction_id, transaction_time
        )
        
        return {
            'text': text,
            'amount': amount,
            'upi_id': primary_upi,
            'all_upi_ids': upi_ids,
            'transaction_id': transaction_id,
            'transaction_time': transaction_time,
            'recipient_name': recipient_name,
            'confidence': confidence
        }
    
    def _extract_amount(self, text: str) -> Optional[float]:
        """Extract transaction amount from text"""
        
        for pattern in self.amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    # Clean and convert amount
                    amount_str = matches[0].replace(',', '').replace(' ', '')
                    return float(amount_str)
                except ValueError:
                    continue
        
        return None
    
    def _extract_upi_ids(self, text: str) -> list:
        """Extract UPI IDs from text"""
        
        upi_ids = []
        
        for pattern in self.upi_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if '@' in match and match not in upi_ids:
                    upi_ids.append(match.lower())
        
        return upi_ids
    
    def _extract_transaction_id(self, text: str) -> Optional[str]:
        """Extract transaction ID from text"""
        
        for pattern in self.transaction_id_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        
        return None
    
    def _extract_datetime(self, text: str) -> Optional[datetime]:
        """Extract transaction date and time from text"""
        
        # Extract date
        date_str = None
        for pattern in self.date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                date_str = matches[0]
                break
        
        # Extract time
        time_str = None
        for pattern in self.time_patterns:
            matches = re.findall(pattern, text)
            if matches:
                time_str = matches[0]
                break
        
        if not date_str:
            return None
        
        # Combine date and time
        datetime_str = date_str
        if time_str:
            datetime_str += f" {time_str}"
        
        # Try to parse the datetime
        datetime_formats = [
            '%d-%m-%Y %H:%M:%S',
            '%d/%m/%Y %H:%M:%S',
            '%d-%m-%Y %H:%M',
            '%d/%m/%Y %H:%M',
            '%d-%m-%Y %I:%M %p',
            '%d/%m/%Y %I:%M %p',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%d %B %Y %H:%M:%S',
            '%d %B %Y %H:%M',
            '%d %B %Y %I:%M %p',
            '%d %B %Y',
            '%B %d, %Y %H:%M:%S',
            '%B %d, %Y %H:%M',
            '%B %d, %Y %I:%M %p',
            '%B %d, %Y',
        ]
        
        for fmt in datetime_formats:
            try:
                return datetime.strptime(datetime_str, fmt)
            except ValueError:
                continue
        
        logging.warning(f"Could not parse datetime: {datetime_str}")
        return None
    
    def _extract_recipient_name(self, text: str) -> Optional[str]:
        """Extract recipient name from text"""
        
        # Look for common patterns
        name_patterns = [
            r'To:?\s+([A-Za-z\s]+)(?:\n|@|\d)',
            r'Paid to:?\s+([A-Za-z\s]+)(?:\n|@|\d)',
            r'Receiver:?\s+([A-Za-z\s]+)(?:\n|@|\d)',
        ]
        
        for pattern in name_patterns:
            matches = re.findall(pattern, text, re.MULTILINE)
            if matches:
                name = matches[0].strip()
                if len(name) > 2 and len(name) < 50:  # Reasonable name length
                    return name
        
        return None
    
    def _calculate_extraction_confidence(self, amount, upi_id, transaction_id, transaction_time) -> float:
        """Calculate confidence score based on extracted information"""
        
        confidence = 0.0
        
        if amount is not None:
            confidence += 0.3
        
        if upi_id is not None:
            confidence += 0.3
        
        if transaction_id is not None:
            confidence += 0.2
        
        if transaction_time is not None:
            confidence += 0.2
        
        return confidence
    
    def validate_screenshot_authenticity(self, image_path: str) -> Dict:
        """Validate if screenshot appears authentic"""
        
        try:
            # Load image for analysis
            image = cv2.imread(image_path)
            if image is None:
                return {'is_authentic': False, 'reason': 'Could not load image'}
            
            authenticity_score = 1.0
            issues = []
            
            # Check 1: Image dimensions (screenshots usually have phone-like ratios)
            height, width = image.shape[:2]
            aspect_ratio = height / width
            
            if aspect_ratio < 1.5 or aspect_ratio > 2.5:
                authenticity_score -= 0.2
                issues.append("Unusual aspect ratio for mobile screenshot")
            
            # Check 2: Image quality consistency
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            variance = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            if variance < 100:  # Very low variance might indicate heavy editing
                authenticity_score -= 0.3
                issues.append("Unusually low image detail variance")
            
            # Check 3: Color distribution
            mean_color = np.mean(image, axis=(0, 1))
            if np.std(mean_color) < 10:  # Very uniform colors might be suspicious
                authenticity_score -= 0.2
                issues.append("Unusually uniform color distribution")
            
            # Check 4: Edge consistency
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (height * width)
            
            if edge_density < 0.01 or edge_density > 0.3:
                authenticity_score -= 0.2
                issues.append("Unusual edge density")
            
            is_authentic = authenticity_score > 0.5
            
            return {
                'is_authentic': is_authentic,
                'authenticity_score': max(authenticity_score, 0.0),
                'issues': issues,
                'image_stats': {
                    'dimensions': f"{width}x{height}",
                    'aspect_ratio': round(aspect_ratio, 2),
                    'variance': round(variance, 2),
                    'edge_density': round(edge_density, 4)
                }
            }
            
        except Exception as e:
            logging.error(f"Error validating screenshot authenticity: {str(e)}")
            return {
                'is_authentic': False,
                'reason': f"Validation error: {str(e)}",
                'authenticity_score': 0.0
            }
