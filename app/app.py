import math
import os
import socket
import time
from datetime import datetime, timezone

from flask import Flask, Response, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

import redis

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total de requisicoes HTTP processadas pela aplicacao",
    ["method", "endpoint", "http_status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "Latencia das requisicoes HTTP",
    ["method", "endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10),
)
APP_INFO = Gauge(
    "simple_cloud_app_info",
    "Informacoes da aplicacao simples em nuvem",
    ["version", "hostname"],
)
APP_INFO.labels(version=APP_VERSION, hostname=socket.gethostname()).set(1)

_redis = None


def get_redis_client() -> redis.Redis:
    global _redis
    if _redis is None:
        _redis = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
            health_check_interval=30,
        )
    return _redis


@app.before_request
def before_request() -> None:
    request._start_time = time.perf_counter()


@app.after_request
def after_request(response):
    elapsed = time.perf_counter() - getattr(request, "_start_time", time.perf_counter())
    endpoint = request.path
    REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
    return response


@app.route("/")
def index():
    redis_hits = None
    redis_ok = False
    try:
        client = get_redis_client()
        redis_hits = client.incr("home_hits")
        redis_ok = True
    except Exception:
        redis_hits = None
        redis_ok = False

    return jsonify(
        {
            "message": "Aplicacao simples para o trabalho de Docker + Kubernetes + Monitoramento",
            "version": APP_VERSION,
            "hostname": socket.gethostname(),
            "utc_time": datetime.now(timezone.utc).isoformat(),
            "redis_ok": redis_ok,
            "redis_home_hits": redis_hits,
        }
    )


@app.route("/work")
def work():
    loops = max(1, min(int(request.args.get("loops", "250000")), 2000000))
    total = 0.0
    for i in range(loops):
        total += math.sqrt(i % 1000)

    redis_value = None
    try:
        client = get_redis_client()
        redis_value = client.incr("work_hits")
    except Exception:
        redis_value = None

    return jsonify(
        {
            "message": "Carga CPU simulada concluida",
            "loops": loops,
            "result_sample": round(total, 4),
            "redis_work_hits": redis_value,
            "hostname": socket.gethostname(),
        }
    )


@app.route("/health/live")
def health_live():
    return jsonify({"status": "alive", "hostname": socket.gethostname()}), 200


@app.route("/health/ready")
def health_ready():
    try:
        client = get_redis_client()
        pong = client.ping()
        if pong:
            return jsonify({"status": "ready", "redis": "ok"}), 200
    except Exception as exc:
        return jsonify({"status": "not-ready", "redis": str(exc)}), 503
    return jsonify({"status": "not-ready"}), 503


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
