# app/controllers/email_server_tests.py
from fastapi import APIRouter, Cookie
from fastapi.responses import JSONResponse
from app.models.Email import Email
from app.services.JWT import TokenManager
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models.Enumerations import ERol
#-------------------------------------------------------------------------------------------------------------#
router = APIRouter(tags=["Email Tests"])
#-------------------------------------------------------------------------------------------------------------#
@router.get("/enviarEmailTest")
async def enviar_email_test(access_token: str = Cookie(None)):
    sesion = None
    sesion = TokenManager.validar_sesion_token(token = access_token,roles = [ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try: 
        response = Email.nuevaCuenta(destinatario="tuemail@gmail.com",password = "fjdsfjkdsfjdj")
        if response:
            return JSONResponse(status_code=200, content={"message": "se envio correctamente"})
        else:
            return JSONResponse(status_code=200, content={"message": "no se envio"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#