from psycopg import Error as PsycopgError
from modelo.conexion.conexionbd import ConexionBD


class InventarioDAO:
    def __init__(self):
        self.ultimo_error = None

    def _limpiar_error(self):
        self.ultimo_error = None

    def _registrar_error_pg(self, exc: Exception, fallback: str):
        mensaje = getattr(exc, "diag", None) and getattr(exc.diag, "message_primary", None)
        self.ultimo_error = mensaje or str(exc) or fallback

    # 1. Autenticación: mantenimiento.fn_encontrar_usuario(varchar, varchar)
    def autenticar_usuario(self, nickname: str, password: str) -> dict | None:
        self._limpiar_error()
        nick = (nickname or "").strip()
        clave_acceso = password or ""

        if not nick or not clave_acceso:
            self.ultimo_error = "El usuario o la contraseña no son correctos"
            return None

        try:
            with ConexionBD() as bd:
                with bd.obtener_conexion().cursor() as cur:
                    cur.execute(
                        "SELECT nickname, nombre FROM mantenimiento.fn_encontrar_usuario(%s, %s);",
                        (nick, clave_acceso),
                    )
                    return cur.fetchone()
        except PsycopgError as e:
            self._registrar_error_pg(e, "El usuario o la contraseña no son correctos")
            return None

        # 2. Listado directo de inventarios.productos
        def obtener_productos(self) -> list[dict]:
            self._limpiar_error()
            try:
                with ConexionBD() as bd:
                    with bd.obtener_conexion().cursor() as cur:
                        cur.execute(
                            """
                            SELECT clave, descripcion, precio, existencias
                            FROM inventarios.productos
                            ORDER BY clave ASC;
                            """
                        )
                        return cur.fetchall()
            except PsycopgError as e:
                self._registrar_error_pg(e, "Error al consultar los productos.")
                return []

    