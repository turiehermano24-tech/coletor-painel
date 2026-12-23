"""Painel web de monitoramento de anuncios publicos.

Coleta itens de fontes publicas, deduplica, classifica por regras e
exibe num painel Flask com filtros. Versao generica de estudo.
"""
import json, sqlite3, urllib.request
from datetime import datetime, timezone
from flask import Flask, jsonify, request

DB = "dados.db"
app = Flask(__name__)

def db():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS itens(
        id TEXT PRIMARY KEY, titulo TEXT, categoria TEXT, cidade TEXT,
        preco REAL, url TEXT, visto_em TEXT, score INTEGER)""")
    return con

def score(item):
    """Regras simples: categoria de interesse + preco + recencia."""
    s = 0
    if item.get("categoria") in {"eletronicos", "veiculos"}: s += 40
    if item.get("preco") and item["preco"] < 5000: s += 30
    if item.get("cidade"): s += 30
    return s

def coletar(fonte_url):
    """Busca um feed JSON publico e grava apenas itens novos."""
    with urllib.request.urlopen(fonte_url, timeout=30) as r:
        itens = json.load(r)
    con, novos = db(), 0
    for it in itens:
        cur = con.execute("INSERT OR IGNORE INTO itens VALUES (?,?,?,?,?,?,?,?)",
            (str(it["id"]), it.get("titulo",""), it.get("categoria",""),
             it.get("cidade",""), it.get("preco"), it.get("url",""),
             datetime.now(timezone.utc).isoformat(), score(it)))
        novos += cur.rowcount
    con.commit(); con.close()
    return novos

@app.route("/api/itens")
def listar():
    categoria = request.args.get("categoria")
    con = db()
    q = "SELECT * FROM itens"
    args = []
    if categoria:
        q += " WHERE categoria=?"; args.append(categoria)
    q += " ORDER BY score DESC LIMIT 100"
    rows = [dict(r) for r in con.execute(q, args)]
    con.close()
    return jsonify(rows)

@app.route("/")
def index():
    return "<h1>Monitor de anuncios</h1><p>Veja /api/itens</p>"

if __name__ == "__main__":
    db().close()
    app.run(host="127.0.0.1", port=5000)
