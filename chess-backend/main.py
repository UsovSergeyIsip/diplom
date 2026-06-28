from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
import uvicorn
import os
import hashlib
from jose import jwt
import datetime
from typing import Optional, List, Dict

# ============================================================
# 1. НАСТРОЙКИ
# ============================================================

SECRET_KEY = "chess-club-secret-key-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 часа

# ============================================================
# 2. РЕПОЗИТОРИЙ (хранилище данных в памяти)
# ============================================================

class Repository:
    def __init__(self):
        self.users = []
        self.next_user_id = 1
        self.user_stats = []
        self.games = []
        self.next_game_id = 1
        self.rating_history = []
        self.tactics_tasks = []
        self.next_task_id = 1
        self.puzzle_attempts = []
        self.next_attempt_id = 1
        self._init_test_data()
    
    def _init_test_data(self):
        """Создание тестовых данных"""
        self.add_user("admin", "admin@chess.com", "admin123")
        self._add_tactics_tasks()
    
    def _add_tactics_tasks(self):
        """Добавление тактических задач"""
        tasks = [
            {"fen": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4", 
             "correct_move": "Nxe5", "topic": "fork", "difficulty": "easy"},
            {"fen": "r1bqkb1r/pppp1ppp/2n2n2/4N2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 4 4", 
             "correct_move": "Nxe5", "topic": "fork", "difficulty": "easy"},
            {"fen": "r1bqkbnr/ppp2ppp/2np4/4p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 2 5", 
             "correct_move": "Bg5", "topic": "pin", "difficulty": "medium"},
            {"fen": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4", 
             "correct_move": "Qxf7", "topic": "checkmate", "difficulty": "hard"},
        ]
        for task in tasks:
            self.add_tactics_task(
                fen=task["fen"],
                correct_move=task["correct_move"],
                topic=task["topic"],
                difficulty=task["difficulty"]
            )
    
    # --- ПОЛЬЗОВАТЕЛИ ---
    
    def add_user(self, username: str, email: str, password: str):
        for u in self.users:
            if u["username"] == username:
                return {"error": "Имя пользователя уже занято"}
            if u["email"] == email:
                return {"error": "Email уже используется"}
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        user = {
            "id": self.next_user_id,
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "avatar": None,
            "bio": "",
            "rating": 1200,
            "created_at": datetime.datetime.now().isoformat()
        }
        self.users.append(user)
        self.next_user_id += 1
        
        self.user_stats.append({
            "user_id": user["id"],
            "total_wins": 0,
            "easy_wins": 0,
            "medium_wins": 0,
            "hard_wins": 0,
            "total_points": 0,
            "draws": 0,
            "losses": 0
        })
        
        return {"success": True, "user_id": user["id"]}
    
    def get_user_by_username(self, username: str):
        for u in self.users:
            if u["username"] == username:
                return u
        return None
    
    def get_user_by_id(self, user_id: int):
        for u in self.users:
            if u["id"] == user_id:
                return u
        return None
    
    def get_user_stats(self, user_id: int):
        for s in self.user_stats:
            if s["user_id"] == user_id:
                return s
        return None
    
    def update_user(self, user_id: int, username: str = None, bio: str = None, avatar: str = None):
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        if username:
            for u in self.users:
                if u["username"] == username and u["id"] != user_id:
                    return {"error": "Имя пользователя уже занято"}
            user["username"] = username
        
        if bio is not None:
            user["bio"] = bio
        if avatar is not None:
            user["avatar"] = avatar
        
        return user
    
    def verify_user(self, username: str, password: str):
        user = self.get_user_by_username(username)
        if not user:
            return None
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        if user["password_hash"] == password_hash:
            return user
        return None
    
    def change_password(self, user_id: int, old_password: str, new_password: str):
        user = self.get_user_by_id(user_id)
        if not user:
            return {"error": "Пользователь не найден"}
        
        old_hash = hashlib.sha256(old_password.encode()).hexdigest()
        if user["password_hash"] != old_hash:
            return {"error": "Неверный старый пароль"}
        
        user["password_hash"] = hashlib.sha256(new_password.encode()).hexdigest()
        return {"success": True}
    
    # --- ПАРТИИ ---
    
    def add_game(self, user_id: int, result: str, difficulty: str = None, pgn: str = None):
        game = {
            "id": self.next_game_id,
            "user_id": user_id,
            "opponent_type": "bot",
            "difficulty": difficulty,
            "result": result,
            "pgn": pgn,
            "played_at": datetime.datetime.now().isoformat()
        }
        self.games.append(game)
        self.next_game_id += 1
        
        stats = self.get_user_stats(user_id)
        if stats:
            if result == "win":
                stats["total_wins"] += 1
                if difficulty == "easy":
                    stats["easy_wins"] += 1
                    stats["total_points"] += 2
                elif difficulty == "medium":
                    stats["medium_wins"] += 1
                    stats["total_points"] += 4
                elif difficulty == "hard":
                    stats["hard_wins"] += 1
                    stats["total_points"] += 6
            elif result == "draw":
                stats["draws"] += 1
            elif result == "loss":
                stats["losses"] += 1
        
        return game
    
    def get_user_games(self, user_id: int, limit: int = 50):
        user_games = []
        for g in self.games:
            if g["user_id"] == user_id:
                user_games.append(g)
        user_games.sort(key=lambda x: x["played_at"], reverse=True)
        return user_games[:limit]
    
    # --- ТАКТИЧЕСКИЕ ЗАДАЧИ ---
    
    def add_tactics_task(self, fen: str, correct_move: str, topic: str, difficulty: str):
        task = {
            "id": self.next_task_id,
            "fen": fen,
            "correct_move": correct_move,
            "topic": topic,
            "difficulty": difficulty,
            "rating": 1200
        }
        self.tactics_tasks.append(task)
        self.next_task_id += 1
        return task
    
    def get_task_by_id(self, task_id: int):
        for t in self.tactics_tasks:
            if t["id"] == task_id:
                return t
        return None
    
    def get_random_task(self, difficulty: str = None, topic: str = None):
        import random
        tasks = self.tactics_tasks
        
        if difficulty:
            tasks = [t for t in tasks if t["difficulty"] == difficulty]
        if topic:
            tasks = [t for t in tasks if t["topic"] == topic]
        
        if not tasks:
            return None
        return random.choice(tasks)
    
    def add_puzzle_attempt(self, user_id: int, task_id: int, user_move: str, is_correct: bool):
        attempt = {
            "id": self.next_attempt_id,
            "user_id": user_id,
            "task_id": task_id,
            "user_move": user_move,
            "is_correct": is_correct,
            "attempted_at": datetime.datetime.now().isoformat()
        }
        self.puzzle_attempts.append(attempt)
        self.next_attempt_id += 1
        return attempt


