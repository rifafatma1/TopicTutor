(function () {

    // ===== DARK MODE =====
    const html = document.documentElement;
    const btn = document.getElementById('themeToggle');
    const icon = document.getElementById('toggleIcon');
    const label = document.getElementById('toggleLabel');

    const saved = localStorage.getItem('theme') || 'light';
    html.setAttribute('data-theme', saved);
    updateBtn(saved);

    btn.addEventListener('click', () => {
        const next = html.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
        html.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        updateBtn(next);
    });

    function updateBtn(t) {
        icon.textContent = t === 'dark' ? '☀️' : '🌙';
        if (label) label.textContent = t === 'dark' ? 'Light Mode' : 'Dark Mode';
    }

    // ===== ANIMATE BARS ON SCROLL =====
    const bars = document.querySelectorAll('.bar-fill');

    const barObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const target = el.getAttribute('data-width') || '0';
                el.style.width = target + '%';
                barObserver.unobserve(el);
            }
        });
    }, { threshold: 0.2 });

    bars.forEach(bar => barObserver.observe(bar));

    // ===== ANIMATE TABLE ROWS ON SCROLL =====
    const rows = document.querySelectorAll('tbody tr');

    const rowObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry, i) => {
            if (entry.isIntersecting) {
                setTimeout(() => {
                    entry.target.classList.add('visible');
                }, i * 40);
                rowObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    rows.forEach(row => rowObserver.observe(row));

})();