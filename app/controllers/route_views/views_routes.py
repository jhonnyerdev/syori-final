from fastapi import Cookie, HTTPException, Request,APIRouter
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.models import DocOriModel, ProgramaAcademicoModel
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.models.Categoria_doc import *
from app.models.ConvocatoriaModel import Convocatoria
from app.models.DocOriModel import Doc_ori
from app.models.Enumerations import *
from app.models.EstudianteModel import Estudiante
from app.models.PostulacionModel import Postulacion
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.services.JWT import TokenManager

router = APIRouter(tags=["Vistas"])
templates = Jinja2Templates(directory="app/views")


#----------------------------------------------------------------------------------------------------------#

#----------------------------------------------- PUBLICO --------------------------------------------------#

@router.get("/", response_class=HTMLResponse)
async def login(request: Request):
    context = {"request": request}
    return templates.TemplateResponse("public/login.html", context)

@router.get("/registro", response_class=HTMLResponse)
async def registro(request: Request):
    context = {"request": request}
    return templates.TemplateResponse("public/registro.html", context)


#----------------------------------------------------------------------------------------------------------#

#---------------------------------------------- COMUN -----------------------------------------------------#

@router.get("/inicio", response_class=HTMLResponse)
async def dashboard(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador, ERol.Estudiante, ERol.Coor_incoming, ERol.Coor_outgoing, ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/inicio.html", context)

@router.get("/cambiar_password", response_class=HTMLResponse)
async def movilidad_estudiante(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador, ERol.Estudiante, ERol.Coor_incoming, ERol.Coor_outgoing, ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/cambiar_password.html", context)
#----------------------------------------------------------------------------------------------------------#

#----------------------------------------------- ADMIN ---------------------------------------------------#

@router.get("/usuarios", response_class=HTMLResponse)
async def usuarios(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "roles_json": ERol.list()
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/administrador/usuarios.html", context)

@router.get("/programas_academicos", response_class=HTMLResponse)
async def programas_academicos(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/administrador/programas_academicos.html", context)

@router.get("/programas_movilidad", response_class=HTMLResponse)
async def programas_academicos(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "tipo_movilidad_json": EMovilidad.list(),
        "tipo_modalidad_json": EModalidad.list()
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/administrador/programas_movilidad.html", context)

@router.get("/documentacion_ori", response_class=HTMLResponse)
async def programas_academicos(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "movilidades_json": EMovilidad.list(),
        "categorias_json": Categoria_doc.obtener_todos(),
        "documentos_json": Doc_ori.obtener_todos()
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/administrador/documentacionori.html", context)


#----------------------------------------------------------------------------------------------------------#

#------------------------------------- COORDINADOR MOVILIDAD SALIENTE -------------------------------------#
@router.get("/estudiantes", response_class=HTMLResponse)
async def convocatorias(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "roles_json": ERol.list()
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-saliente/estudiantes.html", context)

@router.get("/convocatorias", response_class=HTMLResponse)
async def convocatorias(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "programas_movilidad_json": ProgramaMovilidad.obtener_todos(),
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-saliente/convocatorias.html", context)

@router.get("/postulaciones", response_class=HTMLResponse)
async def postulaciones(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-saliente/postulaciones.html", context)

@router.get("/movilidades", response_class=HTMLResponse)
async def movilidades(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-saliente/movilidades.html", context)

@router.get("/calculadora", response_class=HTMLResponse)
async def calculadora(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-saliente/calculadora.html", context)


#----------------------------------------------------------------------------------------------------------#

#------------------------------------------------ ESTUDIANTE ----------------------------------------------#

@router.get("/perfil", response_class=HTMLResponse)
async def movilidad_estudiante(request: Request,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Estudiante])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context = {"request": request})
    perfil = Estudiante.obtener_estudiante_por_ide(sesion[1].get("id"))
    context = {
        "request": request,
        "perfil": perfil.to_dict_estudiante(),
        "programa": ProgramaAcademico.obtener_todos()
    }

    return templates.TemplateResponse("dashboard/estudiante/perfil.html", context)

@router.get("/movilidad_estudiante", response_class=HTMLResponse)
async def movilidad_estudiante(request: Request,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Estudiante])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context = {"request": request})
    context = {
        "request": request,
        "postulacion_json": Postulacion.obtener_por_identificacion_usuario(sesion[1].get("id")),
       "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing)
    }
    return templates.TemplateResponse("dashboard/estudiante/movilidad_estudiante.html", context)




#----------------------------------------------------------------------------------------------------------#

#------------------------------------- COORDINADOR MOVILIDAD ENTRANTE -------------------------------------#
@router.get("/movilidades_inc", response_class=HTMLResponse)
async def movilidades_inc(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
                "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_incoming])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-entrante/movilidades.html", context)

@router.get("/movilidades_inc_view", response_class=HTMLResponse)
async def movilidades_inc(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
                "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_incoming])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/coordinador-entrante/movilidad.html", context)


#----------------------------------------------------------------------------------------------------------#

#------------------------------------------------ DIRECTOR ------------------------------------------------#
@router.get("/convocatorias_out", response_class=HTMLResponse)
async def convocatorias(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "programas_movilidad_json": ProgramaMovilidad.obtener_todos(),
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/director/convocatorias.html", context)

@router.get("/postulaciones_out", response_class=HTMLResponse)
async def postulaciones(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/director/postulaciones_out.html", context)

@router.get("/movilidades_out", response_class=HTMLResponse)
async def movilidades(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
        "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/director/movilidades_out.html", context)

@router.get("/movilidades_inc_dir", response_class=HTMLResponse)
async def movilidades_inc(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
                "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/director/movilidades_entrante.html", context)

@router.get("/movilidades_inc_dir_view", response_class=HTMLResponse)
async def movilidades_inc(request: Request,access_token: str = Cookie(None)):
    context = {
        "request": request,
                "convocatorias_json": Convocatoria.obtener_todos(),
        "docs_ori_json": Doc_ori.obtener_select(EMovilidad.Outgoing),
        "categorias_json": Categoria_doc.obtener_todos(EMovilidad.Outgoing)
    }
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Director])
    if not sesion[0]:  return templates.TemplateResponse("dashboard/redirect-login.html", context)
    return templates.TemplateResponse("dashboard/director/movilidad_entrante.html", context)