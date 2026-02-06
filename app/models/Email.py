from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel, EmailStr

from app.services.EmailServer import EmailServer

env = Environment(loader=FileSystemLoader('app/email-templates'))
url_aplicativo = 'http://127.0.0.1:8888/'
class Email(BaseModel):
    
    def nuevaCuenta(destinatario: EmailStr , password:str):
        template = env.get_template('new_account.html')
        context = {
            'email': destinatario,
            'password': password,
            'link': url_aplicativo,
        }
        html_renderizado = template.render(context)
        # Envía el correo con el contenido renderizado
        response = EmailServer.enviar_email(
            destinatarios=[destinatario],
            asunto="Crendeciales Registro",
            contenido_html=html_renderizado
        )
        return response
    
    def nuevoProceso(destinatario: EmailStr , 
                     estudiante : str,
                     pais_destino : str,
                     institucion_destino : str):
        template = env.get_template('nuevo_proceso.html')
        context = {
            'email': destinatario,
            'estudiante' : estudiante,
            'pais_destino': pais_destino,
            'institucion_destino' : institucion_destino,
            'link': url_aplicativo,
        }
        html_renderizado = template.render(context)
        # Envía el correo con el contenido renderizado
        response = EmailServer.enviar_email(
            destinatarios=[destinatario],
            asunto="Proceso de Movilidad",
            contenido_html=html_renderizado
        )
        return response

        