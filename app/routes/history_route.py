from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.historial import Historial
from app import db

bp = Blueprint('history', __name__, url_prefix='/History')

@bp.route('/')
@login_required
def index():
    if current_user.rol != 'admin':
        flash('No tienes permisos para acceder al historial.', 'danger')
        return redirect(url_for('publicacion.index'))

    # Obtenemos todo el historial, ordenado por el más reciente
    logs = Historial.query.order_by(Historial.timestamp.desc()).all()
    return render_template('history/index.html', logs=logs)
