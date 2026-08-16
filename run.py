"""
Точка входа для локальной разработки.
Запуск: python run.py  (или flask run, если задан FLASK_APP=run.py)
"""
import os
from dotenv import load_dotenv

load_dotenv()  # подхватываем переменные из .env, если файл существует

from app import create_app
from app.extensions import db
from app.models import User, Category, Task

app = create_app(os.environ.get("FLASK_CONFIG", "development"))


@app.shell_context_processor
def make_shell_context():
    """Позволяет использовать `flask shell` сразу с моделями и db в контексте."""
    return {"db": db, "User": User, "Category": Category, "Task": Task}


if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", True), host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
