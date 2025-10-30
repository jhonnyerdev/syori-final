# app/administrativo/routes/operativo_api_routes.py
import bcrypt
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.responses import JSONResponse
from app.models.Email import Email
from app.models.UsuarioModel import Usuario
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.services.EmailServer import EmailServer
from app.services.Bcrypt_password import verificarPassword
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from fastapi import APIRouter, Request, Response, Form, Depends, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Annotated
from app.models.Enumerations import ERol
from typing import Annotated
import datetime
router = APIRouter(tags=["Email Tests"])
#---------------------------- USUARIO API ENDPOINTS --------------------------------#
@router.get("/enviarEmailTest")
async def enviar_email_test(access_token: str = Cookie(None)):
    sesion = None
    sesion = TokenManager.validar_sesion_token(token = access_token,roles = [ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try: 
        response = Email.nuevaCuenta(destinatario="jhonnyeryt2004@gmail.com",password = "fjdsfjkdsfjdj")
        if response:
            return JSONResponse(status_code=200, content={"message": "se envio correctamente"})
        else:
            return JSONResponse(status_code=200, content={"message": "no se envio"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
