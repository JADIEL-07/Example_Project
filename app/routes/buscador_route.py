from flask import Blueprint, render_template, request
from flask_login import login_required
from app.models.publicacion import Publicacion

bp = Blueprint('buscador', __name__, url_prefix='/Buscador')

@bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    query = request.args.get('q', '')
    if not query:
        return render_template('buscador_resultados.html', query='', results={})

    # Buscar en Publicaciones
    publicaciones = Publicacion.query.filter(
        (Publicacion.titulo.ilike(f'%{query}%')) | 
        (Publicacion.contenido.ilike(f'%{query}%'))
    ).all()

    results = {
        'publicaciones': publicaciones
    }

    return render_template('buscador_resultados.html', query=query, results=results)
