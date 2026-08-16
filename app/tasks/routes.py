"""
CRUD-маршруты для задач + управление категориями.
Все запросы фильтруются по current_user, чтобы у каждого пользователя были только свои задачи.
"""
from datetime import datetime

from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.tasks import bp
from app.tasks.forms import TaskForm, CategoryForm
from app.extensions import db
from app.models import Task, Category, Priority


def _get_user_categories():
    return Category.query.filter_by(user_id=current_user.id).order_by(Category.name).all()


@bp.route("/")
@login_required
def index():
    """Список задач с поиском, фильтрацией и сортировкой по сроку."""
    query = Task.query.filter_by(user_id=current_user.id)

    # --- Поиск по названию/описанию ---
    search = request.args.get("q", "").strip()
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Task.title.ilike(like), Task.description.ilike(like)))

    # --- Фильтр по статусу ---
    status = request.args.get("status", "all")
    if status == "active":
        query = query.filter_by(is_done=False)
    elif status == "done":
        query = query.filter_by(is_done=True)

    # --- Фильтр по категории ---
    category_id = request.args.get("category", type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)

    # --- Фильтр по приоритету ---
    priority = request.args.get("priority")
    if priority in [p.value for p in Priority]:
        query = query.filter_by(priority=Priority(priority))

    # --- Сортировка ---
    sort = request.args.get("sort", "due_date")
    if sort == "due_date":
        query = query.order_by(Task.due_date.is_(None), Task.due_date.asc())
    elif sort == "priority":
        # HIGH -> MEDIUM -> LOW: сортируем через CASE
        priority_order = db.case(
            (Task.priority == Priority.HIGH, 0),
            (Task.priority == Priority.MEDIUM, 1),
            (Task.priority == Priority.LOW, 2),
            else_=3,
        )
        query = query.order_by(priority_order)
    elif sort == "created":
        query = query.order_by(Task.created_at.desc())

    page = request.args.get("page", 1, type=int)
    pagination = query.paginate(page=page, per_page=20, error_out=False)
    tasks = pagination.items

    categories = _get_user_categories()

    return render_template(
        "tasks/index.html",
        title="Мои задачи",
        tasks=tasks,
        pagination=pagination,
        categories=categories,
        priorities=list(Priority),
        current_status=status,
        current_category=category_id,
        current_priority=priority,
        current_sort=sort,
        search=search,
    )


@bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    form = TaskForm()
    form.set_category_choices(_get_user_categories())

    if form.validate_on_submit():
        task = Task(
            title=form.title.data.strip(),
            description=form.description.data,
            priority=Priority(form.priority.data),
            due_date=form.due_date.data,
            category_id=form.category_id.data if form.category_id.data else None,
            user_id=current_user.id,
        )
        db.session.add(task)
        db.session.commit()
        flash("Задача создана.", "success")
        return redirect(url_for("tasks.index"))

    return render_template("tasks/form.html", title="Новая задача", form=form, is_edit=False)


@bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()

    form = TaskForm(obj=task)
    form.set_category_choices(_get_user_categories())

    if request.method == "GET":
        form.priority.data = task.priority.value
        form.category_id.data = task.category_id or 0

    if form.validate_on_submit():
        task.title = form.title.data.strip()
        task.description = form.description.data
        task.priority = Priority(form.priority.data)
        task.due_date = form.due_date.data
        task.category_id = form.category_id.data if form.category_id.data else None
        db.session.commit()
        flash("Задача обновлена.", "success")
        return redirect(url_for("tasks.index"))

    return render_template("tasks/form.html", title="Редактировать задачу", form=form, is_edit=True, task=task)


@bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash("Задача удалена.", "info")
    return redirect(url_for("tasks.index"))


@bp.route("/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_done(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    task.is_done = not task.is_done
    db.session.commit()

    if task.is_done:
        flash(f'Задача "{task.title}" отмечена как выполненная.', "success")
    else:
        flash(f'Задача "{task.title}" возвращена в активные.', "info")

    return redirect(request.referrer or url_for("tasks.index"))


# --- Категории ---

@bp.route("/categories")
@login_required
def categories():
    cats = _get_user_categories()
    return render_template("tasks/categories.html", title="Категории", categories=cats, form=CategoryForm())


@bp.route("/categories/create", methods=["POST"])
@login_required
def create_category():
    form = CategoryForm()
    if form.validate_on_submit():
        existing = Category.query.filter_by(user_id=current_user.id, name=form.name.data.strip()).first()
        if existing:
            flash("Категория с таким названием уже существует.", "warning")
        else:
            cat = Category(name=form.name.data.strip(), color=form.color.data, user_id=current_user.id)
            db.session.add(cat)
            db.session.commit()
            flash("Категория создана.", "success")
    else:
        flash("Не удалось создать категорию. Проверьте введённые данные.", "danger")

    return redirect(url_for("tasks.categories"))


@bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@login_required
def delete_category(category_id):
    cat = Category.query.filter_by(id=category_id, user_id=current_user.id).first_or_404()
    db.session.delete(cat)
    db.session.commit()
    flash("Категория удалена.", "info")
    return redirect(url_for("tasks.categories"))
