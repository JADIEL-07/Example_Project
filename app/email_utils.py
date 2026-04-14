import smtplib
import ssl
import random
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def generate_verification_code(length=6):
    """Genera un código de verificación numérico aleatorio."""
    return ''.join(random.choices(string.digits, k=length))


def send_verification_email(recipient_email, code, sender_email, sender_password):
    """
    Envía un correo electrónico con el código de verificación al usuario.
    
    Args:
        recipient_email: Email del usuario que se está registrando
        code: Código de verificación de 6 dígitos
        sender_email: Email del remitente (cuenta de la app)
        sender_password: Contraseña de aplicación del remitente
    
    Returns:
        (True, "") si se envió correctamente, o (False, "error") si falló.
    """
    try:
        # Crear el mensaje
        message = MIMEMultipart("alternative")
        message["Subject"] = "🔐 Código de Verificación - Biblioteca Virtual"
        message["From"] = sender_email
        message["To"] = recipient_email

        # Contenido en texto plano (fallback)
        text = f"""
        Tu código de verificación es: {code}
        
        Este código expira en 5 minutos.
        Si no solicitaste este código, ignora este mensaje.
        """

        # Contenido HTML (bonito)
        html = f"""
        <html>
        <body style="font-family: 'Segoe UI', Arial, sans-serif; background-color: #f0f4f8; padding: 40px 0;">
            <div style="max-width: 480px; margin: 0 auto; background: white; border-radius: 16px; 
                        box-shadow: 0 4px 24px rgba(0,0,0,0.08); overflow: hidden;">
                
                <div style="background: linear-gradient(135deg, #0d6efd, #6610f2); padding: 32px; text-align: center;">
                    <h1 style="color: white; margin: 0; font-size: 24px;">📚 Biblioteca Virtual</h1>
                    <p style="color: rgba(255,255,255,0.85); margin: 8px 0 0; font-size: 14px;">Verificación de Correo Electrónico</p>
                </div>
                
                <div style="padding: 32px; text-align: center;">
                    <p style="color: #495057; font-size: 15px; margin-bottom: 24px;">
                        Ingresa el siguiente código en la aplicación para verificar tu correo:
                    </p>
                    
                    <div style="background: #f8f9fa; border: 2px dashed #0d6efd; border-radius: 12px; 
                                padding: 20px; margin: 0 auto; display: inline-block;">
                        <span style="font-size: 36px; font-weight: bold; letter-spacing: 8px; color: #0d6efd;">
                            {code}
                        </span>
                    </div>
                    
                    <p style="color: #868e96; font-size: 13px; margin-top: 24px;">
                        ⏱️ Este código expira en <strong>5 minutos</strong>.
                    </p>
                    
                    <hr style="border: none; border-top: 1px solid #e9ecef; margin: 24px 0;">
                    
                    <p style="color: #adb5bd; font-size: 12px;">
                        Si no solicitaste este código, puedes ignorar este mensaje de forma segura.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)

        # Enviar el correo via SMTP de Gmail
        context = ssl.create_default_context()
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, message.as_string())

        return True, ""

    except smtplib.SMTPAuthenticationError:
        return False, (
            "Error de autenticación del servidor de correo. "
            "Verifica las credenciales MAIL_USERNAME y MAIL_PASSWORD en config.py"
        )
    except smtplib.SMTPRecipientsRefused:
        return False, "El correo electrónico de destino no es válido o no existe."
    except smtplib.SMTPException as e:
        return False, f"Error al enviar el correo: {str(e)}"
    except Exception as e:
        return False, f"Error de conexión: {str(e)}"
