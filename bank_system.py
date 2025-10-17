import json
from pathlib import Path
from datetime import datetime

class BankSystem:
    def __init__(self):
        self.db_path = Path(__file__).parent / "data" / "credit_cards.json"
        self.load_cards()

    def load_cards(self):
        """โหลดข้อมูลบัตรเครดิตจำลอง"""
        if not self.db_path.exists():
            # สร้างบัตรจำลองเริ่มต้น
            demo_cards = {
                "4111111111111111": {
                    "name": "JOHN DOE",
                    "exp_month": "12",
                    "exp_year": "2025",
                    "cvv": "123",
                    "balance": 1000000,
                    "transactions": []
                },
                "5111111111111111": {
                    "name": "JANE DOE",
                    "exp_month": "06",
                    "exp_year": "2024",
                    "cvv": "456",
                    "balance": 500000,
                    "transactions": []
                }
            }
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(demo_cards, f, indent=4)
        
        with open(self.db_path, 'r', encoding='utf-8') as f:
            self.cards = json.load(f)

    def get_user_cards(self, user_id):
        """ดึงบัตรทั้งหมดของ user"""
        return {
            num: card for num, card in self.cards.items() 
            if card.get('user_id') == user_id
        }

    def add_user_card(self, user_id, card_data):
        """เพิ่มบัตรใหม่ให้กับ user"""
        card_number = card_data['card_number'].replace("-", "")
        
        # ตรวจสอบว่ามีบัตรนี้ในระบบแล้วหรือไม่
        if card_number in self.cards:
            return False, "บัตรนี้มีในระบบแล้ว"
        
        # เพิ่มบัตรใหม่
        self.cards[card_number] = {
            "name": card_data['name'].upper(),
            "exp_month": card_data['exp_month'],
            "exp_year": card_data['exp_year'],
            "cvv": card_data['cvv'],
            "balance": 100000,  # ยอดเงินเริ่มต้น
            "user_id": user_id,
            "card_type": "Credit Card",
            "transactions": []
        }
        
        # บันทึกข้อมูล
        self.save_cards()
        return True, "เพิ่มบัตรสำเร็จ"

    def save_cards(self):
        """บันทึกข้อมูลบัตร"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(self.cards, f, ensure_ascii=False, indent=4)

    def validate_card(self, card_number, cvv=None, exp_month=None, exp_year=None):
        """ตรวจสอบความถูกต้องของบัตร"""
        # ลบขีดออกจากหมายเลขบัตร
        card_number = card_number.replace("-", "")
        
        # 1. ตรวจสอบรูปแบบหมายเลขบัตร
        if not card_number.isdigit():
            return False, "หมายเลขบัตรต้องเป็นตัวเลขเท่านั้น"
        if len(card_number) != 16:
            return False, "หมายเลขบัตรต้องมี 16 หลัก"

        # 2. ตรวจสอบว่ามีบัตรในระบบ
        if card_number not in self.cards:
            return False, "ไม่พบข้อมูลบัตร"

        card = self.cards[card_number]
        
        # 3. ตรวจสอบ CVV
        if cvv and cvv != card['cvv']:
            return False, "รหัส CVV ไม่ถูกต้อง"
        
        # 4. ตรวจสอบวันหมดอายุ
        if exp_month and exp_year:
            current_year = datetime.now().year
            current_month = datetime.now().month
            
            if int(exp_year) < current_year:
                return False, "บัตรหมดอายุแล้ว"
            elif int(exp_year) == current_year and int(exp_month) < current_month:
                return False, "บัตรหมดอายุแล้ว"
            
            if exp_month != card['exp_month'] or str(exp_year) != str(card['exp_year']):
                return False, "วันหมดอายุไม่ถูกต้อง"
        
        return True, "บัตรถูกต้อง"