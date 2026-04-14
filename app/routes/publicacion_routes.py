from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.publicacion import Publicacion
from app import db

bp = Blueprint('publicacion', __name__, url_prefix='/Publicacion')

@bp.route('/')
@login_required
def index():
    data = Publicacion.query.all()
    return render_template('publicaciones/index.html', data=data)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        titulo = request.form['titulo']
        contenido = request.form['contenido']
        new_pub = Publicacion(titulo=titulo, contenido=contenido, usuario_id=current_user.idUser)
        db.session.add(new_pub)
        db.session.commit()
        
        flash('Publicación creada con éxito.', 'success')
        return redirect(url_for('publicacion.index'))
    return render_template('publicaciones/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    pub = Publicacion.query.get_or_404(id)
    
    # Solo el creador o un admin pueden editar
    if pub.usuario_id != current_user.idUser and current_user.rol != 'admin':
        flash('No tienes permisos para editar esta publicación.', 'danger')
        return redirect(url_for('publicacion.index'))

    if request.method == 'POST':
        pub.titulo = request.form['titulo']
        pub.contenido = request.form['contenido']
        db.session.commit()
        flash('Publicación actualizada con éxito.', 'success')
        return redirect(url_for('publicacion.index'))

    return render_template('publicaciones/edit.html', pub=pub)

@bp.route('/detail/<int:id>')
@login_required
def detail(id):
    pub = Publicacion.query.get_or_404(id)
    return render_template('publicaciones/detail.html', pub=pub)

@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    pub = Publicacion.query.get_or_404(id)
    
    # Solo el creador o un admin pueden eliminar
    if pub.usuario_id != current_user.idUser and current_user.rol != 'admin':
        flash('No tienes permisos para eliminar esta publicación.', 'danger')
        return redirect(url_for('publicacion.index'))

    db.session.delete(pub)
    db.session.commit()
    flash('Publicación eliminada correctamente.', 'warning')
    return redirect(url_for('publicacion.index'))
