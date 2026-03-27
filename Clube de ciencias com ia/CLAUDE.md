# CLAUDE.md — Guia do Projeto

## Sobre o Projeto

Chatbot web com IA que responde perguntas com base em documentos PDF enviados pelo usuário, utilizando RAG (Retrieval-Augmented Generation). O projeto é um TCC acadêmico — priorizar simplicidade e funcionalidade.

## Stack Técnica

- **Backend:** Python 3.11 + Flask
- **IA:** OpenAI API (GPT-4o)
- **Embeddings:** OpenAI `text-embedding-3-small`
- **Busca vetorial:** FAISS (`faiss-cpu`)
- **Frontend:** HTML + Tailwind CSS (CDN, dark mode)
- **PDF parsing:** PyMuPDF (`fitz`)
- **Persistência:** Arquivos locais (vetores salvos em disco, sem banco de dados)

## Estrutura de Pastas

```
/app
  app.py             ← servidor Flask + rotas
  rag.py             ← lógica de embeddings e busca vetorial
  requirements.txt
  .env               ← OPENAI_API_KEY (NÃO versionar)
  /templates
    index.html       ← frontend completo (single page)
  /static            ← assets estáticos (CSS via CDN por ora)
  /uploads
    documento.pdf
    documento.txt
  /vector_store
    index.faiss
    chunks.json
```

## Comandos Essenciais

```bash
# Instalar dependências
pip install -r requirements.txt

# Configurar variável de ambiente
# Criar arquivo .env com: OPENAI_API_KEY=sk-...

# Rodar o servidor
cd app
flask run
```

## Dependências (requirements.txt)

```
flask
openai
python-dotenv
PyMuPDF
faiss-cpu
numpy
```

## Convenções de Código

- **Linguagem do código:** Inglês (nomes de variáveis, funções, rotas)
- **Linguagem da UI e prompts:** Português brasileiro
- **Framework web:** Flask puro, sem extensões desnecessárias
- **Frontend:** HTML único (`index.html`) com Tailwind CSS via CDN — dark mode sempre ativado
- **Comunicação front↔back:** `fetch` com JSON (`POST /chat`, `POST /upload`)
- **Sem reload de página:** toda interação é assíncrona via JavaScript
- **Histórico de conversa:** mantido em memória (sessão Flask), sem persistência entre reinicializações

## Rotas da API

| Método | Rota      | Descrição                                      |
|--------|-----------|-------------------------------------------------|
| GET    | `/`       | Serve `index.html`                              |
| POST   | `/chat`   | Recebe `{ message }`, retorna `{ reply }`       |
| POST   | `/upload` | Recebe PDF (multipart), retorna `{ status, pages }` |

## RAG — Fluxo de Funcionamento

1. Usuário faz upload de PDF via `/upload`
2. Texto é extraído com PyMuPDF (`fitz`)
3. Texto é dividido em chunks (500 chars, overlap 50)
4. Chunks são convertidos em embeddings via `text-embedding-3-small`
5. Índice FAISS é criado e salvo em `/vector_store/`
6. Ao receber pergunta no `/chat`:
   - Busca os 4 chunks mais relevantes (top_k=4)
   - Monta prompt com contexto dos chunks + pergunta do usuário
   - Envia para GPT-4o e retorna a resposta

## System Prompt

> "Você é um assistente que responde exclusivamente com base no documento fornecido. Se a resposta não estiver no documento, diga que não encontrou a informação."

## Fora do Escopo

Estas funcionalidades **NÃO** devem ser implementadas:

- Autenticação de usuários
- Banco de dados relacional
- Deploy em nuvem
- Suporte a múltiplos documentos simultâneos
- Histórico persistente entre sessões

## Ordem de Implementação (Sprints)

### Sprint 1 — Chat Simples (sem RAG)
Validar a stack. Chat funcional com GPT-4o via Flask.
- Estrutura de pastas, `app.py`, `index.html`
- Rota `/chat` básica
- UI de chat com bolhas de mensagem (user/bot)
- Indicador de "digitando..."

### Sprint 2 — Upload de PDF
Upload e extração de texto de PDF.
- Rota `/upload` com validação (.pdf, max 20MB)
- Extração de texto com PyMuPDF
- Feedback visual de upload no frontend

### Sprint 3 — RAG Completo
Chat que consulta o PDF antes de responder.
- Módulo `rag.py` (chunking, embeddings, FAISS)
- Indexação automática após upload
- Busca de contexto integrada ao `/chat`
- Indicador visual de modo RAG ativo

### Sprint 4 — Polimento
App usável e estável.
- Auto-scroll, Markdown nas respostas (`marked.js`)
- Botão limpar conversa, responsividade
- Tratamento de erros da API, logs no terminal
- `README.md`

## Definição de Pronto (DoD)

Uma tarefa está concluída quando:
- Funciona localmente sem erros no terminal
- O comportamento esperado é observável na UI ou via teste manual
- Não quebra funcionalidades de sprints anteriores

## Notas Importantes

- O arquivo `.env` **nunca** deve ser versionado (adicionar ao `.gitignore`)
- O projeto roda 100% local, sem necessidade de deploy
- Manter tudo o mais simples possível — é um TCC, não um produto comercial
- Tailwind CSS é carregado via CDN, sem build step
