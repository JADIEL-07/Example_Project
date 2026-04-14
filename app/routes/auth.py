from flask import Blueprint, render_template, redirect, url_for, request, flash, make_response
from flask_login import login_user, logout_user, login_required, current_user
from app.models.users import User
from app import db

bp = Blueprint('auth', __name__)

@bp.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nameUser = request.form['nameUser']
        passwordUser = request.form['passwordUser']
        
        user = User.query.filter_by(nameUser=nameUser).first()
        if user and user.check_password(passwordUser):
            login_user(user)
            flash("¡Inicio de sesión exitoso!", "success")
            return redirect(url_for('publicacion.index'))
        
        flash('Nombre de usuario o contraseña mal escritos. Por favor, intenta de nuevo.', 'danger')
        return redirect(url_for('auth.login'))
    
    if current_user.is_authenticated:
        return redirect(url_for('publicacion.index'))
    
    response = make_response(render_template("login.html"))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@bp.route('/dashboard')
@login_required
def dashboard():    
    return f'¡Bienvenido, {current_user.nameUser}! Este es tu panel de control.'

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'info')
    return redirect(url_for('auth.login'))


@bp.route('/pruebajs')
def pruebajs():
    example_data = {
        'title': 'Bienvenido a Flet',
        'message': 'Este es un mensaje desde Flask.'
    }
    import json
    return json.dumps(example_data)
