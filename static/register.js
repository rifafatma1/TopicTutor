/* =============================================
   TOPICTUTOR — REGISTER PAGE JS
   Handles: dark/light theme toggle + persistence
   ============================================= */

(function () {
    const html       = document.documentElement;
    const toggleBtn  = document.getElementById('themeToggle');
    const icon       = toggleBtn.querySelector('.toggle-icon');
    const label      = toggleBtn.querySelector('.toggle-label');

    const DARK  = 'dark';
    const LIGHT = 'light';
    const KEY   = 'tt-theme';

    /* --- Apply theme to DOM --- */
    function applyTheme(theme) {
        html.setAttribute('data-theme', theme);
        if (theme === DARK) {
            icon.textContent  = '☀️';
            label.textContent = 'Light Mode';
        } else {
            icon.textContent  = '🌙';
            label.textContent = 'Dark Mode';
        }
    }

    /* --- Load saved preference or system preference --- */
    function loadTheme() {
        const saved = localStorage.getItem(KEY);
        if (saved) return saved;
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? DARK : LIGHT;
    }

    /* --- Toggle handler --- */
    toggleBtn.addEventListener('click', function () {
        const current = html.getAttribute('data-theme');
        const next    = current === DARK ? LIGHT : DARK;
        applyTheme(next);
        try { localStorage.setItem(KEY, next); } catch (_) {}
    });

    /* --- Init --- */
    applyTheme(loadTheme());

    /* --- Live system preference changes (if user hasn't overridden) --- */
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function (e) {
        if (!localStorage.getItem(KEY)) {
            applyTheme(e.matches ? DARK : LIGHT);
        }
    });
})();