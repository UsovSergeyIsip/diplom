// auth.js - Авторизация через API (полностью на сервере)

let currentUser = null;

// ============================================================
// 1. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
// ============================================================

function getToken() {
    return localStorage.getItem('access_token');
}

function getAuthHeader() {
    const token = getToken();
    return token ? { 'Authorization': `Bearer ${token}` } : {};
}

function showMessage(text, type = 'info') {
    const box = document.getElementById('messageBox') || document.getElementById('profileMessage');
    if (box) {
        const colors = {
            success: '#e8f5e9',
            error: '#ffebee',
            info: '#e3f2fd'
        };
        const textColors = {
            success: '#2e7d32',
            error: '#c62828',
            info: '#0d47a1'
        };
        box.innerHTML = `<div style="padding:10px;border-radius:8px;background:${colors[type]||colors.info};color:${textColors[type]||textColors.info};margin:10px 0;">${text}</div>`;
        setTimeout(() => { box.innerHTML = ''; }, 3000);
    }
}

// ============================================================
// 2. API-ВЫЗОВЫ
// ============================================================

async function register(username, password) {
    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                username, 
                password, 
                email: `${username}@example.com` 
            })
        });
        const data = await response.json();
        if (response.ok) {
            return { success: true, message: 'Регистрация успешна! Теперь войдите.' };
        }
        return { success: false, message: data.error || 'Ошибка регистрации' };
    } catch (e) {
        return { success: false, message: 'Ошибка соединения с сервером' };
    }
}

async function login(username, password) {
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();
        if (response.ok) {
            currentUser = data.user;
            localStorage.setItem('access_token', data.access_token);
            localStorage.setItem('chess_current_user', JSON.stringify(currentUser));
            
            // ОБНОВЛЯЕМ UI СРАЗУ ПОСЛЕ ВХОДА
            if (typeof updateAuthUI === 'function') {
                updateAuthUI();
            }
            
            return { success: true, user: currentUser };
        }
        return { success: false, message: data.error || 'Неверное имя или пароль' };
    } catch (e) {
        return { success: false, message: 'Ошибка соединения с сервером' };
    }
}

function logout() {
    currentUser = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('chess_current_user');
    // Обновляем UI после выхода
    if (typeof updateAuthUI === 'function') updateAuthUI();
    return { success: true };
}

async function getProfile() {
    const token = getToken();
    if (!token) return null;
    
    try {
        const response = await fetch(`/api/profile?token=${token}`);
        const data = await response.json();
        if (!data.error) {
            // Обновляем локального пользователя
            const user = {
                id: data.id,
                username: data.username,
                email: data.email,
                rating: data.rating,
                avatar: data.avatar,
                bio: data.bio,
                created_at: data.created_at,
                stats: data.stats || {
                    total_wins: 0,
                    easy_wins: 0,
                    medium_wins: 0,
                    hard_wins: 0,
                    total_points: 0,
                    draws: 0,
                    losses: 0
                }
            };
            localStorage.setItem('chess_current_user', JSON.stringify(user));
            currentUser = user;
            return user;
        } else {
            // Токен невалиден — очищаем
            localStorage.removeItem('access_token');
            localStorage.removeItem('chess_current_user');
            currentUser = null;
            return null;
        }
    } catch (e) {
        return null;
    }
}

async function updateProfile(updates) {
    const token = getToken();
    if (!token) return { success: false, message: 'Не авторизован' };
    
    try {
        const response = await fetch('/api/profile/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ token, ...updates })
        });
        const data = await response.json();
        if (response.ok && data.success) {
            // Обновляем локального пользователя
            const user = JSON.parse(localStorage.getItem('chess_current_user') || '{}');
            Object.assign(user, updates);
            localStorage.setItem('chess_current_user', JSON.stringify(user));
            currentUser = user;
            return { success: true };
        }
        return { success: false, message: data.error || 'Ошибка обновления' };
    } catch (e) {
        return { success: false, message: 'Ошибка соединения с сервером' };
    }
}

async function changePassword(oldPassword, newPassword) {
    const token = getToken();
    if (!token) return { success: false, message: 'Не авторизован' };
    
    try {
        const response = await fetch('/api/change-password', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                token,
                old_password: oldPassword,
                new_password: newPassword
            })
        });
        const data = await response.json();
        if (data.success) {
            return { success: true };
        }
        return { success: false, message: data.error || 'Ошибка смены пароля' };
    } catch (e) {
        return { success: false, message: 'Ошибка соединения с сервером' };
    }
}

async function updateUserStats(difficulty, result) {
    const token = getToken();
    if (!token) return null;
    
    try {
        const response = await fetch('/api/game/result', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                token,
                result,
                difficulty
            })
        });
        const data = await response.json();
        if (data.success) {
            // Обновляем локального пользователя
            const user = JSON.parse(localStorage.getItem('chess_current_user') || '{}');
            user.rating = data.new_rating;
            if (user.stats) {
                user.stats.total_points = data.stats.total_points;
                user.stats.total_wins = data.stats.total_wins;
                user.stats.easy_wins = data.stats.easy_wins;
                user.stats.medium_wins = data.stats.medium_wins;
                user.stats.hard_wins = data.stats.hard_wins;
                user.stats.draws = data.stats.draws;
                user.stats.losses = data.stats.losses;
            }
            localStorage.setItem('chess_current_user', JSON.stringify(user));
            currentUser = user;
            return data;
        }
        return null;
    } catch (e) {
        return null;
    }
}

async function getLeaderboard() {
    try {
        const response = await fetch('/api/leaderboard');
        const data = await response.json();
        return data.map(item => ({
            rank: item.rank,
            username: item.username,
            totalWins: item.total_wins,
            easyWins: item.easy_wins,
            mediumWins: item.medium_wins,
            hardWins: item.hard_wins,
            totalPoints: item.total_points,
            rating: item.rating
        }));
    } catch (e) {
        return [];
    }
}

function isAuthenticated() {
    const token = getToken();
    // Также проверяем, что есть пользователь в localStorage
    const user = localStorage.getItem('chess_current_user');
    return token !== null && token !== '' && user !== null && user !== 'null';
}

// ============================================================
// 3. ЗАГРУЗКА АВАТАРА
// ============================================================

function uploadAvatar(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = function(e) {
            updateProfile({ avatar: e.target.result })
                .then(result => {
                    if (result.success) resolve(result);
                    else reject(result);
                });
        };
        reader.readAsDataURL(file);
    });
}

// ============================================================
// 4. UI-ФУНКЦИИ
// ============================================================

function escapeHtml(str) {
    if (!str) return '';
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

function logoutAndRefresh() {
    logout();
    window.location.href = 'index.html';
}

function updateAuthUI() {
    const authWidget = document.getElementById('authWidget');
    if (!authWidget) return;
    
    // Сначала пробуем получить пользователя из localStorage
    let user = JSON.parse(localStorage.getItem('chess_current_user') || 'null');
    
    // Если в localStorage нет, но есть currentUser - используем его
    if (!user && currentUser) {
        user = currentUser;
    }
    
    // Если есть токен, но нет пользователя - пробуем восстановить
    if (!user && getToken()) {
        restoreSession().then(() => {
            // После восстановления обновляем UI рекурсивно
            updateAuthUI();
        });
        return;
    }
    
    if (user) {
        currentUser = user;
        authWidget.innerHTML = `
            <div class="user-menu">
                <a href="profile.html" class="user-name-link">
                    <span class="user-name">${escapeHtml(user.username)}</span>
                </a>
                <button class="logout-btn" onclick="logoutAndRefresh()" title="Выйти">🚪</button>
            </div>
        `;
    } else {
        currentUser = null;
        authWidget.innerHTML = `
            <div class="auth-buttons">
                <a href="login.html" class="auth-btn">Вход</a>
                <a href="register.html" class="auth-btn">Регистрация</a>
            </div>
        `;
    }
}

// ============================================================
// 5. ВОССТАНОВЛЕНИЕ СЕССИИ
// ============================================================

async function restoreSession() {
    const token = getToken();
    if (!token) {
        currentUser = null;
        localStorage.removeItem('chess_current_user');
        return false;
    }
    
    // Пробуем получить профиль с сервера
    const user = await getProfile();
    if (user) {
        currentUser = user;
        // Обновляем UI
        if (typeof updateAuthUI === 'function') {
            updateAuthUI();
        }
        return true;
    } else {
        // Токен невалиден
        localStorage.removeItem('access_token');
        localStorage.removeItem('chess_current_user');
        currentUser = null;
        if (typeof updateAuthUI === 'function') {
            updateAuthUI();
        }
        return false;
    }
}

// ============================================================
// 6. ПРОВЕРКА АВТОРИЗАЦИИ С ПЕРЕНАПРАВЛЕНИЕМ
// ============================================================

async function requireAuth(redirectUrl = 'login.html') {
    const authenticated = await restoreSession();
    if (!authenticated) {
        localStorage.setItem('redirect_after_login', window.location.pathname);
        window.location.href = redirectUrl;
        return false;
    }
    return true;
}

// ============================================================
// 7. ИНИЦИАЛИЗАЦИЯ
// ============================================================

// Восстанавливаем сессию при загрузке любой страницы
document.addEventListener('DOMContentLoaded', function() {
    restoreSession().then(() => {
        // Проверяем, если страница защищена и пользователь не авторизован
        const isProtected = document.body.dataset.protected === 'true';
        if (isProtected && !currentUser) {
            const redirect = localStorage.getItem('redirect_after_login') || window.location.pathname;
            localStorage.setItem('redirect_after_login', redirect);
            window.location.href = 'login.html';
        }
    });
});

// Экспортируем функции для использования в других файлах
window.currentUser = currentUser;
window.register = register;
window.login = login;
window.logout = logout;
window.getProfile = getProfile;
window.updateProfile = updateProfile;
window.changePassword = changePassword;
window.updateUserStats = updateUserStats;
window.getLeaderboard = getLeaderboard;
window.isAuthenticated = isAuthenticated;
window.uploadAvatar = uploadAvatar;
window.escapeHtml = escapeHtml;
window.logoutAndRefresh = logoutAndRefresh;
window.updateAuthUI = updateAuthUI;
window.restoreSession = restoreSession;
window.requireAuth = requireAuth;