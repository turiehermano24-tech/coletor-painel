# Coletor e painel de anuncios publicos

Automacao em Python que coleta itens de fontes publicas em JSON,
deduplica em SQLite, classifica por regras (categoria, preco, cidade)
e exibe os resultados num painel web Flask com filtros.

## Tecnologias
Python, Flask, SQLite, APIs HTTP/JSON, coleta agendada (cron/systemd timer).

## Como rodar
```bash
pip install flask
python app.py          # painel em http://127.0.0.1:5000
```
A coleta roda separada do painel: `coletar(url_do_feed)` grava so itens
novos, entao rodar de novo nao duplica nem reprocessa o que ja existe.
