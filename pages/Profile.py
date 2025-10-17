import streamlit as st
import pandas as pd
import sys
from datetime import datetime
import json
import os
from pathlib import Path
import time

sys.path.append("..")
from session_state import check_authentication

# Add function to load users
def load_users():
    """Load users from JSON file"""
    users_file = Path(__file__).parent.parent / "data" / "users.json"
    try:
        if users_file.exists():
            with open(users_file, 'r') as f:
                return json.load(f)
        return {}
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการโหลดข้อมูลผู้ใช้")
        return {}

def get_user_role(username):
    """Get user role from users data"""
    try:
        users = load_users()
        if username in users:
            return users[username].get('role', 'user')
        return 'user'  # Default role if user not found
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการโหลดข้อมูลผู้ใช้: {str(e)}")
        return 'user'

# Load users at the start
users = load_users()

# กำหนด path สำหรับไฟล์ orders.json
BASE_DIR = Path(__file__).parent.parent
ORDERS_FILE = BASE_DIR / "data" / "orders.json"

def load_orders():
    """โหลดข้อมูลคำสั่งซื้อจากไฟล์"""
    try:
        if ORDERS_FILE.exists():
            with open(ORDERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการโหลดข้อมูล: {str(e)}")
        return []

def save_orders(orders):
    """บันทึกข้อมูลคำสั่งซื้อลงไฟล์"""
    try:
        ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(ORDERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(orders, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการบันทึกข้อมูล: {str(e)}")
        return False

# โหลด DataFrame
@st.cache_data
def load_data():
    data = {
        'รหัสสินค้า': ['COM001', 'COM002', 'COM003'],
        'ชื่อรุ่น': ['Gaming PC', 'Office PC', 'Designer PC'],
        'ราคา': [75000, 35000, 150000],
    }
    return pd.DataFrame(data)

df = load_data()

# แก้ไขส่วนการตรวจสอบสิทธิ์และการแสดงผล
if not check_authentication():
    st.set_page_config(initial_sidebar_state="collapsed")
    st.warning("กรุณาล็อกอินก่อนเข้าใช้งาน")
    if st.button("กลับไปหน้าล็อกอิน"):
        st.switch_page("pages/User.py")
    st.stop()

# ดึงข้อมูลผู้ใช้
current_user = st.session_state["current_user"]
role = get_user_role(current_user)
st.title(f"สวัสดีคุณ {current_user}")

# แสดงข้อมูลผู้ใช้
col1, col2 = st.columns(2)
with col1:
    st.write("### ข้อมูลส่วนตัว")
    st.write(f"ชื่อผู้ใช้: {current_user}")
    st.write(f"สถานะ: {'ผู้ดูแลระบบ' if role == 'admin' else 'ผู้ใช้งาน'}")

with col2:
    st.write("### สถิติการใช้งาน")
    st.write("เข้าสู่ระบบล่าสุด: วันนี้")

# แยกการแสดงผลตาม role
if role == "admin":
    # โค้ดส่วน admin...
    st.write("### ส่วนผู้ดูแลระบบ")
    
    # โหลดข้อมูลคำสั่งซื้อทั้งหมด
    orders = load_orders()
    
    if orders:
        # เพิ่มตัวกรองสถานะ
        status_filter = st.multiselect(
            "กรองตามสถานะ",
            ["ทั้งหมด", "ชำระเงินแล้ว", "รอดำเนินการ", "จัดส่งแล้ว", "ยกเลิก"],
            default=["ทั้งหมด"]
        )

        # แสดงรายการคำสั่งซื้อทั้งหมด
        st.write(f"### รายการคำสั่งซื้อทั้งหมด ({len(orders)} รายการ)")
        
        for order in reversed(orders):  # แสดงรายการล่าสุดก่อน
            # ตรวจสอบตัวกรอง
            if "ทั้งหมด" not in status_filter and order['status'] not in status_filter:
                continue
                
            with st.expander(f"คำสั่งซื้อ: {order['order_id']} - {order['timestamp']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("### ข้อมูลลูกค้า")
                    st.write(f"ชื่อ: {order['customer']['name']}")
                    st.write(f"อีเมล: {order['customer']['email']}")
                    st.write(f"เบอร์โทร: {order['customer']['phone']}")
                    st.write(f"ที่อยู่: {order['customer']['address']}")
                    
                    st.write("### สถานะ")
                    status = st.selectbox(
                        "สถานะการจัดส่ง",
                        ["รอดำเนินการ", "กำลังจัดส่ง", "จัดส่งแล้ว", "ยกเลิก"],
                        key=f"status_{order['order_id']}",
                        index=["รอดำเนินการ", "กำลังจัดส่ง", "จัดส่งแล้ว", "ยกเลิก"].index(order['shipping_status'])
                    )
                    
                    # ปุ่มอัพเดทสถานะ
                    if st.button("อัพเดทสถานะ", key=f"update_{order['order_id']}"):
                        order['shipping_status'] = status
                        if save_orders(orders):
                            st.success("อัพเดทสถานะเรียบร้อย")
                            st.rerun()
                
                with col2:
                    st.write("### รายการสินค้า")
                    for item in order['items']:
                        try:
                            # ตรวจสอบรูปแบบข้อมูลและแสดงผลตามโครงสร้าง
                            if isinstance(item, dict):
                                if 'model' in item:
                                    # โครงสร้างข้อมูลแบบใหม่
                                    st.write(f"- {item['model']} (฿{item['price']:,})")
                                elif 'data' in item:
                                    # โครงสร้างข้อมูลแบบเก่า
                                    st.write(f"- {item['data']['ชื่อรุ่น']} (฿{item['data']['ราคา']:,})")
                                else:
                                    st.error("ไม่พบข้อมูลสินค้าที่ถูกต้อง")
                        except Exception as e:
                            st.error(f"เกิดข้อผิดพลาดในการแสดงข้อมูลสินค้า: {str(e)}")
                            st.write("ข้อมูลดิบ:", item)  # แสดงข้อมูลดิบเพื่อการตรวจสอบ
    
                    st.write(f"**ยอดรวม: ฿{order['total']:,}**")
                    st.write(f"วิธีชำระเงิน: {order['payment_method']}")
    else:
        st.info("ยังไม่มีคำสั่งซื้อในระบบ")
else:
    # โค้ดส่วน user...
    st.write("### ส่วนผู้ใช้งานทั่วไป")
    # แก้ไขส่วนการแสดงรายการสั่งซื้อล่าสุด
    if 'last_order' in st.session_state and 'show_order' in st.session_state:
        if st.session_state.show_order and st.session_state.last_order:
            st.success("คำสั่งซื้อใหม่!")
            
            # สร้างรหัสคำสั่งซื้อ
            import uuid
            order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
            
            # แสดงรหัสคำสั่งซื้อ
            st.write(f"### รหัสคำสั่งซื้อ: {order_id}")
            
            # แสดงรายการสินค้า
            st.write("### รายการสั่งซื้อล่าสุด")
            total = 0
            for item in st.session_state.last_order['items']:
                st.write(f"- {item['model']} (฿{item['price']:,})")
                total += item['price']
            st.write(f"**รวมทั้งหมด: ฿{total:,}**")
            
            # ส่วนข้อมูลการจัดส่ง
            st.write("### ข้อมูลการจัดส่ง")
            col_ship1, col_ship2 = st.columns(2)
            with col_ship1:
                name = st.text_input("ชื่อผู้ใช้", value=current_user, disabled=True)
                email = st.text_input("อีเมล", value=users[current_user]["email"], disabled=True)
            with col_ship2:
                phone = st.text_input("เบอร์โทรศัพท์")
                address = st.text_area("ที่อยู่จัดส่ง")

            # แสดงฟอร์มชำระเงิน
            st.write("### ชำระเงินด้วยบัตรเครดิต/เดบิต")
            with st.form("payment_form"):
                st.write(f"ยอดชำระ: ฿{st.session_state.last_order['total']:,}")

                # สร้าง mock data สำหรับบัตรที่บันทึกไว้
                if 'saved_cards' not in st.session_state:
                    st.session_state.saved_cards = {
                        "4111111111111111": {
                            "name": "JOHN DOE",
                            "exp_month": "12",
                            "exp_year": "2025",
                            "balance": 1000000
                        },
                        "5111111111111111": {
                            "name": "JANE DOE",
                            "exp_month": "06",
                            "exp_year": "2024",
                            "balance": 500000
                        }
                    }

                # สร้างตัวเลือกบัตร
                card_options = {}
                for num, card in st.session_state.saved_cards.items():
                    last_4_digits = num[-4:]
                    exp = f"{card['exp_month']}/{card['exp_year']}"
                    option_text = f"{card['name']} (*{last_4_digits}) - หมดอายุ {exp}"
                    card_options[option_text] = (num, card)
                
                selected_card = st.selectbox(
                    "เลือกบัตรที่ต้องการใช้",
                    options=list(card_options.keys())
                )
                
                if selected_card:
                    card_number, card = card_options[selected_card]
                    st.info(f"💰 ยอดเงินคงเหลือ: ฿{card['balance']:,}")
                    cvv = st.text_input("CVV", type="password", help="รหัส 3 หลักด้านหลังบัตร")

                submitted = st.form_submit_button("ยืนยันการชำระเงิน")

                # แก้ไขส่วนการประมวลผลเมื่อกดปุ่มยืนยันการชำระเงิน
                if submitted:
                    if not all([phone, address, cvv]):
                        st.error("กรุณากรอกข้อมูลให้ครบถ้วน")
                    else:
                        with st.spinner("กำลังดำเนินการ..."):
                            time.sleep(1)  # จำลองการประมวลผล
                            
                            try:
                                # ตรวจสอบยอดเงิน
                                total_amount = st.session_state.last_order['total']
                                current_balance = card['balance']
                                
                                # ตรวจสอบว่ามียอดเงินพอหรือไม่
                                if total_amount > current_balance:
                                    st.error(f"❌ ยอดเงินไม่เพียงพอ (ยอดเงินคงเหลือ: ฿{current_balance:,})")
                                else:
                                    # คำนวณยอดเงินคงเหลือ
                                    remaining_balance = current_balance - total_amount
                                    
                                    # อัพเดทยอดเงินในบัตร
                                    st.session_state.saved_cards[card_number]['balance'] = remaining_balance
                                    
                                    # สร้างข้อมูลคำสั่งซื้อ
                                    new_order = {
                                        'order_id': order_id,
                                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        'customer': {
                                            'name': name,
                                            'email': users[current_user]["email"],
                                            'phone': phone,
                                            'address': address
                                        },
                                        'items': st.session_state.last_order['items'],  # เพิ่มรายการสินค้าโดยตรง
                                        'total': total_amount,
                                        'payment_method': 'บัตรเครดิต/เดบิต',
                                        'payment_details': {
                                            'card_number': f"XXXX-XXXX-XXXX-{card_number[-4:]}",
                                            'card_name': card['name'],
                                            'amount_paid': total_amount,
                                            'remaining_balance': remaining_balance
                                        },
                                        'status': 'ชำระเงินแล้ว',
                                        'shipping_status': 'รอดำเนินการ'
                                    }

                                    # บันทึกคำสั่งซื้อ
                                    orders = load_orders()
                                    orders.append(new_order)
                                    if save_orders(orders):
                                        st.success(f"""
                                        ✅ ชำระเงินสำเร็จ!
                                        💰 ยอดชำระ: ฿{total_amount:,}
                                        💳 ยอดเงินคงเหลือ: ฿{remaining_balance:,}
                                        """)
                                        st.balloons()
                                        
                                        # รีเซ็ตข้อมูลการสั่งซื้อ
                                        st.session_state.cart = []
                                        st.session_state.last_order = None
                                        st.session_state.show_order = False
                                        
                                        time.sleep(2)
                                        st.rerun()
                            except Exception as e:
                                st.error(f"เกิดข้อผิดพลาดในการชำระเงิน: {str(e)}")

# แสดงประวัติการสั่งซื้อ
st.markdown("---")
st.header("ประวัติการสั่งซื้อ")

# โหลดข้อมูลคำสั่งซื้อจากไฟล์
orders = load_orders()
user_orders = [order for order in orders 
               if order['customer']['email'] == users.get(current_user, {}).get("email")]

# Update the order history display section
if user_orders:
    for order in reversed(user_orders):
        with st.expander(f"คำสั่งซื้อ: {order['order_id']} - {order['timestamp']}"):
            col1, col2 = st.columns(2)
            
            # Left column - Status and cancel button
            with col1:
                st.write("### สถานะ")
                st.write(f"**การชำระเงิน:** {order['status']}")
                st.write(f"**การจัดส่ง:** {order['shipping_status']}")
                
                # Cancel button logic
                if order['status'] != 'ยกเลิก':
                    if st.button("ยกเลิกคำสั่งซื้อ", key=f"cancel_{order['order_id']}"):
                        if order['shipping_status'] == 'จัดส่งแล้ว':
                            st.error("ไม่สามารถยกเลิกคำสั่งซื้อที่จัดส่งแล้วได้")
                        else:
                            order['status'] = 'ยกเลิก'
                            order['shipping_status'] = 'ยกเลิก'
                            order['cancel_details'] = {
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'cancelled_by': current_user
                            }
                            if save_orders(orders):
                                st.success("ยกเลิกคำสั่งซื้อเรียบร้อย")
                                time.sleep(1)
                                st.rerun()
                else:
                    st.error("คำสั่งซื้อถูกยกเลิกแล้ว")
                    if 'cancel_details' in order:
                        st.write(f"ยกเลิกเมื่อ: {order['cancel_details']['timestamp']}")
            
            # Right column - Shipping info and items
            with col2:
                st.write("### ข้อมูลการจัดส่ง")
                st.write(f"ชื่อ: {order['customer']['name']}")
                st.write(f"เบอร์โทร: {order['customer']['phone']}")
                st.write(f"ที่อยู่: {order['customer']['address']}")
                
                st.write("### รายการสินค้า")
                for item in order['items']:
                    try:
                        # ตรวจสอบโครงสร้างข้อมูลและแสดงผลตามที่มี
                        if 'data' in item:
                            # โครงสร้างข้อมูลแบบเก่า
                            st.write(f"- {item['data']['ชื่อรุ่น']} (฿{item['data']['ราคา']:,})")
                        elif 'model' in item:
                            # โครงสร้างข้อมูลแบบใหม่
                            st.write(f"- {item['model']} (฿{item['price']:,})")
                        else:
                            st.error(f"ไม่สามารถแสดงข้อมูลสินค้าได้")
                    except Exception as e:
                        st.error(f"เกิดข้อผิดพลาดในการแสดงข้อมูลสินค้า: {str(e)}")
    
                st.write(f"**ยอดรวม: ฿{order['total']:,}**")
                st.write(f"**วิธีชำระเงิน:** {order['payment_method']}")
else:
    st.info("ยังไม่มีประวัติการสั่งซื้อ")
