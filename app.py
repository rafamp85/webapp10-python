import dotenv
import os
from flask import Flask, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, current_user, logout_user, login_required
from google import genai
from google.genai import types
import json
from database import db
from models import Task, User
from random import choice

dotenv.load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
db.init_app(app)

with app.app_context():
    db.create_all()

login_manager = LoginManager(app)
login_manager.login_message = None
login_manager.login_view = 'login'

client = genai.Client()

@login_manager.user_loader
def load_user(id):
    return db.session.get( User, id )

app.secret_key = os.getenv('FLASK_SECRET_KEY')

# My example list
# Tarea Escuela
# Estudiar Python
# Asear la casa
# Rutina Ejercicio
# Clases de baile'

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = db.session.scalar(
            db.select(User).where(User.username == username)
        )

        if not user or not check_password_hash(user.password, password):
            flash('Usuario no valido')
            return redirect(url_for('login'))
        login_user(user)
        return redirect(url_for('tasks'))

    return render_template('login.html')

@app.route('/tasks', methods=['GET'])
@login_required
def tasks():
    # consult = db.select(Task)
    # tasks = db.session.execute(consult).scalars().all()
    # tasks = db.session.scalars(db.select(Task)).all()
    tasks = db.session.execute(db.select(Task).where(Task.user_id == current_user.id)).scalars().all()
    return render_template('tasks.html', tasks=tasks)

@app.route('/toggle_task/<int:id>', methods=['POST'])
@login_required
def toggle_task(id):
    task = db.get_or_404(Task, id)
    task.completed = not task.completed
    db.session.commit()
    if task.completed:
        flash(f'Tarea {task.task} completada correctamente')
    else:
        flash(f'Tarea {task.task} sin completar')
    return redirect( url_for('tasks') )

@app.route('/remove_task/<int:id>', methods=['POST'])
@login_required
def remove_task(id):
    task = db.get_or_404(Task, id)
    db.session.delete(task)
    db.session.commit()
    flash(f'Tarea {task.task} eliminada correctamente')
    return redirect( url_for('tasks') )

@app.route('/add_task', methods=['POST'])
@login_required
def add_task():
    mode = request.form.get('mode')
    task = request.values.get('task')
    user = current_user

    if mode == 'agent':
        prompt = f"""You are an assistant specialized in task management.
                    Generate a practical list of tasks based on the
                    following user request:'
                    {task}
                    Requirements:
                    - Generate between 3 and 15 tasks.
                    - Each task must be short and actionable.
                    - Avoid duplicate tasks.
                    - Use the same language as the user.
                    - Return a JSON array of strings.
                    
                    Example:
                    [
                        "Clean the kitchen",
                        "Vacuum the living room",
                        "Organize the bedroom"
                    ]
                """

        response = client.models.generate_content (
            model='gemini-3.5-flash-lite',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=list[str]
            )
        )

        if not response.text:
            flash('No results found by Gemini')
            return redirect(url_for('tasks'))

        print(response.text)
        tasks = json.loads( response.text )
        for task in tasks:
            task = Task(
                task=task,
                user_id=user.id
            )
            db.session.add(task)
    else:
        task = Task(
            task=task,
            user_id=user.id
        )
        db.session.add(task)

    db.session.commit()
    return redirect(url_for('tasks'))

@app.route('/user')
def user():
    return render_template('users.html')

@app.route('/add_user', methods=['POST'])
def add_user():
    username = request.values.get('username')
    email = request.values.get('email')

    existing_user = db.session.scalar( db.select(User).where(User.username == username) )
    if existing_user:
        flash(f'Usuario {username} ya existe')
        return redirect(url_for('user'))

    existing_email = db.session.scalar(db.select(User).where(User.email == email))
    if existing_email:
        flash(f'Usuario {email} ya existe')
        return redirect(url_for('user'))

    password = request.values.get('password')
    password_hash = generate_password_hash(password)
    user = User(
        username=request.values.get('username'),
        email=request.values.get('email'),
        password=password_hash
    )
    db.session.add(user)
    db.session.commit()
    flash(f'Usuario {user.username} creado correctamente')
    return redirect(url_for('tasks'))

@app.route('/greetings')
def greetings():
    messages = [
        'Saludos a todos',
        'Greetings to everyone',
        'Saudações a todos',
        'Bonjour à tous',
        '大家好'
    ]

    message = choice( messages )

    return render_template('principal.html', message=message)

@app.route('/about/')
def about():
    age = 47
    name = "Rafael"
    return render_template( 'about.html', age=age, name=name )

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)