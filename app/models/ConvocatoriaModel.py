import json
from pydantic import BaseModel, field_validator
from typing import Optional
import psycopg2
import psycopg2.extras
from datetime import date
from typing import List
from app.models.Enumerations import EEstadoConvocatoria
from app.models.PostulacionModel import Postulacion
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.services import PostgresqlConexion

class Convocatoria(BaseModel):
    id: Optional[int] = None
    nombre: str
    descripcion: Optional[str] = None
    cupos_disponibles: Optional[int] = None
    requisitos_especificos: Optional[str] = None
    fecha_extemporanea: date
    fecha_registro: date
    estado: EEstadoConvocatoria
    programa_movilidad: ProgramaMovilidad
    postulaciones: Optional[List[Postulacion]] = None
    
    @staticmethod
    def obtener_por_id(id: int) -> Optional["Convocatoria"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("SELECT * FROM convocatoria WHERE id = %s;", (id,))
            row = cursor.fetchone()
            if row:
                return Convocatoria(
                    id= row["id"],
                    nombre= row["nombre"],
                    descripcion= row["descripcion"],
                    requisitos_especificos= row["requisitos_especificos"],
                    cupos_disponibles= row["cupos_disponibles"],
                    fecha_extemporanea= row["fecha_extemporanea"],
                    fecha_registro= row["fecha_registro"],
                    estado = EEstadoConvocatoria(row["estado"]),
                    programa_movilidad = ProgramaMovilidad.obtener_por_id(row["id_programa_movilidad"]),
                    )
            return None
        except Exception as e:
            raise Exception(f"Error al obtener convocatoria: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def obtener_todos() -> List["dict"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT * FROM convocatoria;"
            )
            convocatorias = cursor.fetchall()
            for convocatoria in convocatorias:
                for key, value in convocatoria.items():
                    if isinstance(value, date):
                        convocatoria[key] = value.strftime("%Y-%m-%d")
            return convocatorias
        except Exception as e:
            raise Exception(f"Error al obtener documentos: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def iniciar(convocatoria: "Convocatoria") -> "Convocatoria":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
            # Verificar si la convocatoria ya existe
            cursor.execute("SELECT * FROM convocatoria WHERE nombre = %s", (convocatoria.nombre,))
            if cursor.fetchone():
                raise ValueError("La convocatoria ya existe.")
    
            # CORREGIDO: Agregar el 8vo %s para requisitos_especificos
            cursor.execute("""
                INSERT INTO convocatoria (nombre, descripcion, cupos_disponibles, fecha_extemporanea, fecha_registro, estado, id_programa_movilidad, requisitos_especificos)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (convocatoria.nombre, convocatoria.descripcion, convocatoria.cupos_disponibles, convocatoria.fecha_extemporanea, convocatoria.fecha_registro, convocatoria.estado.value, convocatoria.programa_movilidad.id, convocatoria.requisitos_especificos))
    
            id_creado = cursor.fetchone()["id"]
            conn.commit()
    
            # Actualizar el id de la convocatoria creada
            convocatoria.id = id_creado
            return convocatoria
    
        except ValueError as ve:
            # Excepciones de negocio
            raise ve
        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al crear convocatoria: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def postular_estudiante(self, postulacion: "Postulacion") -> "Postulacion":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
            # Verificar si la postulacion ya existe
            cursor.execute("SELECT id FROM postulacion WHERE identificacion_estudiante = %s AND id_convocatoria = %s", (postulacion.estudiante.identificacion,self.id))
            if cursor.fetchone():
                raise ValueError("El estudiante ya fue postulado")
            cursor.execute("SELECT id FROM postulacion WHERE identificacion_estudiante = %s AND estado IN ('documentar', 'postulado')", (postulacion.estudiante.identificacion,))
            if cursor.fetchone():
                raise ValueError("El estudiante ya esta en un proceso de postulación activo")

            cursor.execute("""SELECT 	po.estado "estado postulacion",
		                                mo.estado "estado movilidad"
                                FROM 
                                	postulacion po,
                                	movilidad mo 

                                WHERE 
                                	po.identificacion_estudiante = %s
                                	AND po.id = mo.id_postulacion
                                	AND mo.estado IN ('documentar', 'enviado', 'realizacion');""", (postulacion.estudiante.identificacion,))
            if cursor.fetchone():
                raise ValueError("El estudiante esta participando en una movilidad")
                    
            docsjson = []
            for i in postulacion.docs_estudiante:
                docsjson.append(i.to_dict())
            
            cursor.execute(
                """INSERT INTO Postulacion (
                    pais_destino,
                    institucion_destino, 
                    estado,
                    fecha_registro,
                    path_documentos,
                    docs_estudiante,
                    id_convocatoria,
                    identificacion_estudiante
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id""",
                (
                    postulacion.pais_destino,
                    postulacion.institucion_destino,
                    postulacion.estado.value,  # Usar .value si es un Enum
                    postulacion.fecha_registro,
                    postulacion.path_documentos,
                    json.dumps(docsjson),
                    self.id,
                    postulacion.estudiante.identificacion
                )
            )
            id_creado = cursor.fetchone()["id"]
            conn.commit()
#
            ## Actualizar el id de la convocatoria creada
            postulacion.id = id_creado
            return postulacion

        except ValueError as ve:
            # Excepciones de negocio
            raise ve
        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al iniciar postulacion: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def delete(self) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("DELETE FROM convocatoria WHERE id = %s;", (self.id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar convocatoria: {str(e)}")
            return False
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def finalizar(self) -> bool:
        """
        Cambia el estado de la convocatoria a FINALIZADO si tiene postulaciones,
        o a CANCELADO si no tiene ninguna.
        """
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Obtener cantidad de postulaciones asociadas a la convocatoria
            cursor.execute("SELECT COUNT(*) FROM postulacion WHERE id_convocatoria = %s;", (self.id,))
            total_postulaciones = cursor.fetchone()["count"]

            # Determinar nuevo estado
            if total_postulaciones == 0:
                nuevo_estado = EEstadoConvocatoria.Cancelada
            else:
                nuevo_estado = EEstadoConvocatoria.Finalizada

            # Actualizar estado en la base de datos
            cursor.execute("UPDATE convocatoria SET estado = %s WHERE id = %s;", (nuevo_estado.value, self.id))
            conn.commit()
            # Actualizar en memoria
            self.estado = nuevo_estado
            return True

        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al finalizar movilidad: {str(e)}")

        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "requisitos_especificos": self.requisitos_especificos,
            "cupos_disponibles": self.cupos_disponibles,
            "fecha_extemporanea": self.fecha_extemporanea.strftime("%Y-%m-%d"),
            "fecha_registro": self.fecha_registro.strftime("%Y-%m-%d"),
            "estado": self.estado.value,
            "programa_movilidad": self.programa_movilidad.nombre
        }
    
    


    @field_validator('nombre')
    def validar_nombre(cls, nombre: str):
        return nombre.lower()

    @field_validator('estado')
    def validar_estado(cls, estado: str):
        if (EEstadoConvocatoria(estado)):
            return EEstadoConvocatoria(estado)
        raise ValueError(f"Estado no válido")