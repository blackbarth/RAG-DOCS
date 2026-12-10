import streamlit as st
from service.paths import list_collections
from service.scraping import ScrapingService


def show():
    st.header("🔍 Web Scraping")

    with st.form("scraping_form"):
        url = st.text_input("URL do site:", placeholder="https://exemplo.com")
        collection_name = st.text_input("Nome da coleção:", placeholder="minha-colecao")
        submitted = st.form_submit_button("Iniciar Scraping")

    if submitted:
        if not url.strip() or not collection_name.strip():
            st.warning("Informe a URL e o nome da coleção.")
        else:
            with st.spinner("Extraindo conteúdo..."):
                try:
                    scraper = ScrapingService()
                    result = scraper.scrape_website(url.strip(), collection_name.strip())
                except Exception as e:
                    result = {"success": False, "error": str(e)}

                if result["success"]:
                    saved_name = result.get("collection", collection_name.strip())
                    st.session_state.collection = saved_name
                    st.session_state.messages = []
                    st.cache_resource.clear()
                    st.success(
                        f"✅ {result['files']} arquivos salvos! Coleção '{saved_name}' selecionada: mude o modo para Chat."
                    )
                else:
                    st.error(f"❌ Erro: {result['error']}")

    st.divider()
    st.subheader("Coleções Disponíveis")

    for collection in list_collections():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write(f"📁 {collection}") 