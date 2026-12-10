import os
import streamlit as st
from service.rag import RAGService


@st.cache_resource(show_spinner="Carregando coleção e gerando embeddings...")
def get_rag(collection):
    rag = RAGService()
    return rag if rag.load_collection(collection) else None


def show():
    st.header("💬 Chat com Documentação")

    if not os.getenv("GROQ_API_KEY"):
        st.error("Variável de ambiente GROQ_API_KEY não configurada no arquivo .env.")
        return

    collection = st.session_state.get("collection")
    if not collection:
        st.warning("Selecione uma coleção na barra lateral para começar.")
        return

    st.caption(f"Coleção ativa: **{collection}**")
    try:
        rag = get_rag(collection)
    except Exception as e:
        st.error(f"Erro ao inicializar o RAG: {e}")
        return

    if rag is None:
        st.error("Não foi possível carregar a coleção selecionada.")
        return

    history = st.session_state.setdefault("messages", [])
    for q, a in history:
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            st.markdown(a)

    question = st.chat_input("Pergunte algo sobre a documentação")
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Consultando IA..."):
                answer = rag.ask_question(question)
            st.markdown(answer)
        history.append((question, answer))
