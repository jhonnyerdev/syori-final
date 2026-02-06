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
    docs_estudiante:  Optional[List[Doc_estudiante]] = None
    id_postulacion: int = None
    c: str = None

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
                                    fecha_registro=row["fecha_registro"],
                                    id_postulacion=row["id_postulacion"],
                                    c = str(row["docs_estudiante"]))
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
                return None
            
            movilidad = Movilidad(id=row["id"],
                                    estado =  EEstadoMovilidad(row["estado"]),
                                    fecha_registro=row["fecha_registro"],
                                    id_postulacion=row["id_postulacion"],
                                    c = str(row["docs_estudiante"]))
            return movilidad
        except Exception as e:
            raise Exception(f"Error al obtener movilidad: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def obtener_todos(id_convocatoria: int)-> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                """SELECT mo.id, mo.estado, es.nombres , es.apellidos,po.pais_destino,po.institucion_destino, mo.docs_estudiante
                FROM 
                    convocatoria co,
                    Estudiante es,
                    postulacion po,
                    movilidad mo

                WHERE
                    co.id = %s AND
                    co.id = po.id_convocatoria AND
                    es.identificacion = po.identificacion_estudiante AND
                    mo.id_postulacion = po.id
                ;""",(id_convocatoria,)
            )
            postulaciones = cursor.fetchall()
            return postulaciones
        except Exception as e:
            raise Exception(f"Error al obtener postulaciones: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def to_dict(self):
        return {
            "id": self.id,
            "docs_estudiante": self.docs_estudiante,
            "estado": self.estado.value,
            "fecha_registro": self.fecha_registro.strftime("%Y-%m-%d"),
            "docs_estudiante":self.c
        }

    @staticmethod
    def crear(movilidad: "Movilidad", id_postulacion: int) -> "Movilidad":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Insertar el registro en la tabla movilidad
            cursor.execute(
                """
                INSERT INTO movilidad (id_postulacion, estado, fecha_registro, fecha_finalizacion)
                VALUES (%s, %s, %s, %s)
                RETURNING id;
                """,
                (
                    id_postulacion,
                    movilidad.estado.value,
                    movilidad.fecha_registro,
                    movilidad.fecha_finalizacion
                )
            )

            # Obtener el ID generado por la BD
            row = cursor.fetchone()
            conn.commit()

            movilidad.id = row["id"]
            return movilidad

        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al crear movilidad: {str(e)}")

        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def asignarDocumento(id_movilidad: int, documento: Doc_estudiante) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Obtener los documentos actuales de la postulación
            cursor.execute(
                "SELECT docs_estudiante FROM movilidad WHERE id = %s",
                (id_movilidad,)
            )
            row = cursor.fetchone()
            if not row or "docs_estudiante" not in row:
                raise ValueError("No se encontró la movilidad o el campo docs_estudiante")

            docs = row["docs_estudiante"]
            if not docs:
                docs = []
            if isinstance(docs, str):
                docs = json.loads(docs)
            # Verificar si el documento ya existe (por id_doc_ori)
            documento_existente = False
            for doc in docs:
                if documento.doc_ori.id == doc["id_doc_ori"]:
                    documento_existente = True
                    break
            
            if documento_existente:
                raise ValueError("El documento ya existe")

            # Convertir el objeto Doc_estudiante a diccionario para agregarlo
            nuevo_doc = {
                "id_doc_ori": documento.doc_ori.id,
                "file_name": documento.file_name,
                "estado": documento.estado.value,
                "motivo_rechazo": documento.motivo_rechazo or ""
            }

            # Agregar el nuevo documento al array
            docs.append(nuevo_doc)

            # Actualizar la base de datos
            cursor.execute(
                "UPDATE movilidad SET docs_estudiante = %s::jsonb WHERE id = %s",
                (json.dumps(docs), id_movilidad)
            )

            conn.commit()
            return True

        except ValueError as ve:
            print(ve)
            raise ve
        except Exception as e:
            print(e)
            if conn:
                conn.rollback()
            raise Exception(f"Error al asignar documento: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    staticmethod
    def actualizarDocumento(id_movilidad: int, documento : Doc_estudiante) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            cursor.execute(
                "SELECT docs_estudiante FROM movilidad WHERE id = %s",
                (id_movilidad,)
            )
            row = cursor.fetchone()
            if not row or "docs_estudiante" not in row:
                raise ValueError("No se encontró la movilidad o el campo docs_estudiante")

            docs = row["docs_estudiante"]
            if isinstance(docs, str):
                docs = json.loads(docs)

            encontrado = False
            for doc in docs:
                if (documento.doc_ori.id == doc["id_doc_ori"]):
                    encontrado = doc
                    break
            if not encontrado:
                raise ValueError("Documento no encontrado en la postulación")

            cursor.execute(
                """
                UPDATE movilidad
                SET docs_estudiante = (
                  SELECT jsonb_agg(
                    CASE
                      WHEN (elem->>'id_doc_ori')::int = %s THEN
                        jsonb_set(
                          jsonb_set(
                            jsonb_set(
                              elem,
                              '{file_name}', to_jsonb(%s::text)
                            ),
                            '{estado}', to_jsonb(%s::text)
                          ),
                          '{motivo_rechazo}', to_jsonb(COALESCE(%s, '')::text)
                        )
                      ELSE elem
                    END
                  )
                  FROM jsonb_array_elements(docs_estudiante::jsonb) AS elem
                )
                WHERE id = %s;
                """,
                (
                    documento.doc_ori.id,           # id_doc_ori
                    documento.file_name,            # nuevo file_name
                    documento.estado.value,         # nuevo estado
                    documento.motivo_rechazo,       # puede ser None o ''
                    id_movilidad                  # id de la movilidad
                )
            )
            conn.commit()
            return True

        except ValueError as ve:
            print(ve)
            raise ve
        except Exception as e:
            print(e)
            if conn:
                conn.rollback()
            raise Exception(f"Error al actualizar documento: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def enviar_movilidad(self) -> bool:
         conn = None
         try:
             conn = PostgresqlConexion.Postgresql.open()
             cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

             if(self.estado in [EEstadoMovilidad.Enviado]):
                 raise ValueError("Esta movilidad ya fue enviada")

             if(self.estado in [EEstadoMovilidad.Realizacion]):
                 raise ValueError("Esta movilidad se esta realizando")
             
             if(self.estado in [EEstadoMovilidad.Finalizada]):
                 raise ValueError("Esta movilidad ya fue finalizada")

             if(self.estado in [EEstadoMovilidad.Cancelado]):
                 raise ValueError("Esta movilidad ya fue cancelada")
             
             self.estado = EEstadoMovilidad.Enviado
             cursor.execute("""
                 UPDATE movilidad
                 SET estado = %s 
                 WHERE id = %s;
             """, (self.estado.value, self.id))
             conn.commit()
             return True
         except Exception as e:
             raise Exception(f"{str(e)}")
         finally:
             if conn:
                 PostgresqlConexion.Postgresql.close(conn)

    def realizar_movilidad(self) -> bool:
         conn = None
         try:
             conn = PostgresqlConexion.Postgresql.open()
             cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

             if(self.estado in [EEstadoMovilidad.Documentar]):
                 raise ValueError("Esta movilidad aun no se ha enviado")
             
             if(self.estado in [EEstadoMovilidad.Realizacion]):
                 raise ValueError("Esta movilidad ya se esta realizando")
             
             if(self.estado in [EEstadoMovilidad.Finalizada]):
                 raise ValueError("Esta movilidad ya fue finalizada")

             if(self.estado in [EEstadoMovilidad.Cancelado]):
                 raise ValueError("Esta movilidad ya fue cancelada")
             
             self.estado = EEstadoMovilidad.Realizacion
             cursor.execute("""
                 UPDATE movilidad
                 SET estado = %s 
                 WHERE id = %s;
             """, (self.estado.value, self.id))
             conn.commit()
             return True
         except Exception as e:
             raise Exception(f"{str(e)}")
         finally:
             if conn:
                 PostgresqlConexion.Postgresql.close(conn)

    def finalizar_movilidad(self) -> bool:
         conn = None
         try:
             conn = PostgresqlConexion.Postgresql.open()
             cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

             if(self.estado in [EEstadoMovilidad.Documentar]):
                 raise ValueError("Esta movilidad aun no se ha enviado")
             
             if(self.estado in [EEstadoMovilidad.Enviado]):
                 raise ValueError("Esta movilidad aun no se realiza")
             
             if(self.estado in [EEstadoMovilidad.Finalizada]):
                 raise ValueError("Esta movilidad ya fue finalizada")

             if(self.estado in [EEstadoMovilidad.Cancelado]):
                 raise ValueError("Esta movilidad ya fue cancelada")
             
             self.estado = EEstadoMovilidad.Finalizada
             cursor.execute("""
                 UPDATE movilidad
                 SET estado = %s 
                 WHERE id = %s;
             """, (self.estado.value, self.id))
             conn.commit()
             return True
         except Exception as e:
             raise Exception(f"{str(e)}")
         finally:
             if conn:
                 PostgresqlConexion.Postgresql.close(conn)

    def cancelar_movilidad(self) -> bool:
         conn = None
         try:
             conn = PostgresqlConexion.Postgresql.open()
             cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

             if(self.estado in [EEstadoMovilidad.Finalizada]):
                 raise ValueError("Esta movilidad ya fue rechazada")

             if(self.estado in [EEstadoMovilidad.Cancelado]):
                 raise ValueError("Esta movilidad ya fue cancelada")
             
             self.estado = EEstadoMovilidad.Cancelado
             cursor.execute("""
                 UPDATE movilidad
                 SET estado = %s 
                 WHERE id = %s;
             """, (self.estado.value, self.id))
             conn.commit()
             return True
         except Exception as e:
             raise Exception(f"{str(e)}")
         finally:
             if conn:
                 PostgresqlConexion.Postgresql.close(conn)