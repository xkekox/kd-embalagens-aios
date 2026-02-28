import requests
import json
import codecs
import sys
import io

# Forçando o console a não bugar com acentos no Windows 
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

MODAL_API_KEY = "modalresearch_wy28QRvw84MjHzeCoYWY8BmEAfAD7AqT7OCgUHQGU7A"
MODAL_URL = "https://api.us-west-2.modal.direct/v1/chat/completions"

# Rota padrão onde seu Ollama roda no computador
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "gpt-oss:120b-cloud"

def perguntar_ao_agente(mensagem_usuario, instrucao_sistema):
    # ------------- TENTATIVA 1: O CÉREBRO PRINCIPAL (GLM-5 na Modal) -------------
    try:
        headers_modal = {"Content-Type": "application/json", "Authorization": f"Bearer {MODAL_API_KEY}"}
        payload_modal = {
            "model": "zai-org/GLM-5-FP8", 
            "messages": [
                {"role": "system", "content": instrucao_sistema},
                {"role": "user", "content": mensagem_usuario}
            ],
            "max_tokens": 1000, "temperature": 0.5 
        }
        
        response = requests.post(MODAL_URL, headers=headers_modal, json=payload_modal, timeout=5)
        response.raise_for_status() 
        return response.json()['choices'][0]['message']['content']
        
    except requests.exceptions.RequestException as e:
        pass # Ignora o erro da modal silenciosamente
    
    # ------------- TENTATIVA 2: O CÉREBRO BACKUP (Ollama Local) -------------
    try:
        payload_ollama = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": instrucao_sistema},
                {"role": "user", "content": mensagem_usuario}
            ],
            "stream": False # Pra esperar o texto inteiro antes de cuspir
        }
        
        response_ollama = requests.post(OLLAMA_URL, json=payload_ollama, timeout=120)
        response_ollama.raise_for_status()
        
        return response_ollama.json()['message']['content']

    except Exception as e2:
        return f"🚨 Falha crítica: Nem Modal nem Ollama responderam. Verifique se o Ollama está ligado."


if __name__ == "__main__":
    prompt_sistema = "Você é um especialista em Marketing Digital focado em alta conversão. Seja agressivo (mas persuasivo) na sua copy como o Thiago Finch. Responda em Português do Brasil de forma curta e direta."

    print("\n" + "="*50)
    print("🤖 AIOS - AGENTE MARKETING ATIVADO (SISTEMA HÍBRIDO)")
    print(" Digite 'sair' para encerrar o programa.")
    print("="*50 + "\n")
    
    # ---------------- LOOP DE CHAT INFINITO ----------------
    while True:
        # Pega a frase que você digitar no teclado
        tarefa = input("👨🏻‍💻 Você: ")
        
        # Se escrever tentar sair, ele desliga o Agente
        if tarefa.lower() == 'sair':
            print("Desligando agente. Até logo!")
            break
            
        print("🧠 Agente está digitando...")
        resposta = perguntar_ao_agente(tarefa, prompt_sistema)
        
        print("\n🗣️ AGENTE FINCH:")
        print(resposta)
        print("-" * 50 + "\n")
