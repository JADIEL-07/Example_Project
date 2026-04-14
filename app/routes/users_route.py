from flask import Blueprint, render_template, request, redirect, url_for, jsonify, send_file, flash, session, current_app
from flask_login import login_required, current_user
from app.models.users import User
from app.models.perfil import Perfil
from app.models.historial import Historial
from app import db
from io import BytesIO
import base64
import json
import re
from datetime import datetime, timedelta

def validate_user_data(email, password=None):
    # Validar Correo: 8 caracteres antes del @, y formato vlido
    email_parts = email.split('@')
    if len(email_parts) != 2:
        return False, "Formato de correo invlido."
    
    if len(email_parts[0]) < 5:
        return False, "El correo debe tener al menos 5 caracteres antes del @."
    
    if '.' not in email_parts[1]:
        return False, "El dominio del correo debe ser vlido (ej. gmail.com)."

    # Validar Contrasea si se proporciona
    if password:
        if len(password) < 8:
            return False, "La contrasea debe tener al menos 8 caracteres."
        if not re.search(r"[A-Z]", password):
            return False, "La contrasea debe incluir al menos una letra mayscula."
        if not re.search(r"\d", password):
            return False, "La contrasea debe incluir al menos un nmero."
            
    return True, ""

bp = Blueprint('user', __name__, url_prefix='/User')

@bp.route('/')
@login_required
def index():
    if current_user.rol != 'admin':
        flash('No tienes permisos para ver la lista de usuarios.', 'danger')
        return redirect(url_for('publicacion.index'))
    data = User.query.all()
    return render_template('users/index.html', data=data)

@bp.route('/add', methods=['GET', 'POST'])
def add():
    # Solo permitir acceso si no está logueado (registro) o si es admin
    if current_user.is_authenticated and current_user.rol != 'admin':
        flash('No tienes permisos para agregar usuarios adicionales.', 'danger')
        return redirect(url_for('publicacion.index'))

    is_admin = current_user.is_authenticated and current_user.rol == 'admin'

    if request.method == 'POST':
        nameUser = request.form['nameUser']
        passwordUser = request.form['passwordUser']
        email = request.form['email']
        
        # El rol solo puede ser elegido por un admin. Si no, es siempre 'user'.
        if is_admin:
            rol = request.form.get('rol', 'user')
        else:
            rol = 'user'
        
        # Validar datos
        is_valid, error_msg = validate_user_data(email, passwordUser)
        if not is_valid:
            flash(error_msg, 'danger')
            return redirect(url_for('user.add'))

        # Verificar si el usuario ya existe
        if User.query.filter_by(nameUser=nameUser).first():
            flash('El nombre de usuario ya existe.', 'danger')
            return redirect(url_for('user.add'))

        # Verificar si el email ya está registrado
        if User.query.filter_by(email=email).first():
            flash('Este correo electrónico ya está registrado.', 'danger')
            return redirect(url_for('user.add'))

        # Si es admin, crear usuario directamente (sin verificación de correo)
        if is_admin:
            new_user = User(nameUser=nameUser, email=email, rol=rol)
            new_user.set_password(passwordUser)
            db.session.add(new_user)
            db.session.commit()
            flash(f'Usuario {nameUser} creado con éxito.', 'success')
            return redirect(url_for('user.index'))

        # Si NO es admin, enviar código de verificación al correo
        from app.email_utils import generate_verification_code, send_verification_email
        
        code = generate_verification_code()
        
        # Guardar datos temporales en la sesión
        session['pending_user'] = {
            'nameUser': nameUser,
            'passwordUser': passwordUser,
            'email': email,
            'rol': rol,
            'code': code,
            'expires': (datetime.now() + timedelta(minutes=5)).isoformat()
        }
        
        # Enviar el código por email
        sender_email = current_app.config.get('MAIL_USERNAME')
        sender_password = current_app.config.get('MAIL_PASSWORD')
        
        success, error = send_verification_email(email, code, sender_email, sender_password)
        if not success:
            flash(f'Error al enviar el código de verificación: {error}', 'danger')
            session.pop('pending_user', None)
            return redirect(url_for('user.add'))
        
        flash(f'Se ha enviado un código de verificación a {email}. Revisa tu bandeja de entrada.', 'info')
        return redirect(url_for('user.verify_email'))

    return render_template('users/add.html', is_admin=is_admin if current_user.is_authenticated else False)

