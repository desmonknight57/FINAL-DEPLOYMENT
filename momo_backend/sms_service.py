import requests
from decouple import config
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SMSService:
    def __init__(self):
        # For Uganda, you can use services like:
        # - Africa's Talking
        # - Twilio
        # - Local Ugandan SMS gateways
        self.api_key = config('SMS_API_KEY', default='your_sms_api_key')
        self.api_secret = config('SMS_API_SECRET', default='your_sms_api_secret')
        self.sender_id = config('SMS_SENDER_ID', default='MTNMoMo')
    
    def send_otp(self, phone: str, otp: str) -> bool:
        """
        Send OTP via SMS to Ugandan phone number
        You'll need to integrate with a real SMS gateway service
        """
        try:
            # Example using Africa's Talking (popular in Africa)
            # You'll need to sign up and get actual credentials
            
            # For demo purposes, we'll just log the OTP
            logger.info(f"OTP for {phone}: {otp}")
            print(f"DEMO - OTP sent to {phone}: {otp}")
            
            # Uncomment and configure with real SMS service:
            """
            headers = {
                'ApiKey': self.api_key,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {
                'username': 'your_username',
                'to': phone,
                'message': f'Your MTN MoMo verification code is: {otp}',
                'from': self.sender_id
            }
            
            response = requests.post(
                'https://api.africastalking.com/version1/messaging',
                headers=headers,
                data=data
            )
            
            return response.status_code == 200
            """
            
            return True  # For demo purposes
            
        except Exception as e:
            logger.error(f"SMS sending failed: {e}")
            return False

# Alternative: Twilio setup for Uganda
class TwilioService:
    def __init__(self):
        from twilio.rest import Client
        self.account_sid = config('TWILIO_ACCOUNT_SID')
        self.auth_token = config('TWILIO_AUTH_TOKEN')
        self.client = Client(self.account_sid, self.auth_token)
        self.phone_number = config('TWILIO_PHONE_NUMBER')
    
    def send_otp(self, phone: str, otp: str) -> bool:
        try:
            message = self.client.messages.create(
                body=f'Your MTN MoMo verification code is: {otp}',
                from_=self.phone_number,
                to=phone
            )
            return True
        except Exception as e:
            logger.error(f"Twilio SMS failed: {e}")
            return False