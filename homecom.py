import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from streamlit_image_select import image_select
import sys
import requests
from datetime import datetime
from pathlib import Path
sys.path.append(".")
from session_state import check_authentication

# เพิ่ม API configuration
DIFY_API_URL = "https://cloud.dify.ai/app/5d8737fc-1d82-4926-9222-3fc7e05b9ee0/workflow"
DIFY_API_KEY = "app-dYN5owv3gqWs083WNtXC9lcr"  # ใส่ API key ของคุณที่นี่

#หัวเรื่อง
st.title("Computer Shop")
st.write("ยินดีต้อนรับสู่ร้านคอมพิวเตอร์")

# เพิ่ม Dify Chatbot
st.subheader("💬 สอบถามข้อมูลเพิ่มเติม")
components.html(
    """
    <iframe
        src="https://udify.app/chatbot/J9Un6AUNk3ueSXl8"
        style="width: 100%; height: 700px; border: none; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);"
        allow="microphone"
    ></iframe>
    """,
    height=750  # ปรับความสูงตามต้องการ
)

# เพิ่ม session state สำหรับการเช็คสถานะล็อกอินและการชำระเงิน
if 'user' not in st.session_state:
    st.session_state.user = None
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'checkout' not in st.session_state:
    st.session_state.checkout = False
if 'orders' not in st.session_state:
    st.session_state.orders = []  # เพิ่ม orders ใน session state

# โหลดข้อมูลสินค้า
def load_data():
    try:
        df = pd.read_csv(r'c:\Users\DELL\Desktop\Com-shop-pleng (1).csv')
        
        # แปลงราคาให้เป็นตัวเลข
        price_columns = ['JIB', 'Advice', 'IT city']
        for col in price_columns:
            if col in df.columns:
                # แทนที่ค่าที่ไม่ต้องการด้วย NaN
                df[col] = df[col].replace(['?', '', 'N/A', '-'], pd.NA)
                # แปลงราคาเป็นตัวเลข
                df[col] = (df[col]
                          .astype(str)
                          .str.replace(',', '')
                          .replace('nan', '0')
                          .pipe(pd.to_numeric, errors='coerce')
                          .fillna(0))

        # สร้างคอลัมน์สเปคที่ไม่มีค่า NaN หรือ ?
        df['สเปค'] = df.apply(lambda row: '\n'.join([
            f"{col}: {row[col]}" for col in df.columns 
            if col not in price_columns 
            and pd.notna(row[col]) 
            and row[col] != '?' 
            and row[col] != '-'
            and str(row[col]).strip() != ''
        ]), axis=1)
        
        return df
        
    except FileNotFoundError:
        st.error("ไม่พบไฟล์ข้อมูลสินค้า")
        return pd.DataFrame()
    except pd.errors.EmptyDataError:
        st.error("ไฟล์ CSV ว่างเปล่า")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาด: {str(e)}")
        return pd.DataFrame()


        # แปลงราคาให้เป็นตัวเลข
        price_columns = ['JIB', 'Advice', 'IT city']
        for col in price_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Debug info
        st.sidebar.write("Debug Info:")
        st.sidebar.write("Columns:", df.columns.tolist())
        st.sidebar.write("Rows:", len(df))
        return df
        
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการโหลดข้อมูล: {str(e)}")
        return pd.DataFrame()
    
# โหลดข้อมูล
df = load_data()