@bp.route('/verify-email', methods=['GET', 'POST'])
def verify_email():
    # Verificar que exista un registro pendiente
    pending = session.get('pending_user')
    if not pending:
        flash('No hay ningún registro pendiente de verificación.', 'warning')
        return redirect(url_for('user.add'))
    
    if request.method == 'POST':
        entered_code = request.form.get('code', '').strip()
        
        # Verificar expiración
        expires = datetime.fromisoformat(pending['expires'])
        if datetime.now() > expires:
            session.pop('pending_user', None)
            flash('El código ha expirado. Por favor, regístrate de nuevo.', 'danger')
            return redirect(url_for('user.add'))
        
        # Verificar código
        if entered_code != pending['code']:
            flash('El código ingresado es incorrecto. Inténtalo de nuevo.', 'danger')
            return render_template('users/verify_email.html', email=pending['email'])
        
        # Código correcto → crear el usuario
        new_user = User(
            nameUser=pending['nameUser'],
            email=pending['email'],
            rol=pending['rol']
        )
        new_user.set_password(pending['passwordUser'])
        db.session.add(new_user)
        db.session.commit()
        
        # Limpiar sesión
        session.pop('pending_user', None)
        
        # Login automático
        from flask_login import login_user
        login_user(new_user)
        flash('¡Cuenta creada con éxito! Tu correo fue verificado correctamente. 🎉', 'success')
        return redirect(url_for('perfil.add'))
    
    return render_template('users/verify_email.html', email=pending['email'])

@bp.route('/resend-code')
def resend_code():
    """Reenvía el código de verificación al correo pendiente."""
    pending = session.get('pending_user')
    if not pending:
        flash('No hay ningún registro pendiente de verificación.', 'warning')
        return redirect(url_for('user.add'))
    
    from app.email_utils import generate_verification_code, send_verification_email
    
    # Generar nuevo código y actualizar expiración
    new_code = generate_verification_code()
    pending['code'] = new_code
    pending['expires'] = (datetime.now() + timedelta(minutes=5)).isoformat()
    session['pending_user'] = pending
    
    sender_email = current_app.config.get('MAIL_USERNAME')
    sender_password = current_app.config.get('MAIL_PASSWORD')
    
    success, error = send_verification_email(pending['email'], new_code, sender_email, sender_password)
    if success:
        flash('Se ha reenviado un nuevo código de verificación a tu correo.', 'info')
    else:
        flash(f'Error al reenviar el código: {error}', 'danger')
    
    return redirect(url_for('user.verify_email'))

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    if current_user.rol != 'admin':
        flash('No tienes permisos para editar usuarios.', 'danger')
        return redirect(url_for('publicacion.index'))

    user = User.query.get_or_404(id)
    if request.method == 'POST':
        old_rol = user.rol
        new_rol = request.form.get('rol', user.rol)
        
        passwordUser = request.form.get('passwordUser')
        
        user.nameUser = request.form['nameUser']
        user.email = request.form['email']
        user.rol = new_rol
        
        # Validar email siempre y password si se cambia
        is_valid, error_msg = validate_user_data(user.email, passwordUser if passwordUser else None)
        if not is_valid:
            flash(error_msg, 'danger')
            return render_template('users/edit.html', user=user)

        # Solo actualizar contrasea si se proporcion una nueva
        if passwordUser:
            user.set_password(passwordUser)
        
        # Log role change if promoted to admin
        if old_rol == 'user' and new_rol == 'admin':
            log = Historial(
                admin_id=current_user.idUser,
                action_type='CAMBIO_ROL',
                target_user_name=user.nameUser,
                description=f"Usuario {user.nameUser} ascendido a administrador."
            )
            db.session.add(log)
            
        db.session.commit()        
        flash('Usuario actualizado con éxito.', 'success')
        return redirect(url_for('user.index'))

    return render_template('users/edit.html', user=user)

