import os
import psycopg
from psycopg import OperationalError
from psycopg.rows import dict_row
from pathlib import Path
from dotenv import load_dotenv


class ConexionBD:
    def __init__(self):
        self.conexion = None
        self.ultimo_error = None

    def conectar(self) -> bool:
        self.ultimo_error = None
        try:
            ruta_base = Path(__file__).resolve().parents[2]
            load_dotenv(ruta_base / ".env", override=True)

            host = os.environ["DB_HOST"].strip()
            port = os.environ.get("DB_PORT", "5432").strip()
            dbname = os.environ["DB_NAME"].strip()
            user = os.environ["DB_USER"].strip()
            password = os.environ["DB_PASSWORD"]

            self.conexion = psycopg.connect(
                host=host,
                port=int(port),
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=3,
                row_factory=dict_row,
            )
            return True

        except KeyError as e:
            self.ultimo_error = f"Falta la variable de entorno {e} en el archivo .env."
            return False
        except ValueError:
            self.ultimo_error = "El puerto DB_PORT en .env no es un número válido."
            return False
        except OperationalError as e:
            self.ultimo_error = f"No se pudo conectar o autenticar en PostgreSQL: {e}"
            return False
        except Exception as e:
            self.ultimo_error = f"Error inesperado al conectar: {e}"
            return False

    def desconectar(self):
        if self.conexion:
            try:
                self.conexion.close()
            finally:
                self.conexion = None

    def obtener_conexion(self):
        return self.conexion

    def obtener_ultimo_error(self) -> str:
        return self.ultimo_error or "Error desconocido al conectar a la base de datos."

    def __enter__(self):
        if not self.conectar():
            raise OperationalError(self.obtener_ultimo_error())
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conexion:
            if exc_type is not None:
                self.conexion.rollback()
            self.desconectar()
        return False