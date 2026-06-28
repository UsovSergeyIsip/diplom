function initTheme() {
    const savedTheme = localStorage.getItem('chess-theme') || 'light';
    document.body.setAttribute('data-theme', savedTheme);
    
    const lightBtn = document.getElementById('theme-light');
    const darkBtn = document.getElementById('theme-dark');
    
    if (lightBtn && darkBtn) {
        if (savedTheme === 'light') {
            lightBtn.classList.add('active');
            darkBtn.classList.remove('active');
        } else {
            darkBtn.classList.add('active');
            lightBtn.classList.remove('active');
        }
        
        lightBtn.onclick = () => {
            document.body.setAttribute('data-theme', 'light');
            localStorage.setItem('chess-theme', 'light');
            lightBtn.classList.add('active');
            darkBtn.classList.remove('active');
        };
        
        darkBtn.onclick = () => {
            document.body.setAttribute('data-theme', 'dark');
            localStorage.setItem('chess-theme', 'dark');
            darkBtn.classList.add('active');
            lightBtn.classList.remove('active');
        };
    }
}

function setActiveMenu() {
    const currentPage = window.location.pathname.split('/').pop();
    document.querySelectorAll('.menu-btn').forEach(btn => {
        const href = btn.getAttribute('href');
        if (href === currentPage || (currentPage === '' && href === 'index.html')) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

// Функция для обновления UI авторизации
function updateAuthUI() {
    const authContainer = document.getElementById('authWidget');
    if (!authContainer) return;
    
    // Проверяем, есть ли currentUser (из auth.js)
    if (typeof currentUser !== 'undefined' && currentUser) {
        authContainer.innerHTML = `
            <div class="user-menu">
                <a href="profile.html" class="user-name-link">
                    <span class="user-name">${escapeHtml(currentUser.username)}</span>
                </a>
                <button class="logout-btn" onclick="logoutAndRedirect()" title="Выйти">🚪</button>
            </div>
        `;
    } else {
        authContainer.innerHTML = `
            <div class="auth-buttons">
                <a href="login.html" class="auth-btn">Вход</a>
                <a href="register.html" class="auth-btn">Регистрация</a>
            </div>
        `;
    }
}

// Функция для выхода с перенаправлением
function logoutAndRedirect() {
    if (typeof logout === 'function') {
        logout();
    }
    window.location.href = 'index.html';
}

// Функция экранирования HTML
function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

// Проверка авторизации (для страниц с ограниченным доступом)
function isAuthenticated() {
    return typeof currentUser !== 'undefined' && currentUser !== null;
}

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    setActiveMenu();
    if (typeof updateAuthUI === 'function') updateAuthUI();
});