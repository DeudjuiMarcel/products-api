import os
import socket

import psycopg2
from flask import Flask, jsonify

VERSION = "v1"
app = Flask(__name__)


def query(sql):
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.environ["POSTGRESQL_DATABASE"],
        user=os.environ["POSTGRESQL_USER"],
        password=os.environ["POSTGRESQL_PASSWORD"],
        connect_timeout=3,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()
    finally:
        conn.close()


@app.route("/")
def index():
    return jsonify(app="products-api", version=VERSION, pod=socket.gethostname())


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/ready")
def ready():
    try:
        query("SELECT 1")
        return jsonify(status="ready")
    except Exception as exc:
        return jsonify(status="not ready", error=str(exc)), 503


@app.route("/products")
def products():
    rows = query("SELECT id, name, price FROM products ORDER BY id")
    return jsonify(
        version=VERSION,
        pod=socket.gethostname(),
        count=len(rows),
        products=[{"id": r[0], "name": r[1], "price": float(r[2])} for r in rows],
    )
