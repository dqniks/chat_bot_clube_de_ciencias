# PRD — Chatbot IA com RAG (PDF)
**Web App · Python + HTML · OpenAI API · Tailwind CSS Dark Mode**

---

## Visão Geral

Aplicação web simples de chatbot com IA que responde perguntas com base em documentos PDF enviados pelo usuário (RAG). Backend em Python (Flask), frontend em HTML + Tailwind CSS dark mode. Integração com a API da OpenAI.

---

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.11 + Flask |
| IA | OpenAI API (GPT-4o) |
| Embeddings / RAG | OpenAI `text-embedding-3-small` + FAISS |
| Frontend | HTML + Tailwind CSS (CDN) |
| PDF parsing | PyMuPDF (`fitz`) |
| Persistência | Arquivos locais (vetores em disco) |

---

## Fora do Escopo (para não overengineer)

- Autenticação de usuários
- Banco de dados relacional
- Deploy em nuvem
- Suporte a múltiplos documentos simultâneos
- Histórico persistente entre sessões

---

---

## Sprint 1 — Estrutura Base e Chat Simples

**Objetivo:** Ter um chat funcional com OpenAI sem RAG. Validar a stack.

**Entregável:** Página de chat que conversa com GPT-4o via Flask.

---

### Tarefas

#### Backend

- [x] 1.1 · Criar estrutura de pastas do projeto
  ```
  /app
    app.py
    /static
    /templates
    /uploads
    /vector_store
  requirements.txt
  .env
  ```

- [x] 1.2 · Criar `requirements.txt` com dependências iniciais:
  `flask`, `openai`, `python-dotenv`

- [x] 1.3 · Criar `.env` com `OPENAI_API_KEY=sk-...`

- [x] 1.4 · Criar `app.py` com:
  - Rota `GET /` → retorna `index.html`
  - Rota `POST /chat` → recebe `{ message }`, envia para OpenAI, retorna `{ reply }`

- [x] 1.5 · Configurar cliente OpenAI com `python-dotenv` lendo a chave da API

- [x] 1.6 · Implementar histórico de conversa em memória (lista de mensagens na sessão Flask)

#### Frontend

- [x] 1.7 · Criar `templates/index.html` com Tailwind CDN (dark mode ativado)

- [x] 1.8 · Layout da tela de chat:
  - Header com nome do bot
  - Área de mensagens com scroll
  - Input de texto + botão enviar

- [x] 1.9 · Implementar envio de mensagem via `fetch POST /chat` (sem reload)

- [x] 1.10 · Renderizar bolhas de mensagem: user (direita) e bot (esquerda)

- [x] 1.11 · Exibir indicador de loading ("digitando...") enquanto aguarda resposta

---

## Sprint 2 — Upload de PDF e Processamento

**Objetivo:** Permitir upload de PDF e extrair o texto para uso futuro.

**Entregável:** Página com área de upload que processa e confirma o PDF recebido.

---

### Tarefas

#### Backend

- [x] 2.1 · Adicionar `PyMuPDF` (`fitz`) ao `requirements.txt`

- [x] 2.2 · Criar rota `POST /upload` que:
  - Recebe arquivo PDF via `multipart/form-data`
  - Salva em `/uploads/`
  - Extrai texto de todas as páginas com `fitz`
  - Salva texto extraído em `/uploads/documento.txt`
  - Retorna `{ status: "ok", pages: N }`

- [x] 2.3 · Validar tipo de arquivo (aceitar apenas `.pdf`)

- [x] 2.4 · Limitar tamanho máximo do upload (ex: 20MB via config do Flask)

#### Frontend

- [x] 2.5 · Adicionar área de upload na sidebar ou topo da tela:
  - Botão "Enviar PDF" ou drag-and-drop simples
  - Nome do arquivo selecionado visível

- [x] 2.6 · Exibir feedback após upload:
  - Sucesso: nome do arquivo + número de páginas processadas
  - Erro: mensagem clara

