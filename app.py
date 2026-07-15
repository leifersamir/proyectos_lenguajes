from flask import Flask, render_template, request, redirect, flash, session, make_response
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from config import *

app = Flask(__name__)

app.secret_key = "mineria_choco_2026"

app.config["MYSQL_HOST"] = MYSQL_HOST
app.config["MYSQL_USER"] = MYSQL_USER
app.config["MYSQL_PASSWORD"] = MYSQL_PASSWORD
app.config["MYSQL_DB"] = MYSQL_DB

mysql = MySQL(app)


@app.route("/")
def login():
    return render_template("login.html")

@app.route("/registro")
def registro():
    return render_template("registro.html")

@app.route("/registrar", methods=["POST"])
def registrar():

    nombre = request.form["nombre"]
    usuario = request.form["usuario"]
    correo = request.form["correo"]
    password = request.form["password"]

    password_encriptada = generate_password_hash(password)

    cursor = mysql.connection.cursor()

    # Verificar si el usuario ya existe
    cursor.execute(
        "SELECT * FROM usuarios WHERE usuario=%s",
        (usuario,)
    )

    usuario_existente = cursor.fetchone()

    if usuario_existente:

        cursor.close()

        flash("El nombre de usuario ya está registrado.", "error")

        return redirect("/registro")

    # Registrar el nuevo usuario
    cursor.execute("""
        INSERT INTO usuarios(nombre, usuario, correo, contraseña)
        VALUES (%s, %s, %s, %s)
    """, (nombre, usuario, correo, password_encriptada))

    mysql.connection.commit()

    cursor.close()
    
    flash("Usuario registrado correctamente. Ya puedes iniciar sesión.", "success")
    
    return redirect("/")
@app.route("/validar_login", methods=["POST"])
def validar_login():

    usuario = request.form["usuario"]
    password = request.form["password"]

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM usuarios WHERE usuario=%s",
        (usuario,)
    )

    usuario_encontrado = cursor.fetchone()

    cursor.close()

    if usuario_encontrado and check_password_hash(usuario_encontrado[4], password):

        session["usuario"] = usuario_encontrado[2]
        session["nombre"] = usuario_encontrado[1]

        return redirect("/home")

    flash("Usuario o contraseña incorrectos.", "error")

    return redirect("/")

@app.route("/home")
def home():

    if "usuario" not in session:
        return redirect("/")

    response = make_response(
    render_template(
        "index.html",
        nombre=session["nombre"]
    )
)
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response



@app.route("/editar/<int:id>")
def editar(id):

    if "usuario" not in session:
        return redirect("/")

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM usuarios WHERE id=%s",
        (id,)
    )

    usuario = cursor.fetchone()

    cursor.close()

    return render_template(
        "editar.html",
        usuario=usuario
    )
@app.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):

    if "usuario" not in session:
        return redirect("/")

    nombre = request.form["nombre"]
    usuario = request.form["usuario"]
    correo = request.form["correo"]

    cursor = mysql.connection.cursor()

    cursor.execute("""
        UPDATE usuarios
        SET nombre=%s,
            usuario=%s,
            correo=%s
        WHERE id=%s
    """, (nombre, usuario, correo, id))

    mysql.connection.commit()

    cursor.close()

    flash("Usuario actualizado correctamente.", "success")

    return redirect("/usuarios")
@app.route("/eliminar/<int:id>")
def eliminar(id):

    if "usuario" not in session:
        return redirect("/")

    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM usuarios WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    cursor.close()

    flash("Usuario eliminado correctamente.", "success")

    return redirect("/usuarios")

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

@app.route("/probar")
def probar():

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM usuarios")

    datos = cursor.fetchall()

    cursor.close()

    return str(datos)

@app.after_request
def add_header(response):

    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response



if __name__ == "__main__":
    app.run(debug=True)