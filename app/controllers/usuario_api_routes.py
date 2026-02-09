# app/controllers/usuario_api_routes.py
from fastapi import APIRouter, Cookie, Query
from fastapi.responses import JSONResponse
from app.models.Email import Email
from app.models.Enumerations import ERol, ESede, EUEstado
from app.models.EstudianteModel import Estudiante
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.models.UsuarioModel import Usuario
from app.services.Bcrypt_password import generarPasswordRandom
from app.services.JWT import TokenManager
from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
from typing import Annotated, Optional
from typing import Annotated
#-------------------------------------------------------------------------------------------------------------#  
router = APIRouter(tags=["Gestión Usuarios"])
#-------------------------------------------------------------------------------------------------------------#  
@router.get("/usuario")
async def getUsuarios(access_token: str = Cookie(None),
                    cantidad: int = Query(10, description="Cantidad de usuarios por página", ge=1, le=100),
                    pagina: int = Query(1, description="Número de página", ge=1)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    if cantidad not in [10,25,50,100]:
        return JSONResponse(status_code=400, content={"message": f"cantidad debe ser uno de 10, 25, 50 o 100"})
    try:
        usuarios = Usuario.obtener_todos(cantidad=cantidad,pagina=pagina)
        if usuarios:
            return JSONResponse(status_code=200, content={"registrados":usuarios[0],"pagina":pagina,"usuarios": usuarios[1]})
        else:
            return JSONResponse(status_code=200, content={"registrados":usuarios[0],"pagina":pagina,"usuarios":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.get("/usuario/{id}")
async def getUsuario(id: int):
    try:
        usuario = Usuario.obtener_por_id(id)
        if usuario:
            return JSONResponse(status_code=200, content={"usuario": usuario.to_dict()})
        else:
            return JSONResponse(status_code=404, content={"message":"Usuario no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/usuario")
async def create_usuario(
        email: Annotated[str, Form()],
        rol: Annotated[int, Form()],):
    try:
        if rol not in [1,3,4,5]:
            return JSONResponse(status_code=409, content={'message':"rol no valido"})
        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            email=email,
            password=generarPasswordRandom(),
            estado=EUEstado.Habilitado,
            rol=ERol(rol)
        )
        result = Usuario.create(nuevo_usuario)
        if result[0]: 
            return JSONResponse(status_code=201, content={"message":"creado con exito"}
        )
        else:
            return JSONResponse(status_code=409, content={'message': result[1]}
        )
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.delete("/usuario/{id}")
async def deleteUsuario(id: int):
    try:
        usuario = Usuario.obtener_por_id(id)
        if usuario:
            if usuario.delete():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Usuario no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/usuario/cambiarPassword")
async def modificar_password(
        password_anterior: Annotated[str, Form()],
        password_nueva: Annotated[str, Form()],
        access_token: str = Cookie(None)):
    try:
        sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Estudiante, ERol.Coor_outgoing, ERol.Coor_incoming, ERol.Director])
        if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        usuario = Usuario.obtener_por_id(int(sesion[1].get("id")))
        result = usuario.modificarPassword(anterior_password=password_anterior,nueva_password=password_nueva)
        if result[0]: 
            return JSONResponse(status_code=201, content={"message":"modificada con éxito"}
        )
        else:
            return JSONResponse(status_code=409, content={'message': result[1]}
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/usuario/cambiarEstado")
async def modificar_password(
        id_usuario: Annotated[str, Form()],
        access_token: str = Cookie(None)):
    try:
        sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
        if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
        usuario = Usuario.obtener_por_id(id_usuario)
        result = usuario.cambiarEstado()
        if result[0]: 
            return JSONResponse(status_code=201, content={"message":"Estado modificado con éxito"}
        )
        else:
            return JSONResponse(status_code=409, content={'message': result[1]}
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.post("/estudiante")
async def crear_estudiante(
        identificacion:Annotated[str, Form()],
        email: Annotated[str, Form()],
        nombres: Annotated[str, Form()],
        apellidos: Annotated[str, Form()]):
    try:
        passwordRandom = generarPasswordRandom()
        nuevo_estudiante = Estudiante(email=email,
                                      password=passwordRandom,
                                      identificacion=identificacion,
                                      nombres=nombres,
                                      apellidos=apellidos,
                                      rol=ERol.Estudiante,
                                      estado=EUEstado.Habilitado)
        result_estudiante = Estudiante.create_estudiante(nuevo_estudiante)
        response = Email.nuevaCuenta(destinatario=nuevo_estudiante.email,password = passwordRandom)
        if response:
            return JSONResponse(
                status_code=201,content={"message": "Credenciales enviadas al email","estudiante": result_estudiante.to_dict_estudiante()})
        return JSONResponse(
            status_code=201,content={"message": "Estudiante creado con éxito","estudiante": result_estudiante.to_dict_estudiante()})
    except ValueError as ve:
        return JSONResponse(status_code=409, content={"message": str(ve)})
    except Exception as e:
        print(e)
        return JSONResponse(status_code=500, content={"message": "Error interno del servidor"})
#-------------------------------------------------------------------------------------------------------------#  
@router.get("/estudiante")
async def consultar_estudiantes(access_token: str = Cookie(None),
                    cantidad: int = Query(10, description="Cantidad de usuarios por página", ge=1, le=100),
                    pagina: int = Query(1, description="Número de página", ge=1)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    if cantidad not in [10,25,50,100]:
        return JSONResponse(status_code=400, content={"message": f"cantidad debe ser uno de 10, 25, 50 o 100"})
    try:
        estudiantes = Estudiante.obtener_todos_estudiante(cantidad=cantidad,pagina=pagina)
        if estudiantes:
            return JSONResponse(status_code=200, content={"registrados":estudiantes[0],"pagina":pagina,"usuarios": estudiantes[1]})
        else:
            return JSONResponse(status_code=200, content={"registrados":estudiantes[0],"pagina":pagina,"usuarios":[]})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#  
@router.delete("/estudiante/{identificacion}")
async def eliminar_estudiante(identificacion: int,access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Administrador,ERol.Coor_outgoing])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        estudiante = Estudiante.obtener_estudiante_por_id(identificacion)
        if estudiante:
            if estudiante.delete_estudiante():
                return JSONResponse(status_code=200, content={"message": "eliminado con exito"})
            else:
                return JSONResponse(status_code=200, content={"message": "error al eliminar"})
        else:
            return JSONResponse(status_code=404, content={"message":"Estudiante no encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={'message': str(e)})
#-------------------------------------------------------------------------------------------------------------#   
@router.post("/estudiante/actualizar_perfil")
async def actualizar_estudiante(
        nombres: Annotated[str, Form()],
        apellidos: Annotated[str, Form()],
        direccion: Annotated[Optional[str], Form()] = None,
        celular: Annotated[Optional[str], Form()] = None,
        celular_emergencia: Annotated[Optional[str], Form()] = None,
        sede: Annotated[Optional[str], Form()] = None,
        id_programa_academico: Annotated[Optional[int], Form()] = None,
        access_token: str = Cookie(None)):
    sesion = TokenManager.validar_sesion_token(access_token,[ERol.Estudiante])
    if not sesion[0]:  return JSONResponse(status_code=401, content={"message": sesion[1]})
    try:
        # Obtener el estudiante existente por identificación
        estudiante_existente = Estudiante.obtener_estudiante_por_ide(sesion[1].get("id"))
        
        if not estudiante_existente:
            return JSONResponse(
                status_code=404, 
                content={"message": "Estudiante no encontrado"}
            )
        # Actualizar solo los campos permitidos (identificación y email NO se modifican)
        estudiante_existente.nombres = nombres
        estudiante_existente.apellidos = apellidos
        estudiante_existente.direccion = direccion
        estudiante_existente.celular = celular
        estudiante_existente.celular_emergencia = celular_emergencia
        # Manejar la sede si se proporciona
        if sede:
            try:
                estudiante_existente.sede = ESede(int(sede))
            except ValueError:
                return JSONResponse(
                    status_code=400, 
                    content={"message": f"Sede inválida. Opciones válidas: {[e.value for e in ESede]}"}
                )
        # Manejar el programa académico si se proporciona
        if id_programa_academico:
            programa = ProgramaAcademico.obtener_por_id(id_programa_academico)
            if not programa:
                return JSONResponse(
                    status_code=400, 
                    content={"message": "Programa académico no encontrado"}
                )
            estudiante_existente.programa_academico = programa
        # Validar los datos antes de actualizar
        try:
            # Ejecutar validadores de Pydantic manualmente
            estudiante_existente.nombres = Estudiante.validar_nombres(estudiante_existente.nombres)
            estudiante_existente.apellidos = Estudiante.validar_apellido(estudiante_existente.apellidos)
        except ValueError as ve:
            return JSONResponse(
                status_code=400, 
                content={"message": str(ve)}
            )
        # Actualizar el estudiante en la base de datos
        resultado = Estudiante.actualizar(estudiante_existente)
        if resultado:
            return JSONResponse(
                status_code=200, 
                content={
                    "message": "Estudiante actualizado con éxito",
                    "estudiante": estudiante_existente.to_dict_estudiante()
                }
            )
        else:
            return JSONResponse(
                status_code=500, 
                content={"message": "Error al actualizar el estudiante"})
    except ValueError as ve:
        return JSONResponse(status_code=400, content={"message": str(ve)})
    except Exception as e:
        print(f"Error al actualizar estudiante: {e}")
        return JSONResponse(
            status_code=500, 
            content={"message": "Error interno del servidor"})