- [x] 2.7 · Indicar visualmente quando um PDF está ativo (badge/ícone)

---

## Sprint 3 — RAG: Embeddings e Busca por Similaridade

**Objetivo:** Fazer o chatbot responder com base no conteúdo do PDF enviado.

**Entregável:** Chat que consulta o documento antes de responder.

---

### Tarefas

#### Backend

- [x] 3.1 · Adicionar `faiss-cpu` e `numpy` ao `requirements.txt`

- [x] 3.2 · Criar módulo `rag.py` com funções:
  - `chunk_text(text, chunk_size=500, overlap=50)` → divide texto em pedaços com sobreposição
  - `embed_chunks(chunks)` → chama `text-embedding-3-small` da OpenAI para cada chunk
  - `build_index(embeddings)` → cria índice FAISS e salva em `/vector_store/`
  - `search(query, top_k=4)` → busca os chunks mais relevantes para a pergunta

- [x] 3.3 · Chamar `rag.py` ao final do upload (Sprint 2.2) para indexar automaticamente

- [x] 3.4 · Atualizar rota `POST /chat`:
  - Se houver índice disponível, buscar chunks relevantes
  - Montar prompt com contexto: `"Use o seguinte contexto para responder: {chunks}\n\nPergunta: {message}"`
  - Manter histórico de conversa junto ao contexto

- [x] 3.5 · Definir system prompt padrão:
  > "Você é um assistente que responde exclusivamente com base no documento fornecido. Se a resposta não estiver no documento, diga que não encontrou a informação."

- [x] 3.6 · Persistir índice FAISS em disco para sobreviver a reinicializações do servidor

#### Frontend

- [x] 3.7 · Exibir indicador de modo ativo:
  - "Respondendo com base no documento: [nome].pdf"
  - Ou "Sem documento — modo conversa geral"

- [x] 3.8 · Botão para remover o documento atual e voltar ao modo sem RAG

---

## Sprint 4 — Polimento e UX

**Objetivo:** App usável, estável e visualmente consistente.

**Entregável:** Versão pronta para uso real.

---

### Tarefas

#### UX / Frontend

- [x] 4.1 · Rolar automaticamente para a última mensagem ao receber resposta

- [x] 4.2 · Suporte a Markdown simples nas respostas do bot (negrito, listas, código)
  - Usar biblioteca leve como `marked.js` via CDN

- [x] 4.3 · Botão "Limpar conversa" que reseta o histórico sem recarregar a página

- [x] 4.4 · Responsividade: garantir que funciona em tela menor (mobile-friendly básico)

- [x] 4.5 · Favicon e título da aba personalizado

#### Backend

- [x] 4.6 · Tratamento de erros na API da OpenAI (timeout, rate limit, chave inválida)
  - Retornar mensagem de erro amigável ao frontend

- [x] 4.7 · Log simples no terminal (qual endpoint foi chamado, quantos chunks usados)

- [x] 4.8 · Criar `README.md` com:
  - Pré-requisitos
  - Como instalar (`pip install -r requirements.txt`)
  - Como configurar `.env`
  - Como rodar (`flask run`)

---

## Referência de Arquivos Finais

```
/app
  app.py             ← servidor Flask + rotas
  rag.py             ← lógica de embeddings e busca
  requirements.txt
  .env               ← OPENAI_API_KEY (não versionar)
  /templates
    index.html       ← frontend completo
  /static            ← (vazio por ora, CSS via CDN)
  /uploads
    documento.pdf
    documento.txt
  /vector_store
    index.faiss
    chunks.json
```

---

## Definição de Pronto (DoD)

Uma tarefa está concluída quando:
- Funciona localmente sem erros no terminal
- O comportamento esperado descrito na tarefa é observável na UI ou via teste manual
- Não quebra funcionalidades de sprints anteriores

---

*PRD v1.0 — sem autenticação, sem banco de dados, sem deploy. Foco em funcionar.*
