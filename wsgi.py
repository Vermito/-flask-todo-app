"""
WSGI entry point для продакшн-серверов (gunicorn, uWSGI и т.п.).
Пример запуска: gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app

app = create_app(os.environ.get("FLASK_CONFIG", "production"))

if __name__ == "__main__":
    app.run()
