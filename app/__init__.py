"""
Фабрика приложения (Application Factory Pattern).
Позволяет создавать несколько экземпляров приложения с разной конфигурацией
(например, для тестов) и избегать циклических импортов.
"""
import os
from flask import Flask, render_template

from config import config
from app.extensions import db, migrate, login_manager, csrf


def create_app(config_name=None):
    """Создаёт и настраивает экземпляр Flask-приложения."""
    if config_name is None:
        config_name = os.environ.get("FLASK_CONFIG", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    # Гарантируем существование папки instance/ (там лежит SQLite БД)
    os.makedirs(app.instance_path, exist_ok=True)

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Регистрация моделей (важно для Flask-Migrate)
    from app import models  # noqa: F401

    # Регистрация blueprint'ов
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    from app.tasks import bp as tasks_bp
    app.register_blueprint(tasks_bp, url_prefix="/tasks")

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    # Обработчики ошибок
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Контекстный процессор: делаем текущий год доступным во всех шаблонах
    @app.context_processor
    def inject_globals():
        from datetime import datetime
        return {"current_year": datetime.utcnow().year}

    return app
