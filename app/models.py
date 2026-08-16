"""
Модели данных: User, Category, Task.
"""
from datetime import datetime
import enum

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db, login_manager


class Priority(enum.Enum):
    """Приоритет задачи."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def label(self):
        return {
            Priority.LOW: "Низкий",
            Priority.MEDIUM: "Средний",
            Priority.HIGH: "Высокий",
        }[self]

    @property
    def badge_class(self):
        """CSS-класс Bootstrap для цветового обозначения приоритета."""
        return {
            Priority.LOW: "text-bg-success",
            Priority.MEDIUM: "text-bg-warning",
            Priority.HIGH: "text-bg-danger",
        }[self]


class User(UserMixin, db.Model):
    """Пользователь системы."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tasks = db.relationship(
        "Task", backref="author", lazy="dynamic", cascade="all, delete-orphan"
    )
    categories = db.relationship(
        "Category", backref="owner", lazy="dynamic", cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class Category(db.Model):
    """Категория/тег задачи. Принадлежит конкретному пользователю."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(20), default="secondary")  # bootstrap-цвет: primary/success/...
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    tasks = db.relationship("Task", backref="category", lazy="dynamic")

    __table_args__ = (
        db.UniqueConstraint("name", "user_id", name="uq_category_name_per_user"),
    )

    def __repr__(self):
        return f"<Category {self.name}>"


class Task(db.Model):
    """Задача пользователя."""

    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.Enum(Priority), default=Priority.MEDIUM, nullable=False)
    due_date = db.Column(db.Date, nullable=True)
    is_done = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)

    @property
    def is_overdue(self):
        """Просрочена ли задача (есть дедлайн в прошлом и она не выполнена)."""
        if self.due_date is None or self.is_done:
            return False
        return self.due_date < datetime.utcnow().date()

    def __repr__(self):
        return f"<Task {self.title}>"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
