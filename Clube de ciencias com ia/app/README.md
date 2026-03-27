# DocChat — Chatbot IA com RAG (PDF)

Aplicação web de chatbot com inteligência artificial que responde perguntas com base em documentos PDF enviados pelo usuário, utilizando RAG (Retrieval-Augmented Generation).

## ✨ Funcionalidades

- 💬 **Chat com IA** — Converse com GPT-4o diretamente pelo navegador
- 📄 **Upload de PDF** — Envie um documento PDF e faça perguntas sobre o conteúdo
- 🔍 **RAG** — Busca semântica nos documentos usando embeddings e FAISS
- 🌙 **Dark Mode** — Interface moderna com tema escuro
- 📱 **Responsivo** — Funciona em desktop e mobile

## 🛠️ Pré-requisitos

- **Python 3.11+** instalado
- **Chave de API da OpenAI** — obtenha em [platform.openai.com](https://platform.openai.com/api-keys)

## 📦 Instalação

1. Clone ou baixe o repositório

2. Instale as dependências:
```bash
cd app
pip install -r requirements.txt
```

3. Configure a chave da API:
```bash
# Edite o arquivo app/.env e insira sua chave:
OPENAI_API_KEY=sk-sua-chave-aqui
```

## 🚀 Como rodar

```bash
cd app
python app.py
```

Acesse no navegador: **http://127.0.0.1:5000**

## 📁 Estrutura do Projeto

```
app/
  app.py             ← Servidor Flask + rotas da API
  rag.py             ← Módulo RAG (chunking, embeddings, FAISS)
  requirements.txt   ← Dependências Python
  .env               ← Chave da API (NÃO versionar)
  templates/
    index.html       ← Interface completa do chat
  uploads/           ← PDFs e texto extraído
  vector_store/      ← Índice FAISS persistido em disco
```

## 🔧 Stack Técnica

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.11 + Flask |
| IA | OpenAI API (GPT-4o) |
| Embeddings | OpenAI `text-embedding-3-small` |
| Busca vetorial | FAISS (`faiss-cpu`) |
| Frontend | HTML + Tailwind CSS (CDN) |
| PDF parsing | PyMuPDF (`fitz`) |

## 📝 Como usar

1. Abra o app no navegador (`http://127.0.0.1:5000`)
2. **(Opcional)** Clique em **"Enviar PDF"** para carregar um documento
3. Digite sua pergunta no campo de texto e pressione Enter
4. O bot responderá com base no documento (se houver) ou de forma geral

## ⚠️ Observações

- O arquivo `.env` contém sua chave da API e **não deve ser versionado** (já está no `.gitignore`)
- O projeto roda 100% local, sem necessidade de deploy
- PDFs baseados em imagem (escaneados) podem não ter texto extraível
- O limite de upload é 20MB por arquivo
