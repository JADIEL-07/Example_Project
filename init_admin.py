import os
from app import create_app, db
from app.models.users import User

app = create_app()

def init_admin():
    with app.app_context():
        # Crear todas las tablas
        db.create_all()
        
        # Verificar si ya existe un admin
        admin = User.query.filter_by(nameUser='admin').first()
        if not admin:
            print("Creando usuario admin predeterminado...")
            new_admin = User(
                nameUser='admin',
                email='admin@example.com',
                rol='admin'
            )
            new_admin.set_password('admin123')
            db.session.add(new_admin)
            db.session.commit()
            print("Admin creado con éxito (admin / admin123)")
        else:
            print("El usuario admin ya existe.")

if __name__ == '__main__':
    init_admin()