# เพิ่มช่องค้นหา
st.markdown("""
    <style>
        .search-container {
            margin: 20px;
            padding: 15px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .search-title {
            font-size: 18px;
            font-weight: 500;
            margin-bottom: 10px;
            color: #2c3e50;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="search-container">', unsafe_allow_html=True)
search_query = st.text_input("🔍 ค้นหารุ่นคอมพิวเตอร์", help="พิมพ์ชื่อรุ่นที่ต้องการค้นหา")
st.markdown('</div>', unsafe_allow_html=True)

# กรองข้อมูลตามการค้นหา
if search_query:
    filtered_df = df[df['Model'].str.contains(search_query, case=False, na=False)]
else:
    filtered_df = df

# แก้ไขส่วน CSS
st.markdown("""
    <style>
        /* ลบกรอบข้างบน */
        .block-container {
            padding: 0 !important;
        }
        .element-container {
            margin: 0 !important;
        }
        header {
            display: none !important;
        }
        
        /* ปรับแต่งการ์ดสินค้า */
        .product-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 25px;
            padding: 20px;
        }
        .product-card {
            background: white;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
            margin-bottom: 20px;
            border: 1px solid #e0e0e0;
        }
        .product-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        }
        .product-title {
            font-size: 20px;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 12px;
            line-height: 1.4;
        }
        .product-id {
            font-size: 16px;
            color: #666;
            margin-bottom: 15px;
            padding: 5px 0;
            border-bottom: 1px solid #eee;
        }
        .specs {
            max-height: 200px;
            overflow-y: auto;
            padding: 12px;
            background-color: #f8f9fa;
            border-radius: 8px;
            margin: 12px 0;
            font-size: 14px;
            color: #555;
            line-height: 1.6;
            border: 1px solid #e9ecef;
        }
        .specs::-webkit-scrollbar {
            width: 8px;
        }
        .specs::-webkit-scrollbar-track {
            background: #f1f1f1;
            border-radius: 4px;
        }
        .specs::-webkit-scrollbar-thumb {
            background: #888;
            border-radius: 4px;
        }
        .price-section {
            display: flex;
            justify-content: space-between;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #eee;
        }
        .stButton > button {
            width: 100%;
            height: auto;
            white-space: pre-wrap;
            padding: 12px;
            margin: 5px 0;
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.3s;
            background-color: #ffffff;
            border: 1px solid #ddd;
        }
        .stButton > button:hover {
            background-color: #f8f9fa;
            border-color: #28a745;
            transform: translateY(-2px);
        }
    </style>
