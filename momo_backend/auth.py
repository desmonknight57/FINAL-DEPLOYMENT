from database import get_db_connection, generate_otp
from sms_service import SMSService
from models import UserCreate, UserLogin, OTPRequest, OTPVerify
from datetime import datetime, timedelta
import secrets

sms_service = SMSService()

class AuthService:
    @staticmethod
    def register_user(user_data: UserCreate):
        print("=== REGISTRATION DATA RECEIVED ===")
        print(f"Phone: {user_data.phone}")
        print(f"Full Name: {user_data.full_name}")
        print(f"Email: {user_data.email}")
        print(f"PIN: {user_data.pin} (storing as plain text)")
        print("===================================")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Check if user already exists
            cursor.execute('SELECT id FROM users WHERE phone = ?', (user_data.phone,))
            if cursor.fetchone():
                return {"error": "User already exists with this phone number"}
            
            # Store PIN directly without hashing
            cursor.execute('''
                INSERT INTO users (phone, full_name, email, pin_hash)
                VALUES (?, ?, ?, ?)
            ''', (user_data.phone, user_data.full_name, user_data.email, user_data.pin))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            return {
                "message": "User registered successfully",
                "user_id": user_id,
                "phone": user_data.phone
            }
            
        except Exception as e:
            conn.rollback()
            return {"error": f"Registration failed: {str(e)}"}
        finally:
            conn.close()
    
    @staticmethod
    def request_otp(otp_request: OTPRequest):
        print("=== OTP REQUEST RECEIVED ===")
        print(f"Phone: {otp_request.phone}")
        print("=============================")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Check if user exists
            cursor.execute('SELECT id FROM users WHERE phone = ?', (otp_request.phone,))
            user = cursor.fetchone()
            
            if not user:
                return {"error": "User not found. Please register first."}
            
            # Generate OTP
            otp_code = generate_otp()
            expires_at = datetime.now() + timedelta(minutes=10)
            
            # Store OTP in database
            cursor.execute('''
                INSERT INTO otps (phone, otp_code, expires_at)
                VALUES (?, ?, ?)
            ''', (otp_request.phone, otp_code, expires_at))
            
            # Send OTP via SMS
            sms_sent = sms_service.send_otp(otp_request.phone, otp_code)
            
            if not sms_sent:
                return {"error": "Failed to send OTP. Please try again."}
            
            conn.commit()
            
            return {
                "message": "OTP sent successfully",
                "phone": otp_request.phone,
                "expires_in": "10 minutes"
            }
            
        except Exception as e:
            conn.rollback()
            return {"error": f"OTP request failed: {str(e)}"}
        finally:
            conn.close()
    
    @staticmethod
    def verify_otp_and_login(login_data: UserLogin):
        print("=== LOGIN ATTEMPT ===")
        print(f"Phone: {login_data.phone}")
        print(f"OTP Entered: {login_data.otp}")
        print(f"PIN Entered: {login_data.pin}")
        print("=====================")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Verify OTP
            cursor.execute('''
                SELECT id, otp_code, expires_at, is_used 
                FROM otps 
                WHERE phone = ? AND otp_code = ? AND is_used = FALSE
                ORDER BY created_at DESC 
                LIMIT 1
            ''', (login_data.phone, login_data.otp))
            
            otp_record = cursor.fetchone()
            
            if not otp_record:
                return {"error": "Invalid or expired OTP"}
            
            # Check if OTP is expired
            if datetime.now() > datetime.fromisoformat(otp_record['expires_at']):
                return {"error": "OTP has expired"}
            
            # Mark OTP as used
            cursor.execute('UPDATE otps SET is_used = TRUE WHERE id = ?', (otp_record['id'],))
            
            # Verify user and PIN
            cursor.execute('''
                SELECT id, phone, full_name, email, pin_hash 
                FROM users 
                WHERE phone = ? AND is_active = TRUE
            ''', (login_data.phone,))
            
            user = cursor.fetchone()
            
            if not user:
                return {"error": "User not found"}
            
            # Verify PIN directly without hashing
            if login_data.pin != user['pin_hash']:
                return {"error": "Invalid PIN"}
            
            # Generate token (simplified - in production use JWT)
            token = secrets.token_hex(32)
            
            conn.commit()
            
            return {
                "message": "Login successful",
                "access_token": token,
                "token_type": "bearer",
                "user": {
                    "id": user['id'],
                    "phone": user['phone'],
                    "full_name": user['full_name'],
                    "email": user['email']
                }
            }
            
        except Exception as e:
            conn.rollback()
            return {"error": f"Login failed: {str(e)}"}
        finally:
            conn.close()