# webhook.py
import os
from flask import Flask, request, jsonify
import requests
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    raise ValueError("❌ Отсутствуют BOT_TOKEN или CHAT_ID в .env")

@app.route('/webhook', methods=['POST'])
def handle_submission():
    try:
        data = request.get_json()
        
        if not data or 'query' not in data or 'contact' not in data:
            return jsonify({"error": "Неверный формат данных"}), 400

        query = data['query'].strip()
        contact = data['contact'].strip()

        # Формируем сообщение
        message = (
            "📩 <b>Новая заявка на подбор тарифа!</b>\n\n"
            f"💬 <b>Запрос:</b> {query}\n"
            f"📞 <b>Контакт:</b> {contact}"
        )

        # Отправляем в Telegram
        telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }

        response = requests.post(telegram_url, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ Сообщение отправлено в Telegram")
            return jsonify({"status": "success"}), 200
        else:
            error_msg = response.json().get("description", "Неизвестная ошибка")
            print(f"❌ Ошибка Telegram: {error_msg}")
            return jsonify({"error": f"Telegram error: {error_msg}"}), 500

    except Exception as e:
        print(f"🔥 Ошибка в webhook: {str(e)}")
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

# Health-check для хостингов
@app.route('/')
def health():
    return "✅ Webhook is running", 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 Запуск сервера на порту {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)