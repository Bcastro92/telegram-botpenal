import requests
import time
from bs4 import BeautifulSoup

# Configurações do Telegram
TELEGRAM_TOKEN = "8643675251:AAGDttiV0Q-SgIWWktK-ll3SO5ADDiaFw-k"
CHAT_ID = "1650297789"

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text}
    r = requests.post(url, data=payload)
    print("Mensagem enviada:", text, "Status:", r.status_code)

# --- Polymarket (Gamma API) ---
def get_all_events():
    url = "https://gamma-api.polymarket.com/markets"
    response = requests.get(url)
    print("Status da API:", response.status_code)
    print("Resposta bruta:", response.text[:500])  # debug: primeiros 500 caracteres

    try:
        data = response.json()
    except ValueError:
        print("⚠️ Erro: resposta inválida da API Polymarket")
        return []
    # Filtro mais amplo para futebol
    football_events = [
        m for m in data
        if any(word in m.get("category", "").lower() for word in ["football", "soccer", "sports"])
    ]
    return football_events

# --- Google ---
def check_google_penalty(team_name):
    url = f"https://www.google.com/search?q={team_name}+placar+ao+vivo"
    headers = {"User-Agent": "Mozilla/5.0"}
    page = requests.get(url, headers=headers)
    soup = BeautifulSoup(page.text, "html.parser")
    return "Pênaltis" in soup.text

def monitor():
    while True:
        try:
            events = get_all_events()
            for event in events:
                outcomes = event.get('outcomes', [])
                prices = [o.get('price', 0) for o in outcomes]
                teams = [o.get('title', '') for o in outcomes]

                # Verifica se ambos os lados estão a 0,1¢
                if prices and all(p <= 0.001 for p in prices):
                    # Confirma se algum dos times está em pênaltis
                    if any(check_google_penalty(team) for team in teams):
                        send_telegram_message(f"⚽ ALERTA: {teams} a 0,1¢ e jogo confirmado em pênaltis!")
        except Exception as e:
            print("Erro:", e)
        time.sleep(30)

# --- Teste inicial ---
events = get_all_events()
send_telegram_message(f"✅ Bot conectado! {len(events)} mercados de futebol encontrados no Polymarket")

# --- Teste manual com um time específico ---
team = "Flamengo"
resultado = check_google_penalty(team)
send_telegram_message(f"🔎 Teste Google: {team} está em pênaltis? {resultado}")

# --- Inicia monitoramento automático ---
monitor()

