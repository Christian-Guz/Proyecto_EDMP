from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def login():
    return render_template('login.html', titulo="Login")

@app.route('/home')
def home():
    return render_template('index.html', titulo="Home")

@app.route('/productos')
def productos():
    return render_template('productos.html', titulo="Productos")

@app.route('/producto_nuevo')
def producto_nuevo():
    return render_template('producto_nuevo.html', titulo="Producto Nuevo")

@app.route('/consultar_editar')
def consultar_editar():
    return render_template('consultar_editar.html', titulo="Consultar_Editar")

@app.route('/eliminar_producto')
def eliminar():
    return render_template('eliminar.html', titulo="Eliminar_Producto")

if __name__ == '__main__':
    app.run(debug=True, port=5020, host="0.0.0.0")