-- Creacion del usuario principal que utilizara el sistema en el SUPERUSER 
CREATE USER superadmin WITH PASSWORD '123' SUPERUSER;

-- Darle todos los privilegios
ALTER USER superadmin WITH SUPERUSER CREATEDB CREATEROLE REPLICATION BYPASSRLS;

-- 3 Crear la base de datos
CREATE DATABASE oripg2025;

-- Asignar la base de datos al usuario (establecerlo como propietario)
ALTER DATABASE oripg2025 OWNER TO superadmin;