import os
import random
import string
import logging
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.api_key = os.environ.get('SENDGRID_API_KEY')
        if not self.api_key:
            logger.error("SENDGRID_API_KEY not found in environment variables")
            self.sg = None
        else:
            self.sg = SendGridAPIClient(self.api_key)
    
    def generate_otp(self, length=6):
        """Generate a random OTP"""
        return ''.join(random.choices(string.digits, k=length))
    
    def send_otp_email(self, email, otp, purpose="registration"):
        """Send OTP email for verification"""
        if not self.sg:
            logger.error("SendGrid client not initialized")
            return False
        
        try:
            subject = "UPI Fraud Detection - Email Verification"
            
            html_content = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #1a1a1a; color: #ffffff; padding: 20px;">
                <div style="text-align: center; padding: 20px; background-color: #2d2d2d; border-radius: 10px;">
                    <h1 style="color: #00d4aa; margin-bottom: 20px;">
                        🛡️ UPI Fraud Detection
                    </h1>
                    <h2 style="color: #ffffff; margin-bottom: 30px;">Email Verification</h2>
                    
                    <div style="background-color: #3d3d3d; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <p style="font-size: 18px; margin-bottom: 20px;">Your verification code is:</p>
                        <div style="font-size: 36px; font-weight: bold; color: #00d4aa; letter-spacing: 8px; margin: 20px 0;">
                            {otp}
                        </div>
                        <p style="color: #cccccc; font-size: 14px;">This code will expire in 10 minutes</p>
                    </div>
                    
                    <p style="color: #cccccc; margin-top: 30px;">
                        If you didn't request this verification, please ignore this email.
                    </p>
                    
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #555555;">
                        <p style="color: #888888; font-size: 12px;">
                            UPI Fraud Detection System - Protecting Your Digital Payments
                        </p>
                    </div>
                </div>
            </div>
            """
            
            text_content = f"""
            UPI Fraud Detection - Email Verification
            
            Your verification code is: {otp}
            
            This code will expire in 10 minutes.
            
            If you didn't request this verification, please ignore this email.
            
            UPI Fraud Detection System - Protecting Your Digital Payments
            """
            
            message = Mail(
                from_email=('noreply@upifrauddetection.com', 'UPI Fraud Detection'),
                to_emails=email,
                subject=subject,
                html_content=html_content,
                plain_text_content=text_content
            )
            
            response = self.sg.send(message)
            logger.info(f"OTP email sent successfully to {email}, status code: {response.status_code}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send OTP email to {email}: {str(e)}")
            return False
    
    def send_welcome_email(self, email, name):
        """Send welcome email after successful registration"""
        if not self.sg:
            logger.error("SendGrid client not initialized")
            return False
        
        try:
            subject = "Welcome to UPI Fraud Detection System!"
            
            html_content = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background-color: #1a1a1a; color: #ffffff; padding: 20px;">
                <div style="text-align: center; padding: 20px; background-color: #2d2d2d; border-radius: 10px;">
                    <h1 style="color: #00d4aa; margin-bottom: 20px;">
                        🛡️ Welcome to UPI Fraud Detection!
                    </h1>
                    
                    <p style="font-size: 18px; margin-bottom: 30px;">
                        Hi {name},
                    </p>
                    
                    <p style="margin-bottom: 20px;">
                        Your account has been successfully created and verified. You can now start protecting your digital payments with our advanced fraud detection system.
                    </p>
                    
                    <div style="background-color: #3d3d3d; padding: 20px; border-radius: 8px; margin: 20px 0;">
                        <h3 style="color: #00d4aa; margin-bottom: 15px;">Available Features:</h3>
                        <ul style="text-align: left; color: #cccccc;">
                            <li>UPI ID Validation</li>
                            <li>QR Code Analysis</li>
                            <li>Payment Screenshot Verification</li>
                            <li>Real-time Fraud Detection</li>
                            <li>Transaction History Tracking</li>
                        </ul>
                    </div>
                    
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #555555;">
                        <p style="color: #888888; font-size: 12px;">
                            Stay safe and keep your digital payments secure!
                        </p>
                    </div>
                </div>
            </div>
            """
            
            message = Mail(
                from_email=('noreply@upifrauddetection.com', 'UPI Fraud Detection'),
                to_emails=email,
                subject=subject,
                html_content=html_content
            )
            
            response = self.sg.send(message)
            logger.info(f"Welcome email sent successfully to {email}, status code: {response.status_code}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send welcome email to {email}: {str(e)}")
            return False

# Global email service instance
email_service = EmailService()