import json
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import psycopg2
import psycopg2.extras
from datetime import date
from typing import List

from app.models.Enumerations import EEstadoConvocatoria, EEstadoMovilidad, EEstadoPostulacion
from app.models.EstudianteModel import Estudiante
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.models.DocEstudianteModel import Doc_estudiante
from app.services import PostgresqlConexion

class Movilidad(BaseModel):
    id: Optional[int] = None
    estado: EEstadoMovilidad
    fecha_registro: date
    fecha_finalizacion: date = None
    docs_estudiante: List[Doc_estudiante] = None

    @staticmethod
    def obtener_por_id(id: str) -> "Movilidad":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            cursor.execute(
                "SELECT * FROM movilidad WHERE id = %s",
                (id,)
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("No se encontró la postulación")
            movilidad = Movilidad(id=row["id"],
                                    estado =  EEstadoMovilidad(row["estado"]),
                                    fecha_registro=row["fecha_registro"])
            return movilidad
        except Exception as e:
            raise Exception(f"Error al obtener postulacion: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def obtener_por_postulacion(id_postulacion: str) -> "Movilidad":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            cursor.execute(
                "SELECT * FROM movilidad WHERE id_postulacion = %s",
                (id_postulacion,)
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("No se encontró la postulación")
            movilidad = Movilidad(id=row["id"],
                                    estado =  EEstadoMovilidad(row["estado"]),
                                    fecha_registro=row["fecha_registro"],
                                    fecha_finalizacion=row["fecha_finalizacion"],
                                    path_documentos=row["path_documentos"])
            return movilidad
        except Exception as e:
            raise Exception(f"Error al obtener postulacion: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)
                
    def to_dict(self):
        return {
            "id": self.id,
            "estado": self.estado.value,
            "fecha_registro": self.fecha_registro.strftime("%Y-%m-%d")
        }
    
    #@staticmethod
    #def obtener_por_id(id: str) -> List[dict]:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
#
    #        cursor.execute(
    #            "SELECT * FROM postulacion WHERE id = %s",
    #            (id,)
    #        )
    #        row = cursor.fetchone()
    #        if not row or "docs_estudiante" not in row:
    #            raise ValueError("No se encontró la postulación o el campo docs_estudiante")
#
    #        return row
    #    except Exception as e:
    #        raise Exception(f"Error al obtener programa academico: {str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)
#
    #def obtener_todos(id_convocatoria: int)-> List[dict]:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    #        cursor.execute(
    #            """SELECT po.id, po.estado, es.nombres , es.apellidos,po.pais_destino,po.institucion_destino, docs_estudiante
    #            FROM 
    #                convocatoria co,
    #                Estudiante es,
    #                postulacion po
#
    #            WHERE
    #                co.id = %s AND
    #                co.id = po.id_convocatoria AND
    #                es.identificacion = po.identificacion_estudiante
    #            ;""",(id_convocatoria,)
    #        )
    #        postulaciones = cursor.fetchall()
    #        return postulaciones
    #    except Exception as e:
    #        raise Exception(f"Error al obtener postulaciones: {str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)
#
    #def obtener_por_identificacion_usuario(id_usuario: int)-> List[dict]:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    #        cursor.execute(
    #            """SELECT po.id idpostulacion ,co.nombre convocatoria,
    #            co.descripcion descripcion, co.fecha_extemporanea fecha_extemporanea,
    #            po.estado estado_postulacion,po.path_documentos, po.pais_destino pais,po.institucion_destino institucion, docs_estudiante
    #            FROM 
    #                convocatoria co,
    #                Estudiante es,
    #                postulacion po
#
    #            WHERE
    #                co.id = po.id_convocatoria AND
    #                es.identificacion = po.identificacion_estudiante AND
    #                es.id_usuario = %s""",(id_usuario,)
    #        )
    #        row = cursor.fetchone()
    #        if (row):
    #            return {"id_postulacion":row["idpostulacion"],
    #                    "convocatoria":row["convocatoria"],
    #                    "descripcion":row["descripcion"],
    #                    "fecha_extemporanea":row["fecha_extemporanea"].strftime("%Y-%m-%d"),
    #                    "estado_postulacion":row["estado_postulacion"],
    #                    "pais":row["pais"],
    #                    "institucion":row["institucion"],
    #                    "path_documentos": row["path_documentos"],
    #                    "docs_estudiante":row["docs_estudiante"]
    #                    }
    #        else:
    #            return {}
    #    except Exception as e:
    #        raise Exception(f"Error al obtener postulaciones: {str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)
#
    #staticmethod
    #def actualizarDocumento(id_postulacion: int, documento : Doc_estudiante) -> bool:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
#
    #        cursor.execute(
    #            "SELECT docs_estudiante FROM postulacion WHERE id = %s",
    #            (id_postulacion,)
    #        )
    #        row = cursor.fetchone()
    #        print(1)
    #        if not row or "docs_estudiante" not in row:
    #            raise ValueError("No se encontró la postulación o el campo docs_estudiante")
#
    #        docs = row["docs_estudiante"]
    #        if isinstance(docs, str):
    #            docs = json.loads(docs)
#
    #        encontrado = False
    #        for doc in docs:
    #            if (documento.doc_ori.id == doc["id_doc_ori"]):
    #                encontrado = doc
    #                break
    #        if not encontrado:
    #            raise ValueError("Documento no encontrado en la postulación")
#
    #        cursor.execute(
    #            """
    #            UPDATE postulacion
    #            SET docs_estudiante = (
    #              SELECT jsonb_agg(
    #                CASE
    #                  WHEN (elem->>'id_doc_ori')::int = %s THEN
    #                    jsonb_set(
    #                      jsonb_set(
    #                        jsonb_set(
    #                          elem,
    #                          '{file_name}', to_jsonb(%s::text)
    #                        ),
    #                        '{estado}', to_jsonb(%s::text)
    #                      ),
    #                      '{motivo_rechazo}', to_jsonb(COALESCE(%s, '')::text)
    #                    )
    #                  ELSE elem
    #                END
    #              )
    #              FROM jsonb_array_elements(docs_estudiante::jsonb) AS elem
    #            )
    #            WHERE id = %s;
    #            """,
    #            (
    #                documento.doc_ori.id,           # id_doc_ori
    #                documento.file_name,            # nuevo file_name
    #                documento.estado.value,         # nuevo estado
    #                documento.motivo_rechazo,       # puede ser None o ''
    #                id_postulacion                  # id de la postulacion
    #            )
    #        )
#
    #        conn.commit()
    #        return True
#
    #    except ValueError as ve:
    #        print(ve)
    #        raise ve
    #    except Exception as e:
    #        print(e)
    #        if conn:
    #            conn.rollback()
    #        raise Exception(f"Error al actualizar documento: {str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)
#
    #
    #def aceptar_postulacion(self) -> bool:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    #        if(self.estado in [EEstadoPostulacion.Aceptado,EEstadoPostulacion.Rechazado,EEstadoPostulacion.Cancelado]):
    #            raise ValueError("Esta no se puede aceptar")
#
    #        if(self.estado not in [EEstadoPostulacion.Postulado]):
    #            raise ValueError("No se puede aceptar hasta que sea postulada")
    #        self.estado = EEstadoPostulacion.Aceptado
    #        cursor.execute("""
    #            UPDATE postulacion 
    #            SET estado = %s 
    #            WHERE id = %s;
    #        """, (self.estado.value, self.id))
    #        conn.commit()
    #        #row = cursor.fetchone()
    #        return True
    #    except Exception as e:
    #        raise Exception(f"{str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)
#
    #def postular_postulacion(self) -> bool:
    #    conn = None
    #    try:
    #        conn = PostgresqlConexion.Postgresql.open()
    #        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    #        if(self.estado in [ EEstadoPostulacion.Postulado,EEstadoPostulacion.Aceptado,EEstadoPostulacion.Rechazado,EEstadoPostulacion.Cancelado]):
    #            raise ValueError("Esta no se puede postular")
    #        self.estado = EEstadoPostulacion.Postulado
    #        cursor.execute("""
    #            UPDATE postulacion 
    #            SET estado = %s 
    #            WHERE id = %s;
    #        """, (self.estado.value, self.id))
    #        conn.commit()
    #        return True
    #    except Exception as e:
    #        raise Exception(f"{str(e)}")
    #    finally:
    #        if conn:
    #            PostgresqlConexion.Postgresql.close(conn)