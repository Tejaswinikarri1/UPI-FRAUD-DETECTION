import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import logging

logger = logging.getLogger(__name__)

class SMTPEmailService:
    def __init__(self):
        # Use environment variables for SMTP configuration
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', '587'))
        self.smtp_username = os.environ.get('SMTP_USERNAME', '')
        self.smtp_password = os.environ.get('SMTP_PASSWORD', '')
        self.from_email = os.environ.get('FROM_EMAIL', 'noreply@upifrauddetection.com')
        
    def send_otp_email(self, to_email, otp):
        """Send OTP verification email using SMTP"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = "UPI Fraud Detection - Email Verification"
            message["From"] = self.from_email
            message["To"] = to_email
            
            # Create the HTML content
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
            
            # Create plain text version
            text_content = f"""
            UPI Fraud Detection - Email Verification
            
            Your verification code is: {otp}
            
            This code will expire in 10 minutes.
            
            If you didn't request this verification, please ignore this email.
            
            UPI Fraud Detection System - Protecting Your Digital Payments
            """
            
            # Turn these into MIMEText objects
            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            
            # Add HTML/plain-text parts to MIMEMultipart message
            message.attach(part1)
            message.attach(part2)
            
            # If no SMTP credentials, log the OTP for development
            if not self.smtp_username or not self.smtp_password:
                logger.info(f"SMTP not configured. OTP for {to_email}: {otp}")
                print(f"=== EMAIL VERIFICATION CODE ===")
                print(f"Email: {to_email}")
                print(f"OTP: {otp}")
                print(f"===============================")
                return True
            
            # Create secure connection and send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_username, self.smtp_password)
                server.sendmail(self.from_email, to_email, message.as_string())
            
            logger.info(f"OTP email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send OTP email to {to_email}: {str(e)}")
            # Log the OTP for development purposes when email fails
            print(f"=== EMAIL FAILED - DEVELOPMENT OTP ===")
            print(f"Email: {to_email}")
            print(f"OTP: {otp}")
            print(f"Error: {str(e)}")
            print(f"=====================================")
            return False
    
    def send_welcome_email(self, to_email, name):
        """Send welcome email after successful registration"""
        try:
            # For now, just log the welcome message
            logger.info(f"Welcome email would be sent to {to_email} for user {name}")
            print(f"Welcome {name}! Registration completed for {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send welcome email to {to_email}: {str(e)}")
            return False

# Create global instance
smtp_email_service = SMTPEmailService()