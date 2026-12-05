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
    
    # 3. Buscar producto por clave: inventarios.fn_buscar_producto(character)
    def buscar_producto_por_clave(self, clave: str) -> dict | None:
        self._limpiar_error()
        clave_limpia = (clave or "").strip()
        if not clave_limpia:
            self.ultimo_error = "La clave del producto es obligatoria."
            return None

        if len(clave_limpia) > 6:
            self.ultimo_error = "La clave no puede exceder 6 caracteres."
            return None

        try:
            with ConexionBD() as bd:
                with bd.obtener_conexion().cursor() as cur:
                    cur.execute(
                        """
                        SELECT clave, descripcion, precio, existencias
                        FROM inventarios.fn_buscar_producto(%s);
                        """,
                        (clave_limpia,),
                    )
                    fila = cur.fetchone()
                    if fila and fila.get("clave") is not None:
                        fila["clave"] = fila["clave"].strip()
                    return fila
        except PsycopgError as e:
            self._registrar_error_pg(e, "Error al buscar el producto.")
            return None
    
    # 4. Insertar producto: inventarios.sp_insertar_producto(char, varchar, money, int)
    def insertar_producto(self, clave: str, descripcion: str, precio, existencias) -> bool:
        self._limpiar_error()
        clave_limpia = (clave or "").strip()
        desc_limpia = (descripcion or "").strip()

        if not clave_limpia or not desc_limpia:
            self.ultimo_error = "La clave y la descripción son obligatorias."
            return False

        precio_val = 0 if precio in (None, "") else precio
        existencias_val = 0 if existencias in (None, "") else int(existencias)

        try:
            with ConexionBD() as bd:
                conn = bd.obtener_conexion()
                with conn.cursor() as cur:
                    cur.execute(
                        "CALL inventarios.sp_insertar_producto(%s, %s, %s, %s);",
                        (clave_limpia, desc_limpia, precio_val, existencias_val),
                    )
                conn.commit()
            return True
        except PsycopgError as e:
            error_pg = str(e)
            if "productos_pkey" in error_pg or "llave duplicada" in error_pg.lower() or "duplicate key" in error_pg.lower():
                self.ultimo_error = f"Ya existe un producto registrado con la clave '{clave_limpia}'."
            else:
                self._registrar_error_pg(e, "No se pudo insertar el producto.")
            return False
        except ValueError:
            self.ultimo_error = "El precio o las existencias no tienen un formato numérico válido."
            return False
    
    # 5. Modificar producto: inventarios.sp_modificar_producto(char, varchar, money, int)
    def modificar_producto(self, clave: str, descripcion: str, precio, existencias) -> bool:
        self._limpiar_error()
        clave_limpia = (clave or "").strip()
        desc_limpia = (descripcion or "").strip()

        if not clave_limpia or not desc_limpia:
            self.ultimo_error = "La clave y la descripción son obligatorias."
            return False

        try:
            precio_val = 0.0 if precio in (None, "") else float(precio)
            existencias_val = 0 if existencias in (None, "") else int(existencias)

            if precio_val < 0 or existencias_val < 0:
                self.ultimo_error = "El precio y las existencias no pueden ser negativos."
                return False

            with ConexionBD() as bd:
                conn = bd.obtener_conexion()
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CALL inventarios.sp_modificar_producto(
                            %s::character varying,
                            %s::character varying,
                            %s::money,
                            %s::integer
                        );
                        """,
                        (clave_limpia, desc_limpia, f"{precio_val:.2f}", existencias_val),
                    )
                conn.commit()
            return True
        except PsycopgError as e:
            self._registrar_error_pg(e, "No se pudo modificar el producto.")
            return False
        except ValueError:
            self.ultimo_error = "El precio o las existencias no tienen un formato válido."
            return False
    
    # 6. Eliminar producto: inventarios.sp_eliminar_producto(character)
    def eliminar_producto(self, clave: str) -> bool:
        self._limpiar_error()
        clave_limpia = (clave or "").strip().upper()

        if not clave_limpia:
            self.ultimo_error = "La clave del producto es obligatoria."
            return False

        try:
            with ConexionBD() as bd:
                conn = bd.obtener_conexion()
                with conn.cursor() as cur:
                    cur.execute(
                        "CALL inventarios.sp_eliminar_producto(%s);",
                        (clave_limpia,),
                    )
                conn.commit()
            return True
        except PsycopgError as e:
            self._registrar_error_pg(e, "No se pudo eliminar el producto.")
            return False