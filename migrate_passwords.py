from app import create_app, db
from app.models.users import User
from werkzeug.security import generate_password_hash

def migrate_passwords():
    app = create_app()
    with app.app_context():
        users = User.query.all()
        migrated_count = 0
        for user in users:
            # Si la contraseña no parece un hash de Werkzeug (que generalmente empiezan con scrypt: o pbkdf2:), la encriptamos.
            # Werkzeug hashes suelen contener ":" y tener una longitud considerable.
            if not user.passwordUser.startswith(('scrypt:', 'pbkdf2:')):
                print(f"Encriptando contraseña para el usuario: {user.nameUser}")
                user.set_password(user.passwordUser)
                migrated_count += 1
        
        if migrated_count > 0:
            db.session.commit()
            print(f"Migración completada. {migrated_count} usuarios actualizados.")
        else:
            print("No se encontraron contraseñas en texto plano para migrar.")

if __name__ == '__main__':
    migrate_passwords()
