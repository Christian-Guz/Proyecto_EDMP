import os
from functools import wraps
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session, flash
from modelo.dao.inventario_dao import InventarioDAO

app = Flask(__name__)
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-productcontrol")

dao = InventarioDAO()


def login_requerido(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if not session.get("usuario_autenticado") or not session.get("usuario"):
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorada


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nickname = (request.form.get("nickname") or "").strip()
        password = request.form.get("password", "")

        usuario = dao.autenticar_usuario(nickname, password)
        if usuario:
            session.clear()
            session["usuario_autenticado"] = True
            session["usuario"] = usuario["nickname"]
            session["nombre"] = usuario["nombre"]
            next_url = request.args.get("next") or ""
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("home"))

        return render_template(
            "login.html",
            titulo="Login",
            error="El usuario o la contraseña no son correctos",
            nickname=nickname,
        )

    return render_template("login.html", titulo="Login")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/home")
@login_requerido
def home():
    return render_template("index.html", titulo="Home")


@app.route("/productos")
@login_requerido
def productos():
    lista_productos = dao.obtener_productos()
    return render_template("productos.html", titulo="Productos", productos=lista_productos)


@app.route("/producto_nuevo", methods=["GET", "POST"])
@login_requerido
def producto_nuevo():
    if request.method == "POST":
        clave = request.form.get("clave", "")
        descripcion = request.form.get("descripcion", "")
        precio = request.form.get("precio", "")
        existencias = request.form.get("existencias", "")

        if dao.insertar_producto(clave, descripcion, precio, existencias):
            flash("Producto agregado correctamente.", "success")
            return redirect(url_for("producto_nuevo"))

        flash(dao.ultimo_error or "No se pudo agregar el producto.", "danger")

    return render_template("producto_nuevo.html", titulo="Producto Nuevo")


@app.route("/consultar_editar", methods=["GET", "POST"])
@login_requerido
def consultar_editar():
    clave_buscada = (request.values.get("clave") or "").strip()
    producto = None
    error_busqueda = None

    if request.method == "POST" and request.form.get("accion") == "guardar":
        clave_fija = (request.form.get("clave") or "").strip()
        descripcion = request.form.get("descripcion", "")
        precio = request.form.get("precio", "")
        existencias = request.form.get("existencias", "")

        if dao.modificar_producto(clave_fija, descripcion, precio, existencias):
            flash("Producto actualizado correctamente.", "success")
            clave_buscada = clave_fija
            producto = dao.buscar_producto_por_clave(clave_buscada)
        else:
            flash(dao.ultimo_error or "No se pudo actualizar el producto.", "danger")
            clave_buscada = clave_fija
            producto = dao.buscar_producto_por_clave(clave_fija)

    elif clave_buscada:
        producto = dao.buscar_producto_por_clave(clave_buscada)
        if not producto:
            error_busqueda = "Producto no encontrado"

    return render_template(
        "consultar_editar.html",
        titulo="Consultar_Editar",
        clave_buscada=clave_buscada,
        producto=producto,
        error_busqueda=error_busqueda,
    )


@app.route("/eliminar_producto", methods=["GET", "POST"])
@login_requerido
def eliminar():
    clave_buscada = (request.values.get("clave") or "").strip()
    producto = None
    error_busqueda = None

    if request.method == "POST" and request.form.get("accion") == "eliminar":
        clave_a_eliminar = (request.form.get("clave") or "").strip()
        if dao.eliminar_producto(clave_a_eliminar):
            flash("Producto eliminado correctamente.", "success")
            return redirect(url_for("eliminar"))

        error_busqueda = dao.ultimo_error or "No se pudo eliminar el producto."
        producto = dao.buscar_producto_por_clave(clave_a_eliminar)

    elif clave_buscada:
        producto = dao.buscar_producto_por_clave(clave_buscada)
        if not producto:
            error_busqueda = "Producto no encontrado"

    return render_template(
        "eliminar.html",
        titulo="Eliminar_Producto",
        clave_buscada=clave_buscada,
        producto=producto,
        error_busqueda=error_busqueda,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5020, host="0.0.0.0")