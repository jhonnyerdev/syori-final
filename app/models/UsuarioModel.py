from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Union
import psycopg2.extras
from app.models.Enumerations import ERol, EUEstado
from app.services import Bcrypt_password, PostgresqlConexion

class Usuario(BaseModel):
    id:Optional[int] = None
    email: EmailStr
    password: str
    estado: EUEstado
    rol: ERol
    
    @staticmethod
    def obtener_por_id(id: int) -> Optional["Usuario"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("SELECT * FROM usuario WHERE id = %s;", (id,))
            row = cursor.fetchone()
            if row:
                return  Usuario(
                    id=row["id"],
                    email=row["email"],
                    password=row["password"],
                    estado=EUEstado(row["estado"]),
                    rol = ERol(row["id_rol"])
                )
            return None
        except Exception as e:
            raise Exception(f"Error al obtener usuario: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def obtener_todos(cantidad,pagina) -> List[dict]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT id, email,estado, id_rol FROM usuario where id_rol>2 LIMIT %s OFFSET ((%s - 1) * %s);",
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
    def obtener_por_email(email: str) -> Optional["Usuario"]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("""
                SELECT id, email, password, estado, id_rol
                FROM usuario
                WHERE email = %s;
            """, (email,))
            row = cursor.fetchone()
            if row:
                usuario = Usuario(
                    id=row["id"],
                    email=row["email"],
                    password=row["password"],
                    estado=EUEstado(row["estado"]),
                    rol=ERol(row["id_rol"])
                )
                return usuario
            return None
        except Exception as e:
            raise Exception(f"Error al obtener usuario: {str(e)}")
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    @staticmethod
    def create(usuario: "Usuario") -> List[Union[bool, str]]:
        conn = None
        try:
            # Validar con Pydantic
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Verificar si el usuario ya existe
            cursor.execute("""
                SELECT id FROM usuario 
                WHERE id = %s OR email = %s
            """, (usuario.id, usuario.email))

            if cursor.fetchone():
                return [False, "Id o email ya está en uso"]

            # Hashear la contraseña
            password_hash = Bcrypt_password.encriptarPassword(usuario.password)

            # Insertar en la base de datos
            cursor.execute("""
                INSERT INTO usuario (email, password, estado,id_rol) 
                VALUES (%s, %s,%s, %s)
            """, (
                usuario.email,
                password_hash,
                usuario.estado.value,
                usuario.rol.value
            ))

            conn.commit()
            return [True, ""]
        except Exception as e:
            print("Error al crear el usuario:", e)
            return [False, str(e)]
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

 
    def modificarPassword(self,anterior_password:str,nueva_password: str) -> List[Union[bool, str]]:
        conn = None
        try:
            if ( not Bcrypt_password.verificarPassword(anterior_password, self.password)):
                return [False, "Contraseña no valida"]
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

            # Hashear la nueva contraseña
            password_hash = Bcrypt_password.encriptarPassword(nueva_password)

            # Actualizar la contraseña en la base de datos
            cursor.execute("""
                UPDATE usuario 
                SET password = %s 
                WHERE id = %s;
            """, (password_hash, self.id))

            conn.commit()

            if cursor.rowcount > 0:
                return [True, "Contraseña actualizada correctamente"]
            else:
                return [False, "Usuario no encontrado"]

        except Exception as e:
            print(f"Error al modificar contraseña: {str(e)}")
            return [False, str(e)]
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)


    def delete(self) -> bool:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute("DELETE FROM usuario WHERE id = %s;", (self.id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error al eliminar usuario: {str(e)}")
            return False
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)

    def iniciarSesion(self, password: str):
        try:          
            if Bcrypt_password.verificarPassword(password, self.password):
                return True
            return False
            
        except Exception as e:
            return [False,str(e)]

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "estado":self.estado.value,
            "rol": self.rol.name}
    
    @classmethod
    def from_dict(cls, data: dict) -> "Usuario":
        return cls(**data)

    def cambiarEstado(self) -> List[Union[bool, str]]:
        conn = None
        try:
            conn = PostgresqlConexion.Postgresql.open()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)


            if self.estado == EUEstado.Habilitado:
                self.estado = EUEstado.Inhabilitado
            else:
                 self.estado = EUEstado.Habilitado

            # Actualizar la contraseña en la base de datos
            cursor.execute("""
                UPDATE usuario 
                SET estado = %s 
                WHERE id = %s;
            """, (self.estado.value, self.id))

            conn.commit()

            if cursor.rowcount > 0:
                return [True, "Estado actualizado correctamente"]
            else:
                return [False, "Usuario no encontrado"]

        except Exception as e:
            print(f"Error al modificar estado: {str(e)}")
            return [False, str(e)]
        finally:
            if conn:
                PostgresqlConexion.Postgresql.close(conn)
    ################################## VALIDACION DE LOS ATRIBUTOS ############################
    
    @field_validator('id')
    def validar_id(cls, i:str):
        if i <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        return i
        
    @field_validator('email')
    def validar_dominio_email(cls, value: EmailStr):
        dominio_requerido = "@udi.edu.co"
        if not value.endswith(dominio_requerido):
            raise ValueError(f"El email debe pertenecer al dominio '{dominio_requerido}'")
        return value

    @field_validator('rol')
    def validar_rol(cls, id_rol):
        if (ERol(id_rol)):
            return ERol(id_rol)
        raise ValueError(f"Rol no válido")

    @field_validator('estado')
    def validar_estado(cls, estado):
        if (EUEstado(estado)):
            return EUEstado(estado)
        raise ValueError(f"Estado no válido")