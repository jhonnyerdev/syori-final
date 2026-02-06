import json
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import psycopg2
import psycopg2.extras
from datetime import date
from typing import List

from app.models.Enumerations import EEstadoConvocatoria, EEstadoMovilidadEntrante, EEstadoPostulacion
from app.models.EstudianteModel import Estudiante
from app.models.MovilidadModel import Movilidad
from app.models.ProgramaMovilidadModel import ProgramaMovilidad
from app.models.DocEstudianteModel import Doc_estudiante, Doc_estudiante_incoming
from app.services import PostgresqlConexion

class MovilidadEntrante(BaseModel):
    id: Optional[int] = None
    nombre_movilidad: str
    nombre_estudiante: str
    institucion_origen: str
    pais_origen:str
    estado: EEstadoMovilidadEntrante
    fecha_registro: date
    fecha_finalizacion: Optional[date] = None
    path_documentos: str
    docs_estudiante:  Optional[List[Doc_estudiante_incoming]] = List[None]
    Programa_movilidad: ProgramaMovilidad


    def obtener_todos()-> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                """select  id,estado,nombre_movilidad, nombre_estudiante, pais_origen, institucion_origen from movilidad_entrante ORDER BY id DESC;;"""
            )
            movilidades = cursor.fetchall()
            return movilidades
        except Exception as e:
            raise Exception(f"Error al obtener programas: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def create(movilidad_entrante:"MovilidadEntrante") -> Optional["MovilidadEntrante"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO movilidad_entrante (
                    nombre_movilidad,
                    nombre_estudiante,
                    institucion_origen,
                    pais_origen,
                    estado,
                    fecha_registro,
                    fecha_finalizacion,
                    path_documentos,
                    id_programa_movilidad
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id;
            """, (
                movilidad_entrante.nombre_movilidad.id if isinstance(movilidad_entrante.nombre_movilidad, Estudiante) else movilidad_entrante.nombre_movilidad,
                movilidad_entrante.nombre_estudiante,
                movilidad_entrante.institucion_origen,
                movilidad_entrante.pais_origen,
                movilidad_entrante.estado.value,
                movilidad_entrante.fecha_registro or date.today(),
                None, 
                movilidad_entrante.path_documentos,
                movilidad_entrante.Programa_movilidad.id if isinstance(movilidad_entrante.Programa_movilidad, ProgramaMovilidad) else movilidad_entrante.Programa_movilidad
            ))
            new_id = cursor.fetchone()[0]
            conn.commit()
            movilidad_entrante.id = new_id
            return movilidad_entrante

        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Error al crear la movilidad entrante: {str(e)}")

        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def to_dict(self):
        docs = []
        if self.docs_estudiante:
            for k in self.docs_estudiante:
                docs.append(k.to_dict())

        return {
            "id": self.id,
            "estado": self.estado.value,
            "nombre_movilidad":self.nombre_movilidad,
            "nombre_estudiante":self.nombre_estudiante,
            "pais_origen":self.pais_origen,
            "institucion_origen":self.institucion_origen,
            "fecha_registro":self.fecha_registro.strftime("%Y-%m-%d"),
            "docs_estudiante":docs,
            "programa_movilidad": self.Programa_movilidad.nombre,
        }

    @staticmethod
    def obtener_por_id(id: str) -> Optional["MovilidadEntrante"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                    "select  * from movilidad_entrante WHERE id = %s",
                    (id,)
                    )
            row = cursor.fetchone()
            if not row:
                return None
            docs = []
            if row["docs_estudiante"]:
                for doc in row["docs_estudiante"]:
                    docs.append(Doc_estudiante_incoming(nombre= doc["nombre"],file_name=doc["file_name"]))
            movilidad = MovilidadEntrante(
                                        id=row["id"],
                                        nombre_movilidad=row["nombre_movilidad"],
                                        nombre_estudiante=row["nombre_estudiante"],
                                        institucion_origen=row["institucion_origen"],
                                        pais_origen=row["pais_origen"],
                                        estado=EEstadoMovilidadEntrante(row["estado"]),
                                        fecha_registro=row["fecha_registro"],
                                        fecha_finalizacion=row["fecha_finalizacion"],
                                        path_documentos=row["path_documentos"],
                                        docs_estudiante=docs,
                                        Programa_movilidad=ProgramaMovilidad.obtener_por_id(row["id_programa_movilidad"])
                                       )
            return movilidad
        except Exception as e:
            raise Exception(f"Error al obtener la movilidad entrante: {e}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def agregarDocumento(self,documento: "Doc_estudiante_incoming") -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            
            # Obtener el campo docs_estudiante actual
            cursor.execute(
                "SELECT docs_estudiante FROM movilidad_entrante WHERE id = %s",
                (self.id,)
            )
            row = cursor.fetchone()
            if not row or "docs_estudiante" not in row:
                raise ValueError("No se encontró la movilidad o el campo docs_estudiante")

            docs = row["docs_estudiante"]
            if not docs:
                docs = []
            elif isinstance(docs, str):
                docs = json.loads(docs)

            # Verificar si ya existe un documento con el mismo nombre
            for doc in docs:
                if (documento.nombre == doc["nombre"]):
                    raise ValueError("El documento ya existe")
            
            # Crear la estructura del nuevo documento
            nuevo_doc = {
                "nombre": documento.nombre,
                "file_name": documento.file_name,
            }
            print(nuevo_doc)

            # Insertar el nuevo documento al arreglo JSON
            cursor.execute(
                """
                UPDATE movilidad_entrante
                SET docs_estudiante = 
                    CASE 
                        WHEN docs_estudiante IS NULL OR docs_estudiante::text = '[]' THEN 
                            to_jsonb(ARRAY[ %s::jsonb ])
                        ELSE 
                            docs_estudiante::jsonb || %s::jsonb
                    END
                WHERE id = %s;
                """,
                (
                    json.dumps(nuevo_doc),
                    json.dumps([nuevo_doc]),
                    self.id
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
            raise Exception(f"Error al agregar documento: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def eliminarDocumento(self, file_name: str) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Obtener los documentos actuales
            cursor.execute(
                "SELECT docs_estudiante FROM movilidad_entrante WHERE id = %s",
                (self.id,)
            )
            row = cursor.fetchone()
            if not row or "docs_estudiante" not in row:
                raise ValueError("No se encontró la movilidad o el campo docs_estudiante")

            docs = row["docs_estudiante"]
            if not docs:
                raise ValueError("No hay documentos registrados")
            elif isinstance(docs, str):
                docs = json.loads(docs)

            # Filtrar los documentos quitando el que coincide con el file_name
            nuevos_docs = [doc for doc in docs if doc.get("file_name") != file_name]

            if len(nuevos_docs) == len(docs):
                raise ValueError("No se encontró ningún documento con ese file_name")

            # Actualizar el registro en la base de datos
            cursor.execute(
                """
                UPDATE movilidad_entrante
                SET docs_estudiante = %s
                WHERE id = %s;
                """,
                (json.dumps(nuevos_docs), self.id)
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
            raise Exception(f"Error al eliminar documento: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def finalizar_movilidad(self) -> bool:
         conn = None
         try:
             conn = PostgresqlConexion.Postgresql.open()
             cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

             if(self.estado in [EEstadoMovilidadEntrante.Finalizada]):
                 raise ValueError("Esta movilidad ya fue finalizada")
             
             if(self.estado in [EEstadoMovilidadEntrante.Cancelada]):
                 raise ValueError("Esta movilidad ya fue cancelada")

             self.estado = EEstadoMovilidadEntrante.Finalizada
             cursor.execute("""
                 UPDATE movilidad_entrante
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

            if(self.estado in [EEstadoMovilidadEntrante.Finalizada]):
                raise ValueError("Esta movilidad ya fue finalizada")
            
            if(self.estado in [EEstadoMovilidadEntrante.Cancelada]):
                raise ValueError("Esta movilidad ya fue cancelada")
            
            self.estado = EEstadoMovilidadEntrante.Cancelada

            cursor.execute("""
                UPDATE movilidad_entrante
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