import streamlit as st

def check_authentication():
    """ตรวจสอบสถานะการล็อกอิน"""
    return "current_user" in st.session_state and st.session_state["current_user"] is not None
