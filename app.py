from flask import Flask, render_template, request, redirect, url_for, flash, Response
import sqlite3
import csv
import io
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "sistema_escolar.db"

app = Flask(__name__)
app.secret_key = "troque-esta-chave-antes-de-publicar"

def conectar():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db

def inicializar_banco():
    with conectar() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS alunos (
                id INTEGER PRIMARY KEY,
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL CHECK (idade BETWEEN 1 AND 120),
                turma TEXT NOT NULL,
                nota REAL NOT NULL CHECK (nota BETWEEN 0 AND 10),
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_alunos_nome ON alunos(nome)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_alunos_turma ON alunos(turma)")

def validar(dados):
    try:
        aluno_id = int(dados.get("id", "").strip())
        idade = int(dados.get("idade", "").strip())
        nota = float(dados.get("nota", "").strip().replace(",", "."))
    except (ValueError, AttributeError):
        raise ValueError("ID, idade e nota precisam ser números válidos.")

    nome = dados.get("nome", "").strip()
    turma = dados.get("turma", "").strip()

    if aluno_id < 0:
        raise ValueError("O ID não pode ser negativo.")
    if not nome or len(nome) > 100:
        raise ValueError("Informe um nome com até 100 caracteres.")
    if not turma or len(turma) > 40:
        raise ValueError("Informe uma turma com até 40 caracteres.")
    if not 1 <= idade <= 120:
        raise ValueError("A idade deve estar entre 1 e 120.")
    if not 0 <= nota <= 10:
        raise ValueError("A nota deve estar entre 0 e 10.")

    return (aluno_id, nome, idade, turma, nota)

@app.route("/")
def dashboard():
    termo = request.args.get("q", "").strip()
    turma = request.args.get("turma", "").strip()
    with conectar() as db:
        total = db.execute("SELECT COUNT(*) FROM alunos").fetchone()[0]
        media = db.execute("SELECT AVG(nota) FROM alunos").fetchone()[0] or 0
        aprovados = db.execute("SELECT COUNT(*) FROM alunos WHERE nota >= 6").fetchone()[0]
        turmas = [r["turma"] for r in db.execute(
            "SELECT DISTINCT turma FROM alunos ORDER BY turma"
        ).fetchall()]

        sql = "SELECT * FROM alunos WHERE 1=1"
        params = []
        if termo:
            sql += " AND (CAST(id AS TEXT) LIKE ? OR nome LIKE ?)"
            params.extend([f"%{termo}%", f"%{termo}%"])
        if turma:
            sql += " AND turma = ?"
            params.append(turma)
        sql += " ORDER BY nome COLLATE NOCASE"
        alunos = db.execute(sql, params).fetchall()

    return render_template(
        "index.html", alunos=alunos, total=total, media=media,
        aprovados=aprovados, turmas=turmas, q=termo, turma_selecionada=turma
    )

@app.route("/alunos/novo", methods=["GET", "POST"])
def novo_aluno():
    if request.method == "POST":
        try:
            valores = validar(request.form)
            with conectar() as db:
                db.execute("""
                    INSERT INTO alunos (id, nome, idade, turma, nota)
                    VALUES (?, ?, ?, ?, ?)
                """, valores)
            flash("Aluno cadastrado com sucesso.", "success")
            return redirect(url_for("dashboard"))
        except sqlite3.IntegrityError:
            flash("Já existe um aluno com esse ID.", "error")
        except ValueError as erro:
            flash(str(erro), "error")
    return render_template("form.html", aluno=None, titulo="Cadastrar aluno")

@app.route("/alunos/<int:aluno_id>/editar", methods=["GET", "POST"])
def editar_aluno(aluno_id):
    with conectar() as db:
        aluno = db.execute("SELECT * FROM alunos WHERE id = ?", (aluno_id,)).fetchone()
    if aluno is None:
        flash("Aluno não encontrado.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        try:
            valores = validar(request.form)
            if valores[0] != aluno_id:
                raise ValueError("O ID do aluno não pode ser alterado.")
            with conectar() as db:
                db.execute("""
                    UPDATE alunos
                    SET nome=?, idade=?, turma=?, nota=?, atualizado_em=CURRENT_TIMESTAMP
                    WHERE id=?
                """, (valores[1], valores[2], valores[3], valores[4], aluno_id))
            flash("Cadastro atualizado com sucesso.", "success")
            return redirect(url_for("dashboard"))
        except ValueError as erro:
            flash(str(erro), "error")
    return render_template("form.html", aluno=aluno, titulo="Editar aluno")

@app.post("/alunos/<int:aluno_id>/excluir")
def excluir_aluno(aluno_id):
    with conectar() as db:
        cursor = db.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
    if cursor.rowcount:
        flash("Aluno removido.", "success")
    else:
        flash("Aluno não encontrado.", "error")
    return redirect(url_for("dashboard"))

@app.route("/exportar")
def exportar_csv():
    with conectar() as db:
        alunos = db.execute(
            "SELECT id, nome, idade, turma, nota, criado_em FROM alunos ORDER BY nome"
        ).fetchall()
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(["ID", "Nome", "Idade", "Turma", "Nota", "Cadastrado em"])
    for a in alunos:
        writer.writerow([a["id"], a["nome"], a["idade"], a["turma"],
                         f'{a["nota"]:.2f}'.replace(".", ","), a["criado_em"]])
    return Response(
        "\ufeff" + buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=relatorio_alunos.csv"}
    )

@app.errorhandler(404)
def pagina_nao_encontrada(_):
    return render_template("404.html"), 404

inicializar_banco()

if __name__ == "__main__":
    # Disponível somente no computador local por padrão.
    app.run(host="127.0.0.1", port=5000, debug=False)
