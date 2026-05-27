from flask import Flask, jsonify, request
import psycopg2
import os
import redis
import time

app = Flask(__name__)

def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "todo"),
        user=os.environ.get("DB_USER", "todo"),
        password=os.environ.get("DB_PASSWORD", "todo"),
        connect_timeout=2,
    )

def get_redis():
    return redis.Redis(
        host=os.environ.get("REDIS_HOST", "redis"),
        port=int(os.environ.get("REDIS_PORT", "6379")),
        socket_connect_timeout=2,
        socket_timeout=2,
        decode_responses=True,
    )

def init_db():
    last_error = None
    for _ in range(30):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)
            conn.commit()
            conn.close()
            return
        except psycopg2.OperationalError as exc:
            last_error = exc
            time.sleep(1)
    raise last_error

init_db()

@app.route("/api/todos", methods=["GET"])
def list_todos():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, done FROM todos ORDER BY id")
    todos = [{"id": r[0], "title": r[1], "done": r[2]} for r in cur.fetchall()]
    conn.close()
    return jsonify(todos)

@app.route("/api/todos", methods=["POST"])
def add_todo():
    data = request.get_json()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO todos (title) VALUES (%s) RETURNING id, title, done", (data["title"],))
    r = cur.fetchone()
    conn.commit()
    conn.close()
    return jsonify({"id": r[0], "title": r[1], "done": r[2]}), 201

@app.route("/api/todos/<int:todo_id>", methods=["PATCH"])
def toggle_todo(todo_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE todos SET done = NOT done WHERE id = %s RETURNING id, title, done", (todo_id,))
    r = cur.fetchone()
    conn.commit()
    conn.close()
    if not r:
        return jsonify({"error": "not found"}), 404
    return jsonify({"id": r[0], "title": r[1], "done": r[2]})

@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
    conn.commit()
    conn.close()
    return "", 204

@app.route("/api/health", methods=["GET"])
def health():
    services = {
        "backend": {"ok": True},
        "db": {"ok": False},
        "redis": {"ok": False},
    }

    db_conn = None
    redis_client = None
    try:
        db_conn = get_db()
        cur = db_conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        services["db"]["ok"] = True
    except psycopg2.Error as exc:
        services["db"]["error"] = str(exc)
    finally:
        if db_conn is not None:
            db_conn.close()

    try:
        redis_client = get_redis()
        services["redis"]["ok"] = bool(redis_client.ping())
    except (redis.RedisError, OSError) as exc:
        services["redis"]["error"] = str(exc)
    finally:
        if redis_client is not None:
            redis_client.close()

    all_ok = all(service["ok"] for service in services.values())
    return jsonify({"ok": all_ok, "services": services}), (200 if all_ok else 503)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
