import streamlit as st

st.set_page_config(page_title="Test", page_icon="📚")

from app_config import APP_NAME, APP_TAGLINE, APP_DESCRIPTION

st.write(f"✓ App works! {APP_NAME}")
