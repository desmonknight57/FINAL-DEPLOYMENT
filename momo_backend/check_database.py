import sqlite3
import os
from datetime import datetime

def check_database():
    print("🔍 MTN MOMO USER INPUT DATA")
    print("=" * 60)
    
    # Check different possible locations for the database
    possible_paths = [
        'momo_backend/momo.db',
        'momo.db',
        './momo_backend/momo.db'
    ]
    
    db_path = None
    for path in possible_paths:
        if os.path.exists(path):
            db_path = path
            print(f"✅ Database found at: {path}")
            break
    
    if not db_path:
        print("❌ Database not found in any common locations!")
        print("\n📂 Checking current directory structure:")
        for root, dirs, files in os.walk('.'):
            level = root.replace('.', '').count(os.sep)
            indent = ' ' * 2 * level
            print(f'{indent}{os.path.basename(root)}/')
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                if '.db' in file or '.sqlite' in file:
                    print(f'{subindent}🎯 {file} ← DATABASE FILE!')
                else:
                    print(f'{subindent}{file}')
        return
    
    print(f"\n📊 Opening database: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [table[0] for table in cursor.fetchall()]
        
        print(f"📋 Tables found: {tables}")
        
        # Display USER REGISTRATION DATA
        print("\n" + "👥 USER REGISTRATIONS " + "="*40)
        if 'users' in tables:
            cursor.execute("SELECT * FROM users;")
            users = cursor.fetchall()
            
            if users:
                print(f"📊 Total registered users: {len(users)}")
                print("-" * 60)
                
                for user in users:
                    print(f"🆔 User ID: {user[0]}")
                    print(f"  📞 Phone: {user[1]}")
                    print(f"  👤 Full Name: {user[2]}")
                    print(f"  📧 Email: {user[3]}")
                    print(f"  🔐 PIN: {user[4]} (actual value)")
                    print(f"  ✅ Active: {user[5]}")
                    print(f"  🕒 Created: {user[6]}")
                    print("  " + "-" * 40)
            else:
                print("❌ No users registered yet")
        else:
            print("❌ 'users' table not found")
        
        # Display OTP DATA (System Generated & User Input)
        print("\n" + "🔐 OTP VERIFICATIONS " + "="*40)
        if 'otps' in tables:
            cursor.execute("SELECT * FROM otps ORDER BY created_at DESC;")
            otps = cursor.fetchall()
            
            if otps:
                print(f"📊 Total OTP records: {len(otps)}")
                print("-" * 60)
                
                for otp in otps:
                    print(f"🆔 OTP ID: {otp[0]}")
                    print(f"  📞 Phone: {otp[1]}")
                    print(f"  🔢 OTP Code: {otp[2]} (System Generated)")
                    print(f"  ✅ Used: {'Yes' if otp[3] else 'No'}")
                    print(f"  🕒 Created: {otp[4]}")
                    print(f"  ⏰ Expires: {otp[5]}")
                    
                    # Check if OTP is expired
                    if otp[5]:
                        try:
                            expires_at = datetime.strptime(otp[5], '%Y-%m-%d %H:%M:%S')
                            now = datetime.now()
                            status = "✅ Valid" if now < expires_at else "❌ Expired"
                            print(f"  📊 Status: {status}")
                        except:
                            print(f"  📊 Status: Unknown")
                    print("  " + "-" * 40)
            else:
                print("❌ No OTP records found")
        else:
            print("❌ 'otps' table not found")
        
        # Display LOGIN ATTEMPTS (User Input Data)
        print("\n" + "🚀 USER LOGIN ATTEMPTS " + "="*40)
        
        # Since we don't have a separate login_attempts table, we can infer from OTP usage
        if 'otps' in tables and 'users' in tables:
            cursor.execute("""
                SELECT o.phone, o.otp_code, o.is_used, o.created_at, u.full_name, u.pin_hash 
                FROM otps o 
                LEFT JOIN users u ON o.phone = u.phone 
                WHERE o.is_used = 1
                ORDER BY o.created_at DESC
            """)
            login_attempts = cursor.fetchall()
            
            if login_attempts:
                print(f"📊 Successful login attempts: {len(login_attempts)}")
                print("-" * 60)
                
                for attempt in login_attempts:
                    print(f"📞 Phone: {attempt[0]}")
                    print(f"👤 User: {attempt[4] or 'Unknown'}")
                    print(f"🔢 OTP Used: {attempt[1]} (User Entered)")
                    print(f"🔐 PIN Used: {attempt[5]} (User's PIN)")
                    print(f"🕒 Login Time: {attempt[3]}")
                    print("  " + "-" * 40)
            else:
                print("❌ No successful login attempts recorded")
        else:
            print("❌ Cannot display login attempts - required tables missing")
        
        # Display RECENT ACTIVITY SUMMARY
        print("\n" + "📈 RECENT ACTIVITY SUMMARY " + "="*40)
        
        try:
            # User registrations today
            cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(created_at) = DATE('now')")
            today_registrations = cursor.fetchone()[0]
            print(f"📅 Users registered today: {today_registrations}")
            
            # OTPs generated today
            cursor.execute("SELECT COUNT(*) FROM otps WHERE DATE(created_at) = DATE('now')")
            today_otps = cursor.fetchone()[0]
            print(f"📨 OTPs generated today: {today_otps}")
            
            # Successful logins today
            cursor.execute("SELECT COUNT(*) FROM otps WHERE is_used = 1 AND DATE(created_at) = DATE('now')")
            today_logins = cursor.fetchone()[0]
            print(f"🔓 Successful logins today: {today_logins}")
        except:
            print("📊 Activity summary not available")
        
        conn.close()
        print("\n✅ Database analysis completed successfully!")
        print("\n💡 TIP: This shows all user inputs from your MTN MoMo frontend!")
        print("📞 Phone numbers, 🔢 OTP codes, and 🔐 PINs are all visible!")
        
    except Exception as e:
        print(f"❌ Error reading database: {e}")

def display_raw_data():
    """Display raw database data for debugging"""
    print("\n" + "🔧 RAW DATABASE DATA (For Debugging) " + "="*40)
    
    possible_paths = ['momo_backend/momo.db', 'momo.db', './momo_backend/momo.db']
    db_path = None
    
    for path in possible_paths:
        if os.path.exists(path):
            db_path = path
            break
    
    if not db_path:
        print("❌ No database file found")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Show all tables and their raw data
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [table[0] for table in cursor.fetchall()]
        
        for table in tables:
            print(f"\n📋 RAW TABLE: {table}")
            cursor.execute(f"SELECT * FROM {table};")
            rows = cursor.fetchall()
            for row in rows:
                print(f"  {row}")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_database()
    
    # Uncomment the line below if you want to see raw data too
    # display_raw_data()