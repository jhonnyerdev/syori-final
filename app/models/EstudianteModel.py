import re
from typing import List, Optional
import psycopg2
from pydantic import field_validator
from app.models.Enumerations import ERol, ESede
from app.models.UsuarioModel import Usuario
from app.models.ProgramaAcademicoModel import ProgramaAcademico
from app.services import Bcrypt_password, PostgresqlConexion

class Estudiante(Usuario):
    identificacion: Optional[int] = None
    nombres:str
    apellidos:str
    direccion: Optional[str] = None
    celular: Optional[str] = None
    celular_emergencia: Optional[str] = None
    sede: Optional[ESede] = None
    programa_academico: Optional[ProgramaAcademico] = None 

    @staticmethod
    def obtener_estudiante_por_id(identificacion: int) -> Optional["Estudiante"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("""
                SELECT  
                    us.id, us.email, us.password, us.estado, us.id_rol,
                    es.identificacion, es.nombres, es.apellidos, 
                    es.direccion, es.celular, es.celular_emergencia, 
                    es.id_sede, es.id_programa_academico
                FROM estudiante es
                JOIN usuario us ON es.id_usuario = us.id
                WHERE es.identificacion = %s;
            """, (identificacion,))

            row = cursor.fetchone()
            if row:
                # Manejar sede opcional
                sede = ESede(row["id_sede"]) if row["id_sede"] is not None else None

                # Manejar programa_academico opcional
                programa_academico = ProgramaAcademico.obtener_por_id(row["id_programa_academico"]) \
                    if row["id_programa_academico"] is not None else None

                return Estudiante(
                    id=row["id"],
                    identificacion=row["identificacion"],
                    nombres=row["nombres"],
                    apellidos=row["apellidos"],
                    direccion=row["direccion"],
                    celular=row["celular"],
                    celular_emergencia=row["celular_emergencia"],
                    sede=sede,
                    programa_academico=programa_academico,
                    email=row["email"],
                    password=row["password"],
                    estado=row["estado"],
                    rol=ERol(row["id_rol"])
                )
            return None
        except Exception as e:
            raise Exception(f"Error al obtener estudiante: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def obtener_estudiante_por_ide(id: int) -> Optional["Estudiante"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("""
                SELECT  
                    us.id, us.email, us.password, us.estado, us.id_rol,
                    es.identificacion, es.nombres, es.apellidos, 
                    es.direccion, es.celular, es.celular_emergencia, 
                    es.id_sede, es.id_programa_academico
                FROM estudiante es
                JOIN usuario us ON es.id_usuario = us.id
                WHERE es.id_usuario = %s;
            """, (id,))

            row = cursor.fetchone()
            if row:
                # Manejar sede opcional
                sede = ESede(row["id_sede"]) if row["id_sede"] is not None else None

                # Manejar programa_academico opcional
                programa_academico = ProgramaAcademico.obtener_por_id(row["id_programa_academico"]) \
                    if row["id_programa_academico"] is not None else None

                return Estudiante(
                    id=row["id"],
                    identificacion=row["identificacion"],
                    nombres=row["nombres"],
                    apellidos=row["apellidos"],
                    direccion=row["direccion"],
                    celular=row["celular"],
                    celular_emergencia=row["celular_emergencia"],
                    sede=sede,
                    programa_academico=programa_academico,
                    email=row["email"],
                    password=row["password"],
                    estado=row["estado"],
                    rol=ERol(row["id_rol"])
                )
            return None
        except Exception as e:
            raise Exception(f"Error al obtener estudiante: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)
    @staticmethod
    def obtener_todos_estudiante(cantidad,pagina) -> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                """
                SELECT  
                     es.identificacion, us.email, us.estado, us.id_rol,
                    es.nombres, es.apellidos, 
                    es.direccion, es.celular, es.celular_emergencia, 
                    es.id_sede, es.id_programa_academico
                FROM estudiante es
                    JOIN usuario us ON es.id_usuario = us.id
                WHERE id_rol=2 LIMIT %s OFFSET ((%s - 1) * %s);""",
                (cantidad,pagina,cantidad)
            )
            usuarios = cursor.fetchall()
            cursor.execute("select COUNT(*)  FROM usuario where id_rol>2;")
            registrados = cursor.fetchone()
            return [registrados["count"],usuarios]
        except Exception as e:
            raise Exception(f"Error al obtener usuarios: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def create_estudiante(estudiante_data: "Estudiante") -> "Estudiante":
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            with conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                    # Verificar si el usuario ya existe por email
                    cursor.execute("SELECT id FROM usuario WHERE email = %s", (estudiante_data.email,))
                    if cursor.fetchone():
                        raise ValueError("El usuario con este email ya existe")

                    # Verificar si el estudiante ya existe por identificación
                    cursor.execute("SELECT identificacion FROM estudiante WHERE identificacion = %s", (estudiante_data.identificacion,))
                    if cursor.fetchone():
                        raise ValueError("El estudiante con esta identificación ya existe")

                    # 1. Insertar en la tabla usuario
                    cursor.execute(
                        """INSERT INTO usuario (email, password, estado, id_rol) 
                           VALUES (%s, %s, %s, %s) RETURNING id""",
                        (estudiante_data.email, Bcrypt_password.encriptarPassword(estudiante_data.password), 
                         estudiante_data.estado.value, estudiante_data.rol.value)
                    )
                    usuario_result = cursor.fetchone()
                    estudiante_data.id = usuario_result["id"]

                    # 2. Insertar en la tabla estudiante
                    cursor.execute(
                        """INSERT INTO estudiante 
                           (identificacion, nombres, apellidos, id_usuario) 
                           VALUES (%s, %s, %s, %s)""",
                        (estudiante_data.identificacion,
                         estudiante_data.nombres, 
                         estudiante_data.apellidos,
                         estudiante_data.id)
                    )

            return estudiante_data  # Si todo salió bien, se retorna

        except ValueError as ve:
            raise ve
        except Exception as e:
            raise Exception(f"Error al crear usuario y estudiante: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def delete_estudiante(self) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            with conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                    # Verificar si el estudiante existe
                    cursor.execute(
                        """SELECT id_usuario FROM estudiante WHERE identificacion = %s""",
                        (self.identificacion,)
                    )
                    result = cursor.fetchone()
                    if not result:
                        raise ValueError("El estudiante con esta identificación no existe")

                    id_usuario = result["id_usuario"]

                    # Eliminar primero de la tabla estudiante
                    cursor.execute(
                        """DELETE FROM estudiante WHERE identificacion = %s""",
                        (self.identificacion,)
                    )
                    # Luego eliminar de la tabla usuario
                    cursor.execute(
                        """DELETE FROM usuario WHERE id = %s""",
                        (id_usuario,)
                    )
                    return True

        except ValueError as ve:
            raise ve
        except Exception as e:
            raise Exception(f"Error al eliminar el estudiante: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def actualizar(estudiante: "Estudiante") -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            with conn:
                with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                    # Verificar si el estudiante existe
                    cursor.execute(
                        """SELECT id_usuario FROM estudiante WHERE identificacion = %s""",
                        (estudiante.identificacion,)
                    )
                    result = cursor.fetchone()
                    if not result:
                        raise ValueError("El estudiante con esta identificación no existe")

                    id_usuario = result["id_usuario"]

                    # Obtener IDs para sede y programa académico (manejar valores None)
                    id_sede = estudiante.sede.value if estudiante.sede else None
                    id_programa = estudiante.programa_academico.id if estudiante.programa_academico else None

                    # 1. Actualizar la tabla usuario
                    cursor.execute(
                        """UPDATE usuario 
                           SET email = %s, password = %s, estado = %s, id_rol = %s
                           WHERE id = %s""",
                        (estudiante.email, 
                         estudiante.password,  # Ya debería estar encriptada si viene del objeto
                         estudiante.estado.value, 
                         estudiante.rol.value,
                         id_usuario)
                    )

                    # 2. Actualizar la tabla estudiante
                    cursor.execute(
                        """UPDATE estudiante 
                           SET nombres = %s, apellidos = %s, direccion = %s, 
                               celular = %s, celular_emergencia = %s, id_sede = %s, 
                               id_programa_academico = %s
                           WHERE identificacion = %s""",
                        (estudiante.nombres,
                         estudiante.apellidos,
                         estudiante.direccion,
                         estudiante.celular,
                         estudiante.celular_emergencia,
                         id_sede,
                         id_programa,
                         estudiante.identificacion)
                    )

                    return True

        except ValueError as ve:
            raise ve
        except Exception as e:
            raise Exception(f"Error al actualizar el estudiante: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def to_dict_estudiante(self):
        
        return {
            "id": self.id,
            "identificacion": self.identificacion,
            "nombres": self.nombres,
            "apellidos":self.apellidos,
            "email": self.email,
            "estado":self.estado.value,
            "rol": self.rol.name,
            "direccion": self.direccion if self.direccion else "",
            "celular":self.celular if self.celular else "",
            "celular_emergencia": self.celular_emergencia if self.celular_emergencia else "", 
            "sede": self.sede.value if self.sede else "",
            "programa": self.programa_academico.id if self.programa_academico else "",
            }
    
    @field_validator('nombres')
    def validar_nombres(cls, n: str):
        # Permitimos letras, espacios, comas y letras con tildes (á, é, í, ó, ú)
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚ\s,]+$', n):
            raise ValueError('Los nombres solo pueden contener letras, comas, espacios y tildes.')
        return n.lower()

    @field_validator('apellidos')
    def validar_apellido(cls, a: str):
        # Permitimos letras, espacios, comas y letras con tildes (á, é, í, ó, ú)
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚ\s,]+$', a):
            raise ValueError('Los apellidos solo pueden contener letras, comas, espacios y tildes.')
        return a.lower()