""", unsafe_allow_html=True)

# แก้ไขส่วนแสดงรายการสินค้า
st.markdown("<h2 style='margin: 20px 0;'>รายการคอมพิวเตอร์</h2>", unsafe_allow_html=True)

# สร้างกริดแสดงสินค้า
st.markdown('<div class="product-grid">', unsafe_allow_html=True)

# แก้ไขส่วนการแสดงสินค้า
for i in range(len(filtered_df)):
    try:
        # สร้าง HTML สำหรับแสดงข้อมูลพื้นฐาน
        product_html = f"""
            <div class="product-card">
                <div class="product-title">{filtered_df.iloc[i]['Model']}</div>
                <div class="product-id">
                    <span style="background: #e8f5e9; padding: 4px 8px; border-radius: 4px;">
                        🏷️ {filtered_df.iloc[i]['Brand']}
                    </span>
                </div>
                <div class="specs">
                    <div style="font-weight: 500; margin-bottom: 8px;">💻 สเปคสินค้า:</div>
                    {filtered_df.iloc[i]['สเปค'].replace('\n', '<br>')}
                </div>
            </div>
        """
        st.markdown(product_html, unsafe_allow_html=True)

        # แสดงราคาในรูปแบบปุ่มที่สวยงาม
        cols = st.columns(3)
        shops = {
            'JIB': ['JIB', '#28a745'],
            'Advice': ['Advice', '#007bff'],
            'IT city': ['IT City', '#17a2b8']
        }

        for (shop_name, (display_name, color)), col in zip(shops.items(), cols):
            with col:
                if shop_name in df.columns and pd.notna(filtered_df.iloc[i][shop_name]):
                    price = float(filtered_df.iloc[i][shop_name])
                    if price > 0:
                        if st.button(
                            f"{display_name}\n💰 ฿{price:,.2f}",
                            key=f"{shop_name}_{i}",
                            help=f"คลิกเพื่อซื้อจาก {display_name}"
                        ):
                            st.session_state.cart.append({
                                'model': filtered_df.iloc[i]['Model'],
                                'brand': filtered_df.iloc[i]['Brand'],
                                'price': price,
                                'shop': shop_name,
                                'specs': filtered_df.iloc[i]['สเปค']
                            })
                            st.success(f"✅ เพิ่ม {filtered_df.iloc[i]['Model']} จาก {display_name} แล้ว")
                            st.rerun()
                    else:
                        st.info(f"{display_name}: สินค้าหมด", icon="ℹ️")
                else:
                    st.info(f"{display_name}: ไม่มีข้อมูล", icon="ℹ️")

    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการแสดงสินค้า: {str(e)}")

st.markdown('</div>', unsafe_allow_html=True)

# แสดงตะกร้าสินค้า
if st.session_state.cart:
    st.sidebar.header("ตะกร้าสินค้า")
    total = 0
    
    for item in st.session_state.cart:
        col1, col2 = st.sidebar.columns([3,1])
        with col1:
            st.write(f"- {item['model']}")
        with col2:
            st.write(f"฿{item['price']:,}")
        total += item['price']
    
    st.sidebar.divider()
    st.sidebar.write(f"**รวมทั้งหมด: ฿{total:,}**")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("ล้างตะกร้า"):
            st.session_state.cart = []
            st.rerun()
    with col2:
        if st.button("ชำระเงิน"):
            if check_authentication():
                # เก็บข้อมูลการสั่งซื้อใน session_state
                st.session_state.show_order = True
                st.session_state.last_order = {
                    'items': st.session_state.cart.copy(),
                    'total': sum(item['price'] for item in st.session_state.cart)  # แก้ไขการคำนวณราคารวม
                }
                st.success("การสั่งซื้อสำเร็จ! กรุณาตรวจสอบรายละเอียดที่หน้าโปรไฟล์")
                st.switch_page("pages/Profile.py")
            else:
                st.error("กรุณาเข้าสู่ระบบก่อนชำระเงิน")
                st.info("ไปที่หน้า user เพื่อเข้าสู่ระบบ")

# เพิ่ม session state สำหรับการชำระเงิน
if 'checkout' not in st.session_state:
    st.session_state.checkout = False

# แสดงหน้าชำระเงิน
if st.session_state.checkout:
    st.header("ชำระเงิน")
    
    # ข้อมูลการจัดส่ง
    st.subheader("ข้อมูลการจัดส่ง")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("ชื่อ-นามสกุล")
        phone = st.text_input("เบอร์โทรศัพท์")
    with col2:
        email = st.text_input("อีเมล")
        address = st.text_area("ที่อยู่จัดส่ง")
    
    # เลือกวิธีชำระเงิน
    st.subheader("วิธีชำระเงิน")
    payment_method = st.selectbox(
        "เลือกวิธีชำระเงิน",
        ["บัตรเครดิต/เดบิต", "โอนผ่านธนาคาร", "พร้อมเพย์"]
    )
    
    # แก้ไขส่วนปุ่มยืนยันการสั่งซื้อ
    if st.button("ยืนยันการสั่งซื้อ"):
        if name and phone and email and address:
            # สร้างข้อมูลคำสั่งซื้อ
            order_id = generate_order_id()
            order_data = {
                'order_id': order_id,
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'customer': {
                    'name': name,
                    'phone': phone,
                    'email': email,
                    'address': address
                },
                'items': [{'id': item_id, 'data': df[df['รหัสสินค้า'] == item_id].iloc[0].to_dict()} 
                         for item_id in st.session_state.cart],
                'total': total,
                'payment_method': payment_method,
                'status': 'รอการชำระเงิน',
                'shipping_status': 'รอดำเนินการ'
            }
            
            # บันทึกคำสั่งซื้อ
            st.session_state.orders.append(order_data)
            
            # แสดงข้อมูลยืนยันการสั่งซื้อ
            st.success("🎉 การสั่งซื้อเสร็จสมบูรณ์!")
            st.write(f"รหัสคำสั่งซื้อ: {order_id}")
            st.write(f"ยอดชำระทั้งหมด: ฿{total:,}")
            st.write("เราจะส่งรายละเอียดการสั่งซื้อไปยังอีเมลของท่าน")
            
            # รีเซ็ตตะกร้าและหน้าชำระเงิน
            st.session_state.cart = []
            st.session_state.checkout = False
            if st.button("กลับหน้าหลัก"):
                st.rerun()
        else:
            st.error("กรุณากรอกข้อมูลให้ครบถ้วน")

def generate_order_id():
    return f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}"
