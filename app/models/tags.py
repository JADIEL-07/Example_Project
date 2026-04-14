from app import db
class Tag(db.Model):
    __tablename__ = 'etiquetas'
    idEtiqueta = db.Column(db.Integer, primary_key=True)
    nombreEtiqueta = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return f'<Tag {self.nombreEtiqueta}>'
