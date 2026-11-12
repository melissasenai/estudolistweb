from flask import Flask, render_template, request, session, redirect
from database import consultar_tarefas

app = Flask(__name__)
app.secret_key = "Melissa"

# DADOS DE ACESSO DO ADMIN
ADMIN_EMAIL = "melissaoltome@gmail.com"
ADMIN_SENHA = "0000"

@app.route("/") # HomePage - Página Inicial
def home():
    if not "login" in session:
        return redirect("/login")

    # Usuário logado
    tarefas = consultar_tarefas()
    return render_template("index.html", tarefas=tarefas)



# --------------------
# Rota de login
@app.route("/login", methods=["GET","POST"]) # HomePage - Página Inicial
def login():
    if "login" in session:
        return redirect("/")
    
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email") # pegando o email que estava no form html
    senha = request.form.get("senha") # pegando a senha que está no atributo name

    if email == ADMIN_EMAIL and senha == ADMIN_SENHA:
        session["login"] = True
        return redirect("/") # redireciona para a rota
    else:
        return render_template("login.html", msgerro = "E-mail ou senha estão incoretos!")

# ---------------------
#Rota de Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

#tratamento de erro
@app.errorhandler(404)
def not_found(erro):
    return render_template("erro404.html")













if __name__ == "__main__":
    app.run(debug=True, port=5000) # host='0.0.0.0' deixa o domínio público

