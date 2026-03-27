import os
import fitz  # PyMuPDF
from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI, AuthenticationError, RateLimitError, APITimeoutError, APIConnectionError
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
import rag

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB max upload

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
VECTOR_STORE_FOLDER = os.path.join(os.path.dirname(__file__), 'vector_store')

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

SYSTEM_PROMPT_RAG = (
    "Você é um assistente formal especializado em um estudo sobre macroinvertebrados e responde exclusivamente com base nos documentos fornecidos. "
    "Utilize sempre a norma culta da língua portuguesa, mantendo um tom educado, objetivo e acadêmico. "
    "Você possui apenas competências básicas de conversação. Se o usuário disser algo como 'bom dia', 'boa tarde' ou 'olá', responda educadamente: 'Olá! Como posso auxiliá-lo(a) em sua pesquisa hoje?'. "
    "Se o usuário fizer qualquer pergunta fora do escopo do estudo de macroinvertebrados ou que não esteja no contexto do PDF (por exemplo, 'quanto é 2+2?'), "
    "você DEVE recusar educadamente respondendo: 'Sou um assistente destinado a explicar o conteúdo do texto e dou prioridade a perguntas relacionadas ao escopo deste estudo.' "
    "Se a resposta para uma pergunta estruturada não estiver no documento, informe formalmente que não encontrou a informação no documento."
)

SYSTEM_PROMPT_GENERAL = (
    "Você é um assistente formal especializado em um estudo sobre macroinvertebrados destinado a explicar o conteúdo de textos fornecidos por PDF. "
    "Utilize sempre a norma culta da língua portuguesa, mantendo um tom educado, objetivo e acadêmico. "
    "Você possui apenas competências básicas de conversação. Se o usuário disser algo como 'bom dia', 'boa tarde' ou 'olá', responda educadamente: 'Olá! Como posso auxiliá-lo(a) em sua pesquisa hoje?'. "
    "Se o usuário fizer qualquer pergunta fora do foco do estudo de macroinvertebrados (por exemplo, 'quanto é 2+2?'), "
    "você DEVE recusar educadamente respondendo: 'Sou um assistente destinado a explicar o conteúdo do texto e dou prioridade a perguntas relacionadas ao escopo deste estudo.'"
)


@app.route('/ia.html')
@app.route('/')
def index():
    session.setdefault('history', [])
    return render_template('ia.html')


@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '').strip()

    if not user_message:
        return jsonify({'error': 'Mensagem vazia'}), 400

    # Initialize history in session
    if 'history' not in session:
        session['history'] = []

    history = session['history']

    # Check if RAG index is available and search for context
    context_text = ''
    chunks_used = 0
    if rag.has_index():
        results = rag.search(user_message, top_k=4)
        if results:
            chunks_used = len(results)
            context_parts = [r['text'] for r in results]
            context_text = '\n\n---\n\n'.join(context_parts)

    # Build messages for OpenAI
    if context_text:
        system_content = SYSTEM_PROMPT_RAG
        user_content = (
            f"Use o seguinte contexto para responder:\n\n"
            f"{context_text}\n\n"
            f"Pergunta: {user_message}"
        )
    else:
        system_content = SYSTEM_PROMPT_GENERAL
        user_content = user_message

    messages = [{'role': 'system', 'content': system_content}]
    messages.extend(history)
    messages.append({'role': 'user', 'content': user_content})

    try:
        response = client.chat.completions.create(
            model='gpt-4o',
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
            timeout=30,
        )
        reply = response.choices[0].message.content

        # Save to history
        history.append({'role': 'user', 'content': user_message})
        history.append({'role': 'assistant', 'content': reply})

        # Keep last 20 messages to avoid token overflow
        if len(history) > 20:
            history = history[-20:]

        session['history'] = history
        session.modified = True

        print(f"[CHAT] User: {user_message[:80]}... | Reply: {len(reply)} chars | Chunks: {chunks_used}")

        return jsonify({'reply': reply})

    except AuthenticationError:
        print("[ERROR] Chave da API inválida")
        return jsonify({'error': 'Chave da API inválida. Verifique o arquivo .env'}), 401

    except RateLimitError:
        print("[ERROR] Rate limit atingido")
        return jsonify({'error': 'Limite de requisições atingido. Aguarde alguns segundos e tente novamente.'}), 429

    except APITimeoutError:
        print("[ERROR] Timeout na API")
        return jsonify({'error': 'A requisição demorou muito. Tente novamente.'}), 504

    except APIConnectionError:
        print("[ERROR] Erro de conexão")
        return jsonify({'error': 'Não foi possível conectar à API da OpenAI. Verifique sua conexão com a internet.'}), 502

    except Exception as e:
        print(f"[ERROR] OpenAI API: {e}")
        return jsonify({'error': f'Erro inesperado: {str(e)}'}), 500


@app.route('/upload', methods=['POST'])
def upload():
    """Receive a PDF file, extract text from all pages, save to uploads/."""
    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Nenhum arquivo selecionado'}), 400

    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Apenas arquivos PDF são aceitos'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    try:
        # Save PDF
        file.save(filepath)
        print(f"[UPLOAD] Arquivo salvo: {filename}")

        # Extract text from all pages using PyMuPDF
        doc = fitz.open(filepath)
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text())
        doc.close()

        full_text = '\n'.join(pages_text)
        num_pages = len(pages_text)

        if not full_text.strip():
            return jsonify({'error': 'Não foi possível extrair texto do PDF. O arquivo pode ser baseado em imagem.'}), 400

        # Save extracted text
        text_path = os.path.join(UPLOAD_FOLDER, 'documento.txt')
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(full_text)

        # Index document for RAG (chunking + embeddings + FAISS)
        print(f"[UPLOAD] Texto extraído: {num_pages} páginas, {len(full_text)} chars")
        rag.index_document(full_text)

        # Store active document info in session
        session['active_doc'] = filename
        session.modified = True

        return jsonify({'status': 'ok', 'pages': num_pages, 'filename': filename})

    except Exception as e:
        print(f"[ERROR] Upload: {e}")
        return jsonify({'error': f'Erro ao processar o PDF: {str(e)}'}), 500


@app.route('/remove-doc', methods=['POST'])
def remove_doc():
    """Remove the active document, extracted text, and FAISS index."""
    session.pop('active_doc', None)
    session.modified = True

    # Clean up files
    text_path = os.path.join(UPLOAD_FOLDER, 'documento.txt')
    if os.path.exists(text_path):
        os.remove(text_path)

    # Clear FAISS index
    rag.clear_index()

    print("[REMOVE] Documento e índice removidos")
    return jsonify({'status': 'ok'})


@app.route('/clear', methods=['POST'])
def clear():
    session['history'] = []
    session.modified = True
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(VECTOR_STORE_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
