from app import create_app, db
from app.models.users import User

app = create_app()

def reset_admin_password():
    with app.app_context():
        admin = User.query.filter_by(nameUser='admin').first()
        if admin:
            # Seteamos una contraseña que SI cumple las nuevas reglas: Admin1234
            # (Más de 8 caracteres, tiene Mayúscula y tiene Número)
            admin.set_password('Admin1234')
            db.session.commit()
            print("Contraseña de 'admin' reseteada a: Admin1234")
            print("¡Ya puedes entrar con estas nuevas credenciales!")
        else:
            print("No se encontró el usuario 'admin'.")

if __name__ == "__main__":
    reset_admin_password()
