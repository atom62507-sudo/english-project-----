from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Создание таблиц
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  language_pair TEXT DEFAULT 'en-ru',
                  points INTEGER DEFAULT 0,
                  level INTEGER DEFAULT 1,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS exercises
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  type TEXT NOT NULL,
                  question TEXT NOT NULL,
                  answer TEXT NOT NULL,
                  options TEXT,
                  language_pair TEXT DEFAULT 'en-ru',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS user_progress
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  exercise_id INTEGER NOT NULL,
                  is_correct BOOLEAN NOT NULL,
                  points_earned INTEGER DEFAULT 0,
                  attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users (id),
                  FOREIGN KEY (exercise_id) REFERENCES exercises (id))''')
    
    # Проверяем, существуют ли нужные столбцы в таблицах, и добавляем их при необходимости
    try:
        c.execute("ALTER TABLE users ADD COLUMN language_pair TEXT DEFAULT 'en-ru'")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE users ADD COLUMN points INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE users ADD COLUMN level INTEGER DEFAULT 1")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE exercises ADD COLUMN language_pair TEXT DEFAULT 'en-ru'")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE exercises ADD COLUMN options TEXT")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    try:
        c.execute("ALTER TABLE exercises ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    except sqlite3.OperationalError:
        pass  # Столбец уже существует
    
    # Добавление примеров упражнений для en-ru
    c.execute("SELECT COUNT(*) FROM exercises WHERE language_pair = 'en-ru'")
    if c.fetchone()[0] == 0:
        exercises_en_ru = [
            # Существующие упражнения
            ('translate', 'Переведите: "Hello"', 'Привет', None, 'en-ru'),
            ('translate', 'Переведите: "Goodbye"', 'До свидания', None, 'en-ru'),
            ('translate', 'Переведите: "Thank you"', 'Спасибо', None, 'en-ru'),
            ('translate', 'Переведите: "Please"', 'Пожалуйста', None, 'en-ru'),
            ('translate', 'Переведите: "Yes"', 'Да', None, 'en-ru'),
            ('translate', 'Переведите: "No"', 'Нет', None, 'en-ru'),
            ('translate', 'Переведите: "Good morning"', 'Доброе утро', None, 'en-ru'),
            ('translate', 'Переведите: "Good evening"', 'Добрый вечер', None, 'en-ru'),
            ('translate', 'Переведите: "How are you?"', 'Как дела?', None, 'en-ru'),
            ('translate', 'Переведите: "What is your name?"', 'Как вас зовут?', None, 'en-ru'),
            ('translate', 'Переведите: "I love you"', 'Я люблю тебя', None, 'en-ru'),
            ('translate', 'Переведите: "Where is the bathroom?"', 'Где туалет?', None, 'en-ru'),
            ('translate', 'Переведите: "How much does it cost?"', 'Сколько это стоит?', None, 'en-ru'),
            ('translate', 'Переведите: "I do not understand"', 'Я не понимаю', None, 'en-ru'),
            ('translate', 'Переведите: "Can you help me?"', 'Вы можете мне помочь?', None, 'en-ru'),
            ('translate', 'Переведите: "Water"', 'Вода', None, 'en-ru'),
            ('translate', 'Переведите: "Food"', 'Еда', None, 'en-ru'),
            ('translate', 'Переведите: "House"', 'Дом', None, 'en-ru'),
            ('translate', 'Переведите: "Car"', 'Машина', None, 'en-ru'),
            ('translate', 'Переведите: "Book"', 'Книга', None, 'en-ru'),
            ('translate', 'Переведите: "Computer"', 'Компьютер', None, 'en-ru'),
            ('translate', 'Переведите: "Phone"', 'Телефон', None, 'en-ru'),
            ('translate', 'Переведите: "Friend"', 'Друг', None, 'en-ru'),
            ('translate', 'Переведите: "Family"', 'Семья', None, 'en-ru'),
            ('translate', 'Переведите: "Work"', 'Работа', None, 'en-ru'),
            ('translate', 'Переведите: "Time"', 'Время', None, 'en-ru'),
            ('translate', 'Переведите: "Money"', 'Деньги', None, 'en-ru'),
            ('translate', 'Переведите: "School"', 'Школа', None, 'en-ru'),
            ('translate', 'Переведите: "City"', 'Город', None, 'en-ru'),
            ('translate', 'Переведите: "Country"', 'Страна', None, 'en-ru'),
            ('translate', 'Переведите: "Music"', 'Музыка', None, 'en-ru'),
            ('translate', 'Переведите: "Movie"', 'Фильм', None, 'en-ru'),
            ('translate', 'Переведите: "Game"', 'Игра', None, 'en-ru'),
            ('translate', 'Переведите: "Sport"', 'Спорт', None, 'en-ru'),
            ('translate', 'Переведите: "Weather"', 'Погода', None, 'en-ru'),
            ('translate', 'Переведите: "Sun"', 'Солнце', None, 'en-ru'),
            ('translate', 'Переведите: "Moon"', 'Луна', None, 'en-ru'),
            ('translate', 'Переведите: "Star"', 'Звезда', None, 'en-ru'),
            ('translate', 'Переведите: "Ocean"', 'Океан', None, 'en-ru'),
            ('translate', 'Переведите: "Mountain"', 'Гора', None, 'en-ru'),
            ('translate', 'Переведите: "River"', 'Река', None, 'en-ru'),
            
            # Упражнения на выбор
            ('choice', 'Выберите перевод слова "Cat"', 'Кошка', 'Кошка,Собака,Мышь,Птица', 'en-ru'),
            ('choice', 'Выберите перевод слова "Dog"', 'Собака', 'Кошка,Собака,Мышь,Птица', 'en-ru'),
            ('choice', 'Выберите перевод слова "Bird"', 'Птица', 'Кошка,Собака,Мышь,Птица', 'en-ru'),
            ('choice', 'Выберите перевод слова "Fish"', 'Рыба', 'Кошка,Собака,Мышь,Птица', 'en-ru'),
            ('choice', 'Выберите перевод слова "House"', 'Дом', 'Дом,Машина,Дерево,Цветок', 'en-ru'),
            ('choice', 'Выберите перевод слова "Car"', 'Машина', 'Дом,Машина,Дерево,Цветок', 'en-ru'),
            ('choice', 'Выберите перевод слова "Tree"', 'Дерево', 'Дом,Машина,Дерево,Цветок', 'en-ru'),
            ('choice', 'Выберите перевод слова "Flower"', 'Цветок', 'Дом,Машина,Дерево,Цветок', 'en-ru'),
            ('choice', 'Выберите перевод слова "Book"', 'Книга', 'Книга,Ручка,Стол,Стул', 'en-ru'),
            ('choice', 'Выберите перевод слова "Pen"', 'Ручка', 'Книга,Ручка,Стол,Стул', 'en-ru'),
            ('choice', 'Выберите перевод слова "Table"', 'Стол', 'Книга,Ручка,Стол,Стул', 'en-ru'),
            ('choice', 'Выберите перевод слова "Chair"', 'Стул', 'Книга,Ручка,Стол,Стул', 'en-ru'),
            ('choice', 'Выберите перевод слова "Computer"', 'Компьютер', 'Компьютер,Телефон,Телевизор,Радио', 'en-ru'),
            ('choice', 'Выберите перевод слова "Phone"', 'Телефон', 'Компьютер,Телефон,Телевизор,Радио', 'en-ru'),
            ('choice', 'Выберите перевод слова "Television"', 'Телевизор', 'Компьютер,Телефон,Телевизор,Радио', 'en-ru'),
            ('choice', 'Выберите перевод слова "Radio"', 'Радио', 'Компьютер,Телефон,Телевизор,Радио', 'en-ru'),
            ('choice', 'Выберите перевод слова "Music"', 'Музыка', 'Музыка,Фильм,Книга,Игра', 'en-ru'),
            ('choice', 'Выберите перевод слова "Movie"', 'Фильм', 'Музыка,Фильм,Книга,Игра', 'en-ru'),
            ('choice', 'Выберите перевод слова "Game"', 'Игра', 'Музыка,Фильм,Книга,Игра', 'en-ru'),
            ('choice', 'Выберите перевод слова "Sport"', 'Спорт', 'Музыка,Фильм,Книга,Игра', 'en-ru'),
            
            # Упражнения на заполнение пропусков
            ('fill', 'Заполните пропуск: "How ___ you?"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "What ___ your name?"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "I ___ happy"', 'am', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "We ___ students"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "She ___ a teacher"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "They ___ friends"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "It ___ beautiful"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "You ___ smart"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "He ___ tall"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "I ___ learning English"', 'am', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "The sky ___ blue"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "We ___ learning new words"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "This ___ a book"', 'is', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "These ___ books"', 'are', None, 'en-ru'),
            ('fill', 'Заполните пропуск: "My favorite color ___ green"', 'is', None, 'en-ru'),
        ]
        
        c.executemany("INSERT INTO exercises (type, question, answer, options, language_pair) VALUES (?, ?, ?, ?, ?)", exercises_en_ru)
    
    # Добавление примеров упражнений для ru-en
    c.execute("SELECT COUNT(*) FROM exercises WHERE language_pair = 'ru-en'")
    if c.fetchone()[0] == 0:
        exercises_ru_en = [
            # Существующие упражнения
            ('translate', 'Translate: "Привет"', 'Hello', None, 'ru-en'),
            ('translate', 'Translate: "До свидания"', 'Goodbye', None, 'ru-en'),
            ('translate', 'Translate: "Спасибо"', 'Thank you', None, 'ru-en'),
            ('translate', 'Translate: "Пожалуйста"', 'Please', None, 'ru-en'),
            ('translate', 'Translate: "Да"', 'Yes', None, 'ru-en'),
            ('translate', 'Translate: "Нет"', 'No', None, 'ru-en'),
            ('translate', 'Translate: "Доброе утро"', 'Good morning', None, 'ru-en'),
            ('translate', 'Translate: "Добрый вечер"', 'Good evening', None, 'ru-en'),
            ('translate', 'Translate: "Как дела?"', 'How are you?', None, 'ru-en'),
            ('translate', 'Translate: "Как вас зовут?"', 'What is your name?', None, 'ru-en'),
            ('translate', 'Translate: "Я люблю тебя"', 'I love you', None, 'ru-en'),
            ('translate', 'Translate: "Где туалет?"', 'Where is the bathroom?', None, 'ru-en'),
            ('translate', 'Translate: "Сколько это стоит?"', 'How much does it cost?', None, 'ru-en'),
            ('translate', 'Translate: "Я не понимаю"', 'I do not understand', None, 'ru-en'),
            ('translate', 'Translate: "Вы можете мне помочь?"', 'Can you help me?', None, 'ru-en'),
            ('translate', 'Translate: "Вода"', 'Water', None, 'ru-en'),
            ('translate', 'Translate: "Еда"', 'Food', None, 'ru-en'),
            ('translate', 'Translate: "Дом"', 'House', None, 'ru-en'),
            ('translate', 'Translate: "Машина"', 'Car', None, 'ru-en'),
            ('translate', 'Translate: "Книга"', 'Book', None, 'ru-en'),
            ('translate', 'Translate: "Компьютер"', 'Computer', None, 'ru-en'),
            ('translate', 'Translate: "Телефон"', 'Phone', None, 'ru-en'),
            ('translate', 'Translate: "Друг"', 'Friend', None, 'ru-en'),
            ('translate', 'Translate: "Семья"', 'Family', None, 'ru-en'),
            ('translate', 'Translate: "Работа"', 'Work', None, 'ru-en'),
            ('translate', 'Translate: "Время"', 'Time', None, 'ru-en'),
            ('translate', 'Translate: "Деньги"', 'Money', None, 'ru-en'),
            ('translate', 'Translate: "Школа"', 'School', None, 'ru-en'),
            ('translate', 'Translate: "Город"', 'City', None, 'ru-en'),
            ('translate', 'Translate: "Страна"', 'Country', None, 'ru-en'),
            ('translate', 'Translate: "Музыка"', 'Music', None, 'ru-en'),
            ('translate', 'Translate: "Фильм"', 'Movie', None, 'ru-en'),
            ('translate', 'Translate: "Игра"', 'Game', None, 'ru-en'),
            ('translate', 'Translate: "Спорт"', 'Sport', None, 'ru-en'),
            ('translate', 'Translate: "Погода"', 'Weather', None, 'ru-en'),
            ('translate', 'Translate: "Солнце"', 'Sun', None, 'ru-en'),
            ('translate', 'Translate: "Луна"', 'Moon', None, 'ru-en'),
            ('translate', 'Translate: "Звезда"', 'Star', None, 'ru-en'),
            ('translate', 'Translate: "Океан"', 'Ocean', None, 'ru-en'),
            ('translate', 'Translate: "Гора"', 'Mountain', None, 'ru-en'),
            ('translate', 'Translate: "Река"', 'River', None, 'ru-en'),
            
            # Упражнения на выбор
            ('choice', 'Choose the translation of "Кошка"', 'Cat', 'Cat,Dog,Mouse,Bird', 'ru-en'),
            ('choice', 'Choose the translation of "Собака"', 'Dog', 'Cat,Dog,Mouse,Bird', 'ru-en'),
            ('choice', 'Choose the translation of "Птица"', 'Bird', 'Cat,Dog,Mouse,Bird', 'ru-en'),
            ('choice', 'Choose the translation of "Рыба"', 'Fish', 'Cat,Dog,Mouse,Bird', 'ru-en'),
            ('choice', 'Choose the translation of "Дом"', 'House', 'House,Car,Tree,Flower', 'ru-en'),
            ('choice', 'Choose the translation of "Машина"', 'Car', 'House,Car,Tree,Flower', 'ru-en'),
            ('choice', 'Choose the translation of "Дерево"', 'Tree', 'House,Car,Tree,Flower', 'ru-en'),
            ('choice', 'Choose the translation of "Цветок"', 'Flower', 'House,Car,Tree,Flower', 'ru-en'),
            ('choice', 'Choose the translation of "Книга"', 'Book', 'Book,Pen,Table,Chair', 'ru-en'),
            ('choice', 'Choose the translation of "Ручка"', 'Pen', 'Book,Pen,Table,Chair', 'ru-en'),
            ('choice', 'Choose the translation of "Стол"', 'Table', 'Book,Pen,Table,Chair', 'ru-en'),
            ('choice', 'Choose the translation of "Стул"', 'Chair', 'Book,Pen,Table,Chair', 'ru-en'),
            ('choice', 'Choose the translation of "Компьютер"', 'Computer', 'Computer,Phone,Television,Radio', 'ru-en'),
            ('choice', 'Choose the translation of "Телефон"', 'Phone', 'Computer,Phone,Television,Radio', 'ru-en'),
            ('choice', 'Choose the translation of "Телевизор"', 'Television', 'Computer,Phone,Television,Radio', 'ru-en'),
            ('choice', 'Choose the translation of "Радио"', 'Radio', 'Computer,Phone,Television,Radio', 'ru-en'),
            ('choice', 'Choose the translation of "Музыка"', 'Music', 'Music,Movie,Book,Game', 'ru-en'),
            ('choice', 'Choose the translation of "Фильм"', 'Movie', 'Music,Movie,Book,Game', 'ru-en'),
            ('choice', 'Choose the translation of "Игра"', 'Game', 'Music,Movie,Book,Game', 'ru-en'),
            ('choice', 'Choose the translation of "Спорт"', 'Sport', 'Music,Movie,Book,Game', 'ru-en'),
            
            # Упражнения на заполнение пропусков
            ('fill', 'Fill in the blank: "How ___ you?"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "What ___ your name?"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "I ___ happy"', 'am', None, 'ru-en'),
            ('fill', 'Fill in the blank: "We ___ students"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "She ___ a teacher"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "They ___ friends"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "It ___ beautiful"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "You ___ smart"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "He ___ tall"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "I ___ learning English"', 'am', None, 'ru-en'),
            ('fill', 'Fill in the blank: "The sky ___ blue"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "We ___ learning new words"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "This ___ a book"', 'is', None, 'ru-en'),
            ('fill', 'Fill in the blank: "These ___ books"', 'are', None, 'ru-en'),
            ('fill', 'Fill in the blank: "My favorite color ___ green"', 'is', None, 'ru-en'),
        ]
        
        c.executemany("INSERT INTO exercises (type, question, answer, options, language_pair) VALUES (?, ?, ?, ?, ?)", exercises_ru_en)
    
    conn.commit()
    conn.close()

# Главная страница
@app.route('/')
def index():
    return render_template('index.html')

# Игровой режим - викторина
@app.route('/game')
def game():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Получаем 5 случайных упражнений для игры
    c.execute("""SELECT id, type, question, options, answer
                 FROM exercises
                 WHERE language_pair = ?
                 ORDER BY RANDOM() LIMIT 5""", (session.get('language_pair'),))
    game_exercises = c.fetchall()
    conn.close()
    
    return render_template('game.html', exercises=game_exercises)

# Проверка ответа в игровом режиме
@app.route('/check_game_answer', methods=['POST'])
def check_game_answer():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    results = []
    total_points = 0
    
    # Получаем все ответы из формы
    form_data = request.form.to_dict()
    
    # Извлекаем пары exercise_id и ответы
    exercise_answers = {}
    for key, value in form_data.items():
        if key.startswith('exercise_id_'):
            exercise_id = value
            answer_key = 'answer_' + exercise_id
            if answer_key in form_data:
                exercise_answers[exercise_id] = form_data[answer_key]
    
    # Проверяем каждый ответ
    for exercise_id, user_answer in exercise_answers.items():
        # Получение правильного ответа
        c.execute("SELECT answer, language_pair, question FROM exercises WHERE id = ?", (exercise_id,))
        exercise = c.fetchone()
        
        if exercise:
            correct_answer = exercise[0].strip().lower()
            user_answer_lower = user_answer.strip().lower()
            is_correct = user_answer_lower == correct_answer
            question = exercise[2]
            
            # Начисление очков
            points_earned = 20 if is_correct else 0
            total_points += points_earned
            
            results.append({
                'exercise_id': exercise_id,
                'is_correct': is_correct,
                'correct_answer': exercise[0],
                'user_answer': user_answer,
                'question': question
            })
            
            # Сохранение результата
            c.execute("INSERT INTO user_progress (user_id, exercise_id, is_correct, points_earned) VALUES (?, ?, ?, ?)",
                      (session['user_id'], exercise_id, is_correct, points_earned))
    
    # Обновление очков и уровня пользователя
    if total_points > 0:
        c.execute("UPDATE users SET points = points + ? WHERE id = ?", (total_points, session['user_id']))
        
        # Проверка на повышение уровня
        c.execute("SELECT points FROM users WHERE id = ?", (session['user_id'],))
        current_points = c.fetchone()[0]
        new_level = current_points // 100 + 1
        c.execute("UPDATE users SET level = ? WHERE id = ?", (new_level, session['user_id']))
    
    conn.commit()
    conn.close()
    
    return render_template('game_result.html',
                          results=results,
                          total_points=total_points,
                          next_url=url_for('game'))

# Страница регистрации
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        language_pair = request.form.get('language_pair', 'en-ru')
        
        conn = sqlite3.connect('language_learning.db')
        c = conn.cursor()
        
        try:
            c.execute("INSERT INTO users (username, password, language_pair) VALUES (?, ?, ?)", (username, password, language_pair))
            conn.commit()
            session['user_id'] = c.lastrowid
            session['username'] = username
            session['language_pair'] = language_pair
            return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:
            return render_template('register.html', error='Пользователь с таким именем уже существует')
        finally:
            conn.close()
    
    return render_template('register.html')

# Страница входа
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('language_learning.db')
        c = conn.cursor()
        c.execute("SELECT id, username, language_pair FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['language_pair'] = user[2]
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Неверное имя пользователя или пароль')
    
    return render_template('login.html')

# Панель управления
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Получение информации о пользователе
    c.execute("SELECT language_pair, points, level FROM users WHERE id = ?", (session['user_id'],))
    user_info = c.fetchone()
    if user_info:
        session['language_pair'] = user_info[0]
        user_points = user_info[1]
        user_level = user_info[2]
    else:
        user_points = 0
        user_level = 1
    
    # Получение статистики пользователя
    c.execute("""SELECT
                 COUNT(*) as total,
                 SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
                 FROM user_progress WHERE user_id = ?""", (session['user_id'],))
    stats = c.fetchone()
    
    # Получение последних 10 результатов
    c.execute("""SELECT up.is_correct, up.attempted_at, e.question
                 FROM user_progress up
                 JOIN exercises e ON up.exercise_id = e.id
                 WHERE up.user_id = ?
                 ORDER BY up.attempted_at DESC
                 LIMIT 10""", (session['user_id'],))
    recent_activity = c.fetchall()
    
    # Получение прогресса по типам упражнений
    c.execute("""SELECT e.type,
                 COUNT(*) as total,
                 SUM(CASE WHEN up.is_correct = 1 THEN 1 ELSE 0 END) as correct
                 FROM user_progress up
                 JOIN exercises e ON up.exercise_id = e.id
                 WHERE up.user_id = ? AND e.language_pair = ?
                 GROUP BY e.type""", (session['user_id'], session.get('language_pair')))
    exercise_stats = c.fetchall()
    
    conn.close()
    
    return render_template('dashboard.html',
                         username=session['username'],
                         language_pair=session.get('language_pair'),
                         points=user_points,
                         level=user_level,
                         total=stats[0] or 0,
                         correct=stats[1] or 0,
                         recent_activity=recent_activity,
                         exercise_stats=exercise_stats)

# Страница упражнений
@app.route('/exercises')
def exercises():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    c.execute("SELECT id, type, question, options FROM exercises WHERE language_pair = ? ORDER BY RANDOM() LIMIT 15", (session.get('language_pair'),))
    exercises = c.fetchall()
    conn.close()
    
    # Получаем уже выполненные упражнения пользователя
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    c.execute("""SELECT exercise_id FROM user_progress
                 WHERE user_id = ? AND is_correct = 1""", (session['user_id'],))
    completed_exercises = [row[0] for row in c.fetchall()]
    conn.close()
    
    # Фильтруем упражнения, которые пользователь уже выполнил правильно
    new_exercises = [ex for ex in exercises if ex[0] not in completed_exercises]
    
    # Если все упражнения выполнены, сбрасываем фильтр
    if not new_exercises:
        new_exercises = exercises[:5]  # Берем первые 5 упражнений
    
    return render_template('exercises.html', exercises=new_exercises)

# Новый тип упражнения - сопоставление пар
@app.route('/matching')
def matching():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Получаем 5 пар слов для сопоставления
    c.execute("""SELECT question, answer FROM exercises
                 WHERE language_pair = ? AND type = 'translate'
                 ORDER BY RANDOM() LIMIT 5""", (session.get('language_pair'),))
    word_pairs = c.fetchall()
    conn.close()
    
    # Создаем перемешанные пары для упражнения
    import random
    questions = [pair[0].replace('Переведите: "', '').replace('"', '').replace('Translate: "', '') for pair in word_pairs]
    answers = [pair[1] for pair in word_pairs]
    
    # Перемешиваем ответы
    shuffled_answers = answers.copy()
    random.shuffle(shuffled_answers)
    
    # Создаем пары для отображения
    pairs = list(zip(questions, answers))
    
    return render_template('matching.html',
                          pairs=pairs,
                          shuffled_answers=shuffled_answers)

# Проверка сопоставления
@app.route('/check_matching', methods=['POST'])
def check_matching():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Получаем ответы пользователя
    user_answers = {}
    correct_answers = {}
    points_earned = 0
    correct_count = 0
    total_count = 0  # Добавляем счетчик общего количества пар
    
    # Извлекаем ответы из формы
    for key, value in request.form.items():
        if key.startswith('pair_'):
            pair_index = key.split('_')[1]
            user_answers[pair_index] = value
        elif key.startswith('correct_'):
            pair_index = key.split('_')[1]
            correct_answers[pair_index] = value
    
    # Проверяем правильность ответов
    results = []
    for pair_index, user_answer in user_answers.items():
        correct_answer = correct_answers.get(pair_index)
        is_correct = user_answer == correct_answer
        results.append({
            'question': request.form.get(f'question_{pair_index}'),
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct
        })
        
        total_count += 1  # Увеличиваем счетчик общего количества
        if is_correct:
            points_earned += 15
            correct_count += 1
    
    # Сохраняем результаты в базу данных
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Создаем специальное упражнение для сопоставления
    c.execute("INSERT INTO exercises (type, question, answer, language_pair) VALUES (?, ?, ?, ?)",
              ('matching', 'Сопоставление слов', 'Сопоставление слов', session.get('language_pair')))
    exercise_id = c.lastrowid
    
    # Сохраняем результат как выполнение упражнения
    c.execute("INSERT INTO user_progress (user_id, exercise_id, is_correct, points_earned) VALUES (?, ?, ?, ?)",
              (session['user_id'], exercise_id, correct_count == total_count, points_earned))
    
    # Обновляем очки пользователя
    if points_earned > 0:
        c.execute("UPDATE users SET points = points + ? WHERE id = ?", (points_earned, session['user_id']))
        
        # Проверка на повышение уровня
        c.execute("SELECT points FROM users WHERE id = ?", (session['user_id'],))
        current_points = c.fetchone()[0]
        new_level = current_points // 100 + 1
        c.execute("UPDATE users SET level = ? WHERE id = ?", (new_level, session['user_id']))
    
    conn.commit()
    conn.close()
    
    return render_template('matching_result.html',
                          results=results,
                          points_earned=points_earned,
                          next_url=url_for('matching'))

# Переключение языковой пары
@app.route('/switch_language', methods=['POST'])
def switch_language():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    new_language_pair = request.form['language_pair']
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    c.execute("UPDATE users SET language_pair = ? WHERE id = ?", (new_language_pair, session['user_id']))
    conn.commit()
    conn.close()
    
    session['language_pair'] = new_language_pair
    
    return redirect(url_for('dashboard'))

# Проверка ответа
@app.route('/check_answer', methods=['POST'])
def check_answer():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    exercise_id = request.form['exercise_id']
    user_answer = request.form['answer'].strip().lower()
    
    conn = sqlite3.connect('language_learning.db')
    c = conn.cursor()
    
    # Получение правильного ответа и языковой пары
    c.execute("SELECT answer, type, language_pair FROM exercises WHERE id = ?", (exercise_id,))
    exercise = c.fetchone()
    
    if exercise:
        correct_answer = exercise[0].strip().lower()
        is_correct = user_answer == correct_answer
        language_pair = exercise[2]
        
        # Начисление очков
        points_earned = 10 if is_correct else 0
        
        # Сохранение результата
        c.execute("INSERT INTO user_progress (user_id, exercise_id, is_correct, points_earned) VALUES (?, ?, ?, ?)",
                  (session['user_id'], exercise_id, is_correct, points_earned))
        
        # Обновление очков и уровня пользователя
        if is_correct:
            c.execute("UPDATE users SET points = points + ? WHERE id = ?", (points_earned, session['user_id']))
            
            # Проверка на повышение уровня (каждые 100 очков)
            c.execute("SELECT points FROM users WHERE id = ?", (session['user_id'],))
            current_points = c.fetchone()[0]
            new_level = current_points // 100 + 1
            
            c.execute("UPDATE users SET level = ? WHERE id = ?", (new_level, session['user_id']))
        
        conn.commit()
         
        return render_template('result.html',
                              is_correct=is_correct,
                              correct_answer=exercise[0],
                              points_earned=points_earned,
                              next_url=url_for('exercises'))
    else:
        conn.close()
        return redirect(url_for('exercises'))

# Выход
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)