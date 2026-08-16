/**
 * Переключатель светлой/тёмной темы.
 * Сохраняет выбор пользователя в localStorage браузера (это обычный сайт,
 * а не встроенный артефакт, поэтому localStorage работает штатно).
 */
(function () {
    const STORAGE_KEY = "todo-app-theme";
    const html = document.documentElement;
    const toggleBtn = document.getElementById("theme-toggle");
    const icon = document.getElementById("theme-icon");

    function applyTheme(theme) {
        html.setAttribute("data-bs-theme", theme);
        if (icon) {
            icon.className = theme === "dark" ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
        }
    }

    // При загрузке — берём сохранённую тему или системную настройку
    const saved = localStorage.getItem(STORAGE_KEY);
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(saved || (prefersDark ? "dark" : "light"));

    if (toggleBtn) {
        toggleBtn.addEventListener("click", function () {
            const current = html.getAttribute("data-bs-theme");
            const next = current === "dark" ? "light" : "dark";
            applyTheme(next);
            localStorage.setItem(STORAGE_KEY, next);
        });
    }
})();
