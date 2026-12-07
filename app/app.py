import os
import hmac
import time
from flask_wtf.csrf import CSRFProtect
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, abort
)
from prometheus_client import (
    Counter, Histogram, generate_latest,
    CONTENT_TYPE_LATEST
)

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "development-only-key")
# CSRF protection
csrf = CSRFProtect(app)

# Session security
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)
APP_PASSWORD = os.environ.get("APP_PASSWORD", "LabOnly-ChangeMe")

REQUEST_COUNT = Counter(
    "webmail_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_DURATION = Histogram(
    "webmail_http_request_duration_seconds",
    "HTTP request duration"
)

emails = [
    {
        "id": 1,
        "sender": "admin@demo.local",
        "subject": "Welcome to Secure Webmail",
        "body": "Welcome to our DevSecOps Webmail demonstration."
    },
    {
        "id": 2,
        "sender": "security@demo.local",
        "subject": "Security monitoring enabled",
        "body": "Application monitoring and security testing are being prepared."
    },
    {
        "id": 3,
        "sender": "operations@demo.local",
        "subject": "System status",
        "body": "The Webmail demonstration environment is operational."
    }
]


@app.before_request
def start_timer():
    request.start_time = time.time()


@app.after_request
def record_metrics(response):
    duration = time.time() - getattr(
        request, "start_time", time.time()
    )

    REQUEST_COUNT.labels(
        request.method,
        request.endpoint or "unknown",
        str(response.status_code)
    ).inc()

    REQUEST_DURATION.observe(duration)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "script-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )

    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response


@app.route("/health")
def health():
    return {"status": "healthy", "application": "webmail"}


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == "analyst" and hmac.compare_digest(
            password, APP_PASSWORD
        ):
            session["user"] = username
            app.logger.info("User login successful")
            return redirect(url_for("inbox"))

        app.logger.warning("Failed login attempt")
        return render_template(
            "login.html", error="Invalid username or password"
        ), 401

    if session.get("user"):
        return redirect(url_for("inbox"))

    return render_template("login.html")


@app.route("/inbox")
def inbox():
    if not session.get("user"):
        return redirect(url_for("login"))

    return render_template(
        "inbox.html",
        emails=emails,
        username=session["user"]
    )


@app.route("/message/<int:message_id>")
def message(message_id):
    if not session.get("user"):
        return redirect(url_for("login"))

    selected = next(
        (email for email in emails if email["id"] == message_id),
        None
    )

    if selected is None:
        abort(404)

    return render_template("message.html", email=selected)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
