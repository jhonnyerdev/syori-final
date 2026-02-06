# app/main.py
import os
from dotenv import load_dotenv
from fastapi import Cookie, FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
# CARGAR LAS VARIABLES DE ENTORNO ANTES QUE NADA
load_dotenv()


from app.models.Enumerations import ERol
from app.services.JWT import TokenManager
from app.services.PostgresqlConexion import Postgresql
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    Postgresql.iniciar_pool()
    yield
    Postgresql.cerrar_pool()

app = FastAPI(lifespan=lifespan,
              docs_url="/docs" if os.getenv("DEBUG", "True").lower() == "true" else None,  # Desactiva la documentación de Swagger
              redoc_url= "/swagger-ui" if os.getenv("DEBUG", "True").lower() == "true" else None)   # Desactiva la documentación de Redoc


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://127.0.0.1"] if os.getenv("DEBUG", "True").lower() == "true" else [
                    "https://mi-dominio.com", "https://www.mi-dominio.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/src", StaticFiles(directory="app/views/src"), name="src")

#----------- documentacion api privad --------------------#


#endpoints vistas
from app.controllers.route_views import views_routes
app.include_router(views_routes.router)

#routes auth
from app.controllers import auth_controlador
app.include_router(auth_controlador.router, prefix="/api")

#routes usuario
from app.controllers import usuario_api_routes
app.include_router(usuario_api_routes.router, prefix="/api")

#routes programa academico
from app.controllers import programa_academico_api_routes
app.include_router(programa_academico_api_routes.router, prefix="/api")

#routes programa movilidad
from app.controllers import programa_movilidad_api_routes
app.include_router(programa_movilidad_api_routes.router, prefix="/api")

#routes programa movilidad
from app.controllers import doc_ori_controlador
app.include_router(doc_ori_controlador.router, prefix="/api")

#routes programa movilidad
from app.controllers import convocatoria_controlador
app.include_router(convocatoria_controlador.router, prefix="/api")


from app.controllers import postulacion_controlador
app.include_router(postulacion_controlador.router, prefix="/api")

from app.controllers import movilidad_controlador
app.include_router(movilidad_controlador.router, prefix="/api")

from app.controllers import movilidad_entrante_controlador
app.include_router(movilidad_entrante_controlador.router, prefix="/api")

#routes TESTS EMAIL
from app.controllers import email_server_tests
app.include_router(email_server_tests.router, prefix="/api")