"""Формы для задач и категорий."""
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    DateField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, Optional

from app.models import Priority


class TaskForm(FlaskForm):
    title = StringField("Название", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Описание", validators=[Optional(), Length(max=2000)])
    priority = SelectField(
        "Приоритет",
        choices=[(p.value, p.label) for p in Priority],
        validators=[DataRequired()],
    )
    category_id = SelectField("Категория", coerce=int, validators=[Optional()])
    due_date = DateField("Срок выполнения", validators=[Optional()], format="%Y-%m-%d")
    submit = SubmitField("Сохранить")

    def set_category_choices(self, categories):
        """Заполняет список категорий пользователя (вызывается из view-функции)."""
        self.category_id.choices = [(0, "— Без категории —")] + [
            (c.id, c.name) for c in categories
        ]


class CategoryForm(FlaskForm):
    name = StringField("Название категории", validators=[DataRequired(), Length(max=50)])
    color = SelectField(
        "Цвет",
        choices=[
            ("primary", "Синий"),
            ("success", "Зелёный"),
            ("danger", "Красный"),
            ("warning", "Жёлтый"),
            ("info", "Голубой"),
            ("secondary", "Серый"),
            ("dark", "Тёмный"),
        ],
        default="secondary",
    )
    submit = SubmitField("Сохранить")
