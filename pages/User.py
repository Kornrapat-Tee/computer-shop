import streamlit as st
import json
from pathlib import Path
import random
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# File paths
BASE_DIR = Path(__file__).parent.parent
USERS_FILE = BASE_DIR / "data" / "users.json"

# Default users
default_users = {
    "admin": {
        "password": "12345",
        "role": "admin",
        "email": "admin@example.com"
    },
    "user": {
        "password": "user123",
        "role": "user",
        "email": "user@example.com"
    }
}

def load_users():
    """Load users from JSON file"""
    try:
        if USERS_FILE.exists():
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default_users
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการโหลดข้อมูลผู้ใช้: {str(e)}")
        return default_users

def save_users(users):
    """Save users to JSON file"""
    try:
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการบันทึกข้อมูล: {str(e)}")
        return False

def check_credentials(username, password):
    """Check login credentials"""
    users = load_users()
    return username in users and users[username]['password'] == password

def init_users():
    """Initialize users.json if not exists"""
    try:
        # Create data directory if not exists
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # Always write default users
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_users, f, indent=4, ensure_ascii=False)
        print("Created/Updated users file")
        return True
    except Exception as e:
        print(f"Error initializing users: {e}")
        return False

def main():
    # Initialize users.json first
    init_users()
    
    st.title("สวัสดี ยินดีต้อนรับเข้าใช้งาน")
    
    # Initialize session state
    if "login_correct" not in st.session_state:
        st.session_state.login_correct = False
    if "current_user" not in st.session_state:
        st.session_state.current_user = None
    
    tab1, tab2 = st.tabs(["เข้าสู่ระบบ", "สมัครสมาชิก"])
    
    with tab1:
        if not st.session_state.login_correct:
            with st.form("login_form"):
                username = st.text_input("ชื่อผู้ใช้งาน")
                password = st.text_input("รหัสผ่าน", type="password")
                submitted = st.form_submit_button("เข้าสู่ระบบ")
                
                if submitted:
                    if check_credentials(username, password):
                        st.session_state.login_correct = True
                        st.session_state.current_user = username
                        users = load_users()
                        st.success(f"✅ เข้าสู่ระบบสำเร็จ! (role: {users[username]['role']})")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง")
        else:
            st.success(f"ยินดีต้อนรับคุณ {st.session_state.current_user}")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("ไปยังหน้าโปรไฟล์"):
                    st.switch_page("pages/Profile.py")
            with col2:
                if st.button("ออกจากระบบ"):
                    st.session_state.login_correct = False
                    st.session_state.current_user = None
                    st.rerun()

# เรียกใช้ main เมื่อเริ่มต้นโปรแกรม
if __name__ == "__main__":
    main()