# ============================================================
# 3. JWT-АУТЕНТИФИКАЦИЯ
# ============================================================

def create_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload.get("sub"))
    except:
        return None


# ============================================================
# 4. СОЗДАНИЕ ПРИЛОЖЕНИЯ
# ============================================================

api = FastAPI(title="Шахматный клуб - API", version="1.0.0")

# CORS — разрешаем запросы с любых доменов
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

repo = Repository()


# ============================================================
# 5. API-ЭНДПОИНТЫ
# ============================================================

# --- 5.1. АУТЕНТИФИКАЦИЯ ---

@api.get("/api")
def api_root():
    return {"name": "Шахматный клуб API", "version": "1.0.0"}

@api.post("/api/register")
def register(req: dict):
    username = req.get("username")
    email = req.get("email")
    password = req.get("password")
    
    if not username or not email or not password:
        return {"error": "Заполните все поля"}
    
    result = repo.add_user(username, email, password)
    if "error" in result:
        return {"error": result["error"]}
    
    return {"success": True, "message": "Регистрация успешна", "user_id": result["user_id"]}

@api.post("/api/login")
def login(req: dict):
    username = req.get("username")
    password = req.get("password")
    
    user = repo.verify_user(username, password)
    if not user:
        return {"error": "Неверное имя пользователя или пароль"}
    
    token = create_token(user["id"])
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "rating": user["rating"],
            "avatar": user["avatar"],
            "bio": user["bio"],
            "created_at": user["created_at"]
        }
    }

# --- 5.2. ПОЛЬЗОВАТЕЛИ ---

@api.get("/api/profile")
def profile(token: str = None):
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    user = repo.get_user_by_id(user_id)
    if not user:
        return {"error": "Пользователь не найден"}
    
    stats = repo.get_user_stats(user_id)
    
    return {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "rating": user["rating"],
        "avatar": user["avatar"],
        "bio": user["bio"],
        "created_at": user["created_at"],
        "stats": stats
    }

@api.post("/api/profile/update")
def update_profile(req: dict):
    token = req.get("token")
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    username = req.get("username")
    bio = req.get("bio")
    avatar = req.get("avatar")
    
    result = repo.update_user(user_id, username, bio, avatar)
    if result and "error" in result:
        return {"error": result["error"]}
    
    return {"success": True, "message": "Профиль обновлён"}

@api.post("/api/change-password")
def change_password(req: dict):
    token = req.get("token")
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    old_password = req.get("old_password")
    new_password = req.get("new_password")
    
    result = repo.change_password(user_id, old_password, new_password)
    if "error" in result:
        return {"error": result["error"]}
    
    return {"success": True, "message": "Пароль изменён"}

# --- 5.3. ПАРТИИ ---

@api.post("/api/game/result")
def save_game_result(req: dict):
    token = req.get("token")
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    result = req.get("result")
    difficulty = req.get("difficulty")
    pgn = req.get("pgn")
    
    if result not in ["win", "loss", "draw"]:
        return {"error": "Неверный результат партии"}
    
    game = repo.add_game(user_id, result, difficulty, pgn)
    
    stats = repo.get_user_stats(user_id)
    user = repo.get_user_by_id(user_id)
    
    rating_change = 0
    if difficulty:
        bot_rating = 800 if difficulty == "easy" else 1400 if difficulty == "medium" else 2000
        expected = 1 / (1 + 10 ** ((bot_rating - user["rating"]) / 400))
        score = 1 if result == "win" else 0.5 if result == "draw" else 0
        rating_change = round(32 * (score - expected))
        user["rating"] += rating_change
    
    return {
        "success": True,
        "game_id": game["id"],
        "rating_change": rating_change,
        "new_rating": user["rating"],
        "stats": stats
    }

@api.get("/api/games")
def get_games(token: str = None, limit: int = 50):
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    games = repo.get_user_games(user_id, limit)
    return games

# --- 5.4. ТАКТИЧЕСКИЕ ЗАДАЧИ ---

@api.get("/api/puzzle")
def get_puzzle(difficulty: str = None, topic: str = None):
    task = repo.get_random_task(difficulty, topic)
    if not task:
        return {"error": "Задачи не найдены"}
    
    return {
        "id": task["id"],
        "fen": task["fen"],
        "correct_move": task["correct_move"],
        "topic": task["topic"],
        "difficulty": task["difficulty"],
        "rating": task["rating"]
    }

@api.post("/api/puzzle/check")
def check_puzzle(req: dict):
    token = req.get("token")
    user_id = decode_token(token)
    if not user_id:
        return {"error": "Не авторизован"}
    
    puzzle_id = req.get("puzzle_id")
    user_move = req.get("user_move")
    
    task = repo.get_task_by_id(puzzle_id)
    if not task:
        return {"error": "Задача не найдена"}
    
    is_correct = task["correct_move"] == user_move
    repo.add_puzzle_attempt(user_id, puzzle_id, user_move, is_correct)
    
    return {
        "correct": is_correct,
        "correct_move": task["correct_move"] if not is_correct else None
    }

# --- 5.5. ТАБЛИЦА ЛИДЕРОВ ---

@api.get("/api/leaderboard")
def leaderboard():
    result = []
    for user in repo.users:
        stats = repo.get_user_stats(user["id"])
        result.append({
            "username": user["username"],
            "rating": user["rating"],
            "total_wins": stats["total_wins"] if stats else 0,
            "easy_wins": stats["easy_wins"] if stats else 0,
            "medium_wins": stats["medium_wins"] if stats else 0,
            "hard_wins": stats["hard_wins"] if stats else 0,
            "total_points": stats["total_points"] if stats else 0
        })
    
    result.sort(key=lambda x: x["total_points"], reverse=True)
    for i, item in enumerate(result):
        item["rank"] = i + 1
    
    return result


# ============================================================
# 6. СТАТИЧЕСКИЕ ФАЙЛЫ (фронтенд)
# ============================================================

# Создаём папку static, если её нет
os.makedirs("static", exist_ok=True)

# Копируем HTML файлы в static (если их там нет)
html_files = [
    "index.html", "login.html", "register.html", "profile.html", 
    "game.html", "leaderboard.html",
    "page0.html", "page1.html", "page2.html", "page3.html", "page4.html",
    "page5.html", "page6.html", "page7.html", "page8.html", "page9.html",
    "page10.html", "page11.html", "page12.html", "page13.html", "page14.html",
    "page15.html", "page16.html", "page17.html", "page18.html"
]

for filename in html_files:
    src_path = filename
    dst_path = os.path.join("static", filename)
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        try:
            import shutil
            shutil.copy2(src_path, dst_path)
            print(f"✅ Скопирован {filename} в static/")
        except Exception as e:
            print(f"⚠️ Не удалось скопировать {filename}: {e}")

# Копируем JS и CSS файлы
static_files = ["style.css", "script.js", "auth.js", "translations.js"]
for filename in static_files:
    src_path = filename
    dst_path = os.path.join("static", filename)
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        try:
            import shutil
            shutil.copy2(src_path, dst_path)
            print(f"✅ Скопирован {filename} в static/")
        except Exception as e:
            print(f"⚠️ Не удалось скопировать {filename}: {e}")

# Создаём простые SVG если их нет
if not os.path.exists("static/favicon.svg"):
    with open("static/favicon.svg", "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">♟️</text></svg>')

if not os.path.exists("static/logo.svg"):
    with open("static/logo.svg", "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">♟️</text></svg>')

# Монтируем статику
api.mount("/static", StaticFiles(directory="static"), name="static")

# Добавляем маршрут для главной страницы
@api.get("/")
async def serve_index():
    return FileResponse("static/index.html")

# Добавляем маршрут для всех HTML страниц
@api.get("/{filename:path}")
async def serve_static(filename: str):
    # Если запрос начинается с api, пропускаем
    if filename.startswith("api/"):
        return None
    
    # Проверяем, есть ли файл в static
    file_path = os.path.join("static", filename)
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
    
    # Если файл не найден, возвращаем index.html
    return FileResponse("static/index.html")


# ============================================================
# 7. ЗАПУСК
# ============================================================

if __name__ == "__main__":
    print("♟️ Шахматный клуб запускается...")
    print("📍 http://127.0.0.1:8000")
    print("📡 API: http://127.0.0.1:8000/api")
    uvicorn.run(api, host="127.0.0.1", port=8000)