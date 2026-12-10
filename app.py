import streamlit as st
from dotenv import load_dotenv
from presentation import scraping
from presentation import chat
from service.paths import list_collections

load_dotenv()

st.set_page_config(page_title="RAG", page_icon="📚", layout="wide")
st.title("📚 RAG Simples")

# Sidebar para seleção
with st.sidebar:
    st.header("Coleções")
    mode = st.radio("Modo:", ["Chat", "Scraping"])
    
    st.divider()
    st.subheader("Coleções Disponíveis")

    for collection in list_collections():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"📁 {collection}")
        with col2:
            active = st.session_state.get("collection") == collection
            if st.button("✔ Ativa" if active else "Usar", key=f"use_{collection}", disabled=active):
                st.session_state.collection = collection
                st.session_state.messages = []
                st.rerun()

# Estados de sessão
if "messages" not in st.session_state:
    st.session_state.messages = []
if "collection" not in st.session_state:
    st.session_state.collection = None

# Importar páginas
if mode == "Scraping":
    scraping.show()
else:
    chat.show() 