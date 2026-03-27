import os
import sys
import shutil
import fitz
import rag

# =========================================================================
# SCRIPT DE INJEÇÃO MANUAL DE PDF NA IA (RAG)
# Como usar: python inject_pdf.py "Caminho\Para\Arquivo.pdf"
# =========================================================================

if len(sys.argv) < 2:
    print("Por favor, forneça o caminho para o arquivo PDF.")
    print("Exemplo: python inject_pdf.py \"../Material_Estudo_Macroinvertebrados.pdf\"")
    sys.exit(1)

pdf_path = sys.argv[1]

if not os.path.exists(pdf_path):
    print(f"Erro: O arquivo '{pdf_path}' não foi encontrado.")
    sys.exit(1)

if not pdf_path.lower().endswith('.pdf'):
    print("Erro: O arquivo precis ser do formato PDF (.pdf).")
    sys.exit(1)

# Define o diretório de destino (a pasta app/uploads)
app_dir = os.path.dirname(os.path.abspath(__file__))
uploads_dir = os.path.join(app_dir, "uploads")
os.makedirs(uploads_dir, exist_ok=True)

pdf_filename = os.path.basename(pdf_path)
dest_pdf = os.path.join(uploads_dir, pdf_filename)

# Copia o PDF para a pasta se não for o mesmo local
if os.path.abspath(pdf_path) != os.path.abspath(dest_pdf):
    shutil.copy2(pdf_path, dest_pdf)

print(f"Lendo o documento '{pdf_filename}'...")

# Extrai o texto do PDF
try:
    doc = fitz.open(dest_pdf)
    pages_text = []
    for page in doc:
        pages_text.append(page.get_text())
    doc.close()
    full_text = '\n'.join(pages_text)
except Exception as e:
    print(f"Erro ao extrair texto do PDF: {e}")
    sys.exit(1)

# Salva permanentemente como o documento de base do app
text_path = os.path.join(uploads_dir, 'documento.txt')
with open(text_path, 'w', encoding='utf-8') as f:
    f.write(full_text)

# Aciona o motor do RAG (OpenAI embeddings)
print("Limpeza do índice de inteligência anterior (RAG)...")
rag.clear_index()

print(f"Analisando e injetando as rotinas de busca IA para '{pdf_filename}'...")
success = rag.index_document(full_text)

if success:
    print(f"\n[ OK ] Sucesso! '{pdf_filename}' foi lido e processado.")
    print("A IA já está carregada e pronta para responder perguntas baseadas neste arquivo no Chat! =)")
else:
    print("\n[ ERRO ] Falha ao indexar o documento.")
