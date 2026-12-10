import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from service.paths import MODELS_DIR, get_collection_path


class RAGService:
    INDEX_DIR_NAME = ".faiss_index"

    def __init__(self):
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY não configurada no arquivo .env.")

        # Inicializar embeddings
        self.embeddings = FastEmbedEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            cache_dir=MODELS_DIR,
        )

        # Inicializar LLM
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        )

        # Text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )

        self.vector_store = None
        self.qa_chain = None

    def _latest_markdown_mtime(self, collection_path: str) -> float | None:
        """Retorna o timestamp de modificação mais recente dos arquivos .md da coleção."""
        latest = None
        for root, dirs, files in os.walk(collection_path):
            dirs[:] = [d for d in dirs if d != self.INDEX_DIR_NAME]
            for name in files:
                if name.endswith(".md"):
                    mtime = os.path.getmtime(os.path.join(root, name))
                    if latest is None or mtime > latest:
                        latest = mtime
        return latest

    def _is_index_fresh(self, index_dir: str, latest_md_mtime: float) -> bool:
        """Verifica se o índice FAISS em disco existe e está mais recente que os arquivos .md."""
        index_faiss = os.path.join(index_dir, "index.faiss")
        index_pkl = os.path.join(index_dir, "index.pkl")
        if not (os.path.isfile(index_faiss) and os.path.isfile(index_pkl)):
            return False
        index_mtime = min(os.path.getmtime(index_faiss), os.path.getmtime(index_pkl))
        return index_mtime >= latest_md_mtime

    def load_collection(self, collection_name):
        """Carrega documentos e cria ou reutiliza o vector store em disco."""
        collection_path = get_collection_path(collection_name)
        if not os.path.isdir(collection_path):
            return False

        latest_md_mtime = self._latest_markdown_mtime(collection_path)
        if latest_md_mtime is None:
            return False

        index_dir = os.path.join(collection_path, self.INDEX_DIR_NAME)
        self.vector_store = None

        if self._is_index_fresh(index_dir, latest_md_mtime):
            try:
                self.vector_store = FAISS.load_local(
                    index_dir,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
            except Exception:
                self.vector_store = None

        if self.vector_store is None:
            loader = DirectoryLoader(
                collection_path,
                glob="**/*.md",
                loader_cls=TextLoader,
                loader_kwargs={"encoding": "utf-8"},
            )
            documents = loader.load()
            if not documents:
                return False

            texts = self.text_splitter.split_documents(documents)
            self.vector_store = FAISS.from_documents(texts, self.embeddings)
            self.vector_store.save_local(index_dir)

        # Criar chain de QA
        template = """
            Use os seguintes documentos para responder a pergunta. Se você não souber a resposta, diga que não sabe.

            {context}

            Pergunta: {question}
            Resposta:
        """

        prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"],
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": prompt},
        )

        return True
    
    def ask_question(self, question):
        """Faz pergunta usando RAG"""
        if not self.qa_chain:
            return "Nenhuma coleção carregada."
        
        try:
            result = self.qa_chain.invoke({"query": question})
            return result["result"]
        except Exception as e:
            return f"Erro ao processar pergunta: {str(e)}" 