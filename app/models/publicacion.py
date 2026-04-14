from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app import db

class Publicacion(db.Model):
    __tablename__ = "publicaciones"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(200), nullable=False)
    contenido = Column(Text, nullable=False)
    usuario_id = Column(Integer, ForeignKey('users.idUser'), nullable=False)

    # Relación con el usuario que creó la publicación
    usuario = relationship('User', backref='publicaciones')

    def __repr__(self):
        return f'<Publicacion {self.id} - {self.titulo}>'
