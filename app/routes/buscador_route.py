from flask import Blueprint, render_template, request
from flask_login import login_required
from app.models.posts import Post
from app.models.authors import Author
from app.models.rooms import Room

bp = Blueprint('buscador', __name__, url_prefix='/Buscador')

@bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    query = request.args.get('q', '')
    if not query:
        return render_template('buscador_resultados.html', query='', results={})

    # Buscar en Posts
    posts = Post.query.filter(
        (Post.tituloPublicacion.ilike(f'%{query}%')) | 
        (Post.contenidoPublicacion.ilike(f'%{query}%'))
    ).all()

    # Buscar en Autores
    autores = Author.query.filter(Author.nameAuthor.ilike(f'%{query}%')).all()

    # Buscar en Salas
    salas = Room.query.filter(
        (Room.name.ilike(f'%{query}%')) | 
        (Room.description.ilike(f'%{query}%'))
    ).all()

    results = {
        'publicaciones': posts,
        'autores': autores,
        'salas': salas
    }

    return render_template('buscador_resultados.html', query=query, results=results)
