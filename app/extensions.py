"""
Инициализация расширений Flask отдельно от app/__init__.py,
чтобы избежать циклических импортов между модулями (models, blueprints и т.д.).
"""
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Пожалуйста, войдите в систему, чтобы получить доступ к этой странице."
login_manager.login_message_category = "warning"
