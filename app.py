import os
from datetime import date
from dotenv import load_dotenv
from flask import Flask, render_template, request, session, redirect, flash
from database import (consultar_tarefas, inserir_tarefa, buscar_tarefa, concluir_tarefa, alterar_tarefa, apagar_tarefa, reabrir_tarefa)

load_dotenv()
app = Flask(__name__, static_folder="public", static_url_path="")

app.secret_key = os.environ["SECRET_KEY"]
ADMIN_EMAIL = os.environ["ADMIN_EMAIL"]
ADMIN_SENHA = os.environ["ADMIN_SENHA"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE") == "1",
)

CATEGORIAS = ["Escola", "Trabalho", "Projetos", "Pessoal", "Saúde", "Outros"]

@app.route("/adicionar", methods=["GET", "POST"])

def adicionar():
    if request.method == "GET":
        return render_template("formulario.html", categorias=CATEGORIAS, dados={}, erros={})
    
    # POST: ler o que veio do formulário
    nome_tarefa = request.form.get("nome_tarefa", "").strip()
    descricao = request.form.get("descricao", "").strip()
    categoria = request.form.get("categoria", "").strip()
    data_prazo = request.form.get("data_prazo", "")
    prioridade = request.form.get("prioridade", "")

    erros = validar_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade)
    if erros:
        return render_template("formulario.html", categorias=CATEGORIAS, dados=request.form, erros=erros)
    
    if inserir_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade):
        flash("Tarefa adicionada com sucesso!")
    else:
        flash("Não foi possível salvar. Confira a conexão com o banco.")
    return redirect("/")

@app.route("/") # HomePage - Página Inicial
def home():
    if not "login" in session:
        return redirect("/login")

    # Usuário logado
    tarefas = consultar_tarefas()
    return render_template("index.html", tarefas=tarefas)

# --------------------
# Função que confere os caampos e devolve a lsta de erros.
def validar_tarefa(nome, descricao, categoria, prazo, prioridade, prazo_atual=None):
    erros = []
    if len(nome) < 5 or len(nome) > 30 or nome.isdigit():
        erros.append("Nome: de 5 a 30 caracteres, não só números.")
    if len(descricao) > 100:
        erros.append("Descrição: no máximo 100 caracteres.")
    if len(categoria) < 5 or len(categoria) > 30 or categoria.isdigit():
        erros.append("Categoria: de 5 a 30 cracteres, não só números.")
    if prioridade not in ("ALTA", "MEDIA", "BAIXA"):
        erros.append("Prioridade inválida.")
    try:
        data = date.fromisoformat(prazo)
        if data < date.today() and prazo != prazo_atual:
            erros.append("Prazo: a data não pode ser no passado.")
    except ValueError:
        erros.append("Prazo: informe uma data válida.")
    return erros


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
    flash("Você saiu do sistema.")
    return redirect("/login")

#tratamento de erro
@app.errorhandler(404)
def not_found(erro):
    return render_template("erro404.html")

@app.route("/concluir/<int:idtarefa>", methods=["POST"])
def concluir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None or tarefa["status"] == "Concluída":
        flash("Não há o que concluír nessa tarefa")
    elif concluir_tarefa(idtarefa):
        flash("Tarefa concluída. Bom trabalho!")
    else:
        flash("Não foi possível concluír a tarefa")
    return redirect("/")

@app.route("/excluir/<int:idtarefa>", methods=["GET", "POST"])
def excluir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None:
        flash("Tarefa não encontrada.")
        return redirect("/")
    if request.method == "GET":
        return render_template("confirmar_exclusao.html", tarefa=tarefa)
    apagar_tarefa(idtarefa)
    flash("Tarefa excluída.")
    return redirect("/")

@app.route("/editar/<int:idtarefa>", methods=["GET", "POST"])
def editar(idtarefa):
    tarefa = buscar_tarefa(idtarefa)
    if tarefa is None:
        flash("Tarefa não encontrada.")
        return

    if request.method == "GET":
        return render_template("formulario.html", categorias=CATEGORIAS, dados=tarefa, erros=[])

    # POST: nome vazio mantém os campos aqui
    nome_tarefa = request.form.get("nome_tarefa", "").strip()
    nome_tarefa = nome_tarefa or tarefa["nome_tarefa"]
    descricao = request.form.get("descricao", "").strip()
    categoria = request.form.get("categoria", "").strip()
    prazo_atual = tarefa["data_prazo"].isoformat()
    data_prazo = request.form.get("data_prazo", "") or prazo_atual
    prioridade = request.form.get("prioridade", "")

    erros = validar_tarefa(nome_tarefa, descricao, categoria, data_prazo, prioridade, prazo_atual)
    if erros:
        return render_template("formulario.html", categorias=CATEGORIAS, dados=request.form, erros=erros)
    
    if alterar_tarefa(idtarefa, nome_tarefa, descricao, categoria, data_prazo, prioridade):
        flash("Tarefa atualizada.")
    else:
        flash("Não foi possível atualizar a tarefa.")
    return redirect("/")

@app.before_request
def proteger_rotas():
    publicas = ("login", "static")
    if request.endpoint not in publicas and not session.get("login"):
        return redirect("/login")
    
@app.route("/reabrir/<int:idtarefa>", methods=["POST"])
def reabrir(idtarefa):
    tarefa = buscar_tarefa(idtarefa)

    if tarefa is None:
        flash("Tarefa não encontrada.")
    elif reabrir_tarefa(idtarefa):
        flash("Tarefa reaberta com sucesso!")
    else:
        flash("Não foi possível reabrir a tarefa.")

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5000) # host='0.0.0.0' deixa o domínio público

