(function () {
    const toggle = document.getElementById('themeToggle');
    const icon = document.getElementById('themeIcon');

    function setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        if (icon) {
            icon.textContent = theme === 'dark' ? '☾' : '☀';
        }
    }

    const currentTheme = localStorage.getItem('theme') || 'light';
    setTheme(currentTheme);

    if (toggle) {
        toggle.addEventListener('click', function () {
            const active = document.documentElement.getAttribute('data-theme') || 'light';
            setTheme(active === 'light' ? 'dark' : 'light');
        });
    }
})();
