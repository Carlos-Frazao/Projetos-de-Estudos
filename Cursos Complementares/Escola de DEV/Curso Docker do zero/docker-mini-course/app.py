import os

from flask import Flask, render_template_string

app = Flask(__name__)

# A página que aparece no navegador (HTML + CSS, em azul e branco)
PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>mini-curso-docker</title>
  <style>
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #1D63ED;
      font-family: sans-serif;
    }
    .marca {
      position: fixed;
      top: 20px;
      left: 24px;
      color: white;
      font-weight: bold;
    }
    .cartao {
      background: white;
      color: #1D63ED;
      border-radius: 16px;
      padding: 40px 72px;
      text-align: center;
    }
    .numero { font-size: 96px; font-weight: bold; margin: 0; }
    .texto { font-size: 20px; margin: 0; }
  </style>
</head>
<body>
  <div class="marca">mini-curso-docker</div>
  <div class="cartao">
    {% if total is none %}
    <p class="numero">-</p>
    <p class="texto">sem banco de dados conectado</p>
    {% else %}
    <p class="numero">{{ total }}</p>
    <p class="texto">visita(s)</p>
    {% endif %}
  </div>
</body>
</html>"""

def tem_banco():
    # O banco só é usado se a senha dele foi informada numa variável de ambiente
    return "POSTGRES_PASSWORD" in os.environ

def registrar_visita():
    import psycopg

    # "db" é o nome do serviço no compose.yaml: o DNS interno do Docker resolve
    with psycopg.connect(host="db", user="postgres", password=os.environ["POSTGRES_PASSWORD"]) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS visitas (id SERIAL PRIMARY KEY)")
        conn.execute("INSERT INTO visitas DEFAULT VALUES")
        return conn.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]

# Para o navegador: a página azul e branca
@app.route("/")
def inicio():
    total = registrar_visita() if tem_banco() else None
    return render_template_string(PAGINA, total=total)

# Para o terminal (curl): só uma linha de texto
@app.route("/api")
def api():
    if not tem_banco():
        return "Olá! O site está no ar, mas ainda sem banco de dados conectado.\n"
    return f"Olá! Esta página já foi visitada {registrar_visita()} vez(es).\n"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
