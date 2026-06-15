(function () {
    const html = document.documentElement;
    const btn = document.getElementById('themeToggle');
    const icon = document.getElementById('toggleIcon');
    const label = document.getElementById('toggleLabel');

    // Persist preference
    const saved = localStorage.getItem('theme') || 'light';
    html.setAttribute('data-theme', saved);
    updateBtn(saved);

    btn.addEventListener('click', () => {
        const current = html.getAttribute('data-theme');
        const next = current === 'light' ? 'dark' : 'light';
        html.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        updateBtn(next);
    });

    function updateBtn(theme) {
        if (theme === 'dark') {
            icon.textContent = '☀️';
            if (label) label.textContent = 'Light Mode';
        } else {
            icon.textContent = '🌙';
            if (label) label.textContent = 'Dark Mode';
        }
    }
})();