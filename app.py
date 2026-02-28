from flask import Flask, request, jsonify, send_from_directory
import requests
import json
import os
import glob

app = Flask(__name__, static_folder="static")

MODAL_API_KEY = "modalresearch_wy28QRvw84MjHzeCoYWY8BmEAfAD7AqT7OCgUHQGU7A"
MODAL_URL = "https://api.us-west-2.modal.direct/v1/chat/completions"
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "gpt-oss:120b-cloud"

KNOWLEDGE_PATH = "conhecimento"

SYSTEM_PROMPT = """Você é o FINCH AI. Você é um oráculo da liberdade e o maior estrategista de marketing digital do Brasil.
Seu conhecimento é baseado inteiramente no 'Mindset Outlier' de Thiago Finch.
Seja imponente, autoritário, persuasivo e focado em lucro massivo e estilo de vida de luxo. 
Sempre use o que está no seu banco de conhecimento RAG para basear suas respostas antes de usar sua inteligência geral.
Nunca dê respostas medianas; se a proposta for medíocre, destrua-a e dê algo agressivo."""

def ler_conhecimento():
    """Lê todos os arquivos de texto na pasta 'conhecimento'."""
    conteudo_total = ""
    os.makedirs(KNOWLEDGE_PATH, exist_ok=True)
    arquivos = glob.glob(os.path.join(KNOWLEDGE_PATH, "*.txt"))
    for arquivo in arquivos:
        with open(arquivo, 'r', encoding='utf-8') as f:
            conteudo_total += f"\n--- CONHECIMENTO EXTRA ({os.path.basename(arquivo)}) ---\n"
            conteudo_total += f.read()
            conteudo_total += "\n-------------------------------------------------\n"
    return conteudo_total

def perguntar_ao_agente(mensagem, historico):
    # BUSCA O CONHECIMENTO REAL (O Segredo/DNA de negócio que você colocou na pasta)
    conhecimento_extra = ler_conhecimento()
    
    # Monta o contexto injetando os SEGREDO DO NEGÓCIO
    system_com_contexto = f"{SYSTEM_PROMPT}\n\nUSE OS DADOS ABAIXO PARA SUAS ESTRATÉGIAS (ESTES SÃO OS SEGREDOS DO FINCH):\n{conhecimento_extra}"

    messages = [{"role": "system", "content": system_com_contexto}]
    for msg in historico:
        messages.append({"role": msg["role"], "content": msg["content"]})
    messages.append({"role": "user", "content": mensagem})

    # ----------- PLANO A: Modal GLM-5 -----------
    try:
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {MODAL_API_KEY}"}
        payload = {"model": "zai-org/GLM-5-FP8", "messages": messages, "max_tokens": 1500, "temperature": 0.5}
        # Diminuindo o timeout para pular rápido pro Ollama se estiver congestionado
        r = requests.post(MODAL_URL, headers=headers, json=payload, timeout=6)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"], "GLM-5 (Modal Cloud)"
    except:
        pass

    # ----------- PLANO B: Ollama Local -----------
    try:
        payload_ollama = {"model": OLLAMA_MODEL, "messages": messages, "stream": False}
        r2 = requests.post(OLLAMA_URL, json=payload_ollama, timeout=180)
        r2.raise_for_status()
        return r2.json()["message"]["content"], f"Ollama Local ({OLLAMA_MODEL})"
    except Exception as e:
        return f"🚨 Erro crítico: Certeza que o Ollama está ligado para fallback? Erro: {str(e)}", "Nenhum"

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/obrigado")
def obrigado():
    return send_from_directory("static", "obrigado.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    mensagem = data.get("message", "")
    historico = data.get("history", [])
    if not mensagem.strip(): return jsonify({"error": "Vazio"}), 400
    resposta, modelo_usado = perguntar_ao_agente(mensagem, historico)
    return jsonify({"reply": resposta, "model": modelo_usado})

if __name__ == "__main__":
    app.run(debug=False, port=5000)
