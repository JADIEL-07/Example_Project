from app import db
from datetime import datetime

class Historial(db.Model):
    __tablename__ = 'historial'
    idHistorial = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.idUser'), nullable=False)
    action_type = db.Column(db.String(50), nullable=False)  # e.g., 'BORRADO_USUARIO', 'CAMBIO_ROL'
    target_user_name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)

    # Relación con el admin que realizó la acción
    admin = db.relationship('User', foreign_keys=[admin_id])

    def __repr__(self):
        return f'<Historial {self.action_type} - {self.target_user_name}>'
