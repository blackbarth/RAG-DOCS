# 📚 Docstóteles - IA SEMPRE ATUALIZADA (Web Scraping + RAG)

Transforme qualquer documentação em um assistente de IA atualizado!  
Crie um chat que responde sobre qualquer tecnologia, usando scraping inteligente e RAG, com ferramentas 100% gratuitas.

## ✨ O que é o Docstóteles?

O Docstóteles é uma aplicação que junta Web Scraping inteligente (Firecrawl) com RAG (LangChain + Groq) para criar um assistente de IA que conhece qualquer documentação da web.  
Você cola o link de uma documentação (Django, React, Vue, etc.), o app baixa o conteúdo em Markdown, indexa os vetores com FAISS e cria um chat para perguntas e respostas atualizadas.

## 🚀 Tecnologias Usadas

- [Streamlit](https://streamlit.io/) — Interface gráfica
- [Firecrawl](https://firecrawl.dev/) — Web Scraping inteligente
- [Groq API](https://console.groq.com/) — LLM gratuita
- [LangChain](https://python.langchain.com/) — RAG, splitters e integrações (`langchain-community`, `langchain-core`, `langchain-classic`, `langchain-text-splitters`, `langchain-groq`)
- [FastEmbed](https://github.com/qdrant/fastembed) — Embeddings locais em ONNX (`sentence-transformers/all-MiniLM-L6-v2`)
- [FAISS](https://github.com/facebookresearch/faiss) — Vector store local com persistência por coleção

## 🛠️ Instalação

1. **Entre na pasta do projeto (`Docstoteles/`):**
   ```bash
   cd Docstoteles
   ```

2. **Crie e ative um ambiente virtual (recomendado):**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   > No Windows, use: `.venv\Scripts\activate`

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as chaves de API:**
   - Crie um arquivo `.env` dentro de `Docstoteles/` e preencha com suas chaves:
     ```env
     GROQ_API_KEY=sua_chave_groq
     GROQ_MODEL=openai/gpt-oss-20b
     FIRECRAWL_API_KEY=sua_chave_firecrawl
     FIRECRAWL_API_URL=https://api.firecrawl.dev
     ```
   > `GROQ_MODEL` é opcional (padrão: `openai/gpt-oss-20b`).

5. **Crie as pastas necessárias (caso ainda não existam):**
   ```bash
   mkdir -p data/collections
   ```

## 🏃‍♂️ Como rodar

A partir da pasta `Docstoteles/`:

```bash
streamlit run app.py
```

Ou a partir da pasta raiz do workspace:

```bash
streamlit run Docstoteles/app.py
```

Acesse o app no navegador pelo link exibido no terminal.

---

## 📝 Como usar

### 1. Scraping

- Vá para o modo **Scraping** na barra lateral.
- Cole a URL da documentação (ex.: `https://docs.streamlit.io`).
- Dê um nome para a coleção (caracteres inválidos são sanitizados automaticamente).
- Clique em **Iniciar Scraping** e aguarde o download dos arquivos `.md`.

### 2. Chat

- Selecione o modo **Chat** na barra lateral.
- Escolha a coleção que você criou na lista **Coleções Disponíveis**.
- Na primeira carga, o índice FAISS é gerado e salvo em `.faiss_index/` dentro da coleção para acelerar carregamentos futuros.
- Pergunte qualquer coisa sobre a documentação!

---

## 🌐 Sugestões de sites para testar

- https://docs.streamlit.io
- https://python.langchain.com/docs
- https://docs.python.org/3/tutorial

---

## 📦 Estrutura do Projeto

```text
Docstoteles/
├── app.py
├── requirements.txt
├── README.md
├── .env (você deve criar)
├── data/
│   └── collections/
│       └── <colecao>/
│           ├── 1.md
│           └── .faiss_index/
├── models/
├── presentation/
│   ├── chat.py
│   └── scraping.py
└── service/
    ├── paths.py
    ├── rag.py
    └── scraping.py
```

---

## 💡 Observações

- O serviço de scraping (`ScrapingService.scrape_website`) baixa todos os links do mesmo domínio encontrados na página inicial por padrão, podendo ser limitado pelo parâmetro `max_pages`.
- Ao refazer o scraping de uma coleção existente, os arquivos `.md` e o índice `.faiss_index` anteriores são substituídos e o cache do Streamlit é limpo automaticamente.
- Firecrawl e Groq oferecem planos gratuitos para testes iniciais.