@bp.route('/detail/<int:id>')
@login_required
def detail(id):
    # Un usuario puede ver su propio detalle o un admin cualquiera
    if current_user.rol != 'admin' and current_user.idUser != id:
        flash('No tienes permisos para ver este detalle.', 'danger')
        return redirect(url_for('publicacion.index'))
        
    user = User.query.get_or_404(id)
    return render_template('users/detail.html', user=user)

@bp.route('/delete/<int:id>', methods=['GET', 'POST'])
@login_required
def delete(id):
    if current_user.rol != 'admin':
        flash('No tienes permisos para eliminar usuarios.', 'danger')
        return redirect(url_for('publicacion.index'))

    user = User.query.get_or_404(id)
    
    if request.method == 'POST':
        reason = request.form.get('reason')
        if not reason:
            flash('Debes proporcionar un motivo para la eliminación.', 'danger')
            return render_template('users/confirm_delete.html', user=user)
            
        # Log deletion action
        log = Historial(
            admin_id=current_user.idUser,
            action_type='BORRADO_USUARIO',
            target_user_name=user.nameUser,
            description=reason
        )
        db.session.add(log)
        db.session.delete(user)
        db.session.commit()
        flash(f'Usuario {user.nameUser} eliminado.', 'warning')
        return redirect(url_for('user.index'))
        
    return render_template('users/confirm_delete.html', user=user)

@bp.route('/historial')
@login_required
def historial():
    if current_user.rol != 'admin':
        flash('No tienes permisos para ver el historial.', 'danger')
        return redirect(url_for('publicacion.index'))
    
    logs = Historial.query.order_by(Historial.timestamp.desc()).all()
    return render_template('users/historial.html', logs=logs)

@bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not current_user.check_password(current_password):
            flash('Contraseña actual incorrecta.', 'danger')
            return redirect(url_for('user.change_password'))
            
        if new_password != confirm_password:
            flash('Las nuevas contraseas no coinciden.', 'danger')
            return redirect(url_for('user.change_password'))
            
        # Validar nueva contrasea
        is_valid, error_msg = validate_user_data(current_user.email, new_password)
        if not is_valid:
            flash(error_msg, 'danger')
            return redirect(url_for('user.change_password'))

        current_user.set_password(new_password)
        db.session.commit()
        
        # Log own password change
        log = Historial(
            admin_id=current_user.idUser,
            action_type='CAMBIO_PASSWORD_PROPIO',
            target_user_name=current_user.nameUser,
            description="El usuario cambió su propia contraseña."
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Contraseña actualizada con éxito.', 'success')
        return redirect(url_for('perfil.index') if hasattr(url_for, 'perfil.index') else redirect(url_for('publicacion.index')))

    return render_template('auth/change_password.html')

@bp.route('/qr/<int:id>')
@login_required
def generate_qr(id):
    user = User.query.get_or_404(id)
    qr_code_base64 = user.generate_qr()
    qr_code_img = base64.b64decode(qr_code_base64)
    return send_file(BytesIO(qr_code_img), mimetype='image/png')

@bp.route('/read_qr', methods=['POST'])
@login_required
def read_qr():
    from pyzbar.pyzbar import decode
    from PIL import Image
    
    if 'qr_image' not in request.files:
        flash('No se ha proporcionado una imagen de QR', 'danger')
        return redirect(url_for('user.index'))

    qr_image = request.files['qr_image']
    img = Image.open(qr_image)
    decoded_objects = decode(img)

    if not decoded_objects:
        flash('No se pudo leer el código QR', 'danger')
        return redirect(url_for('user.index'))

    qr_data = decoded_objects[0].data.decode('utf-8')
    user_data = json.loads(qr_data)
    user_id = user_data.get('ID')

    if not user_id:
        flash('El código QR no contiene un ID de usuario válido', 'danger')
        return redirect(url_for('user.index'))

    user = User.query.get(user_id)
    if not user:
        flash('Usuario no encontrado', 'danger')
        return redirect(url_for('user.index'))

    return render_template('users/detail.html', user=user)
