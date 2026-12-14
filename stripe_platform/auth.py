"""Login for platform users (the people who run businesses on your platform).

- Email + password; passwords hashed with scrypt (werkzeug).
- Flask's signed session cookie: HttpOnly, SameSite=Lax, Secure by default.
- The session is cleared and re-issued at login (no session fixation).
- Failed logins are throttled per client address.
- CSRF: state-changing requests must be JSON and, when the browser sends an
  Origin header, come from APP_BASE_URL. A cross-site form can't send JSON
  without a CORS preflight, which this app never grants.

Every /businesses/<id> route checks that the signed-in user owns <id>, and
answers 404 rather than 403 so IDs of other users' businesses aren't revealed.
"""

import functools
import threading
import time
from datetime import timedelta
from urllib.parse import urlsplit

from flask import abort, g, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

MIN_PASSWORD_LENGTH = 12
MAX_FAILED_LOGINS = 5
FAILED_LOGIN_WINDOW_SECONDS = 15 * 60
# Compared against when the email is unknown, so timing doesn't reveal accounts.
_DUMMY_HASH = generate_password_hash("not-a-real-password-placeholder")

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


class LoginThrottle:
    """In-memory failure counter. Use a shared store (e.g. Redis) when you run
    more than one app process."""

    def __init__(self):
        self._failures = {}
        self._lock = threading.Lock()

    def _recent(self, key, now):
        return [t for t in self._failures.get(key, []) if now - t < FAILED_LOGIN_WINDOW_SECONDS]

    def blocked(self, key) -> bool:
        with self._lock:
            return len(self._recent(key, time.monotonic())) >= MAX_FAILED_LOGINS

    def fail(self, key):
        now = time.monotonic()
        with self._lock:
            self._failures[key] = self._recent(key, now) + [now]

    def reset(self, key):
        with self._lock:
            self._failures.pop(key, None)


def configure_sessions(app, settings):
    if not settings.session_secret or len(settings.session_secret) < 32:
        raise RuntimeError("SESSION_SECRET must be set to at least 32 random characters")
    app.config.update(
        SECRET_KEY=settings.session_secret,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=settings.secure_cookies,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    )


def csrf_guard(settings, exempt_prefixes=("/webhooks/",)):
    """before_request hook rejecting cross-site state-changing requests."""
    allowed_origin = "{0.scheme}://{0.netloc}".format(urlsplit(settings.base_url))

    def guard():
        if request.method in SAFE_METHODS or request.path.startswith(exempt_prefixes):
            return None
        origin = request.headers.get("Origin")
        if origin and origin != allowed_origin:
            return jsonify(error="cross-origin request refused"), 403
        if not request.is_json:
            return jsonify(error="send JSON (Content-Type: application/json)"), 415
        return None

    return guard


def login_required(store):
    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            user_id = session.get("user_id")
            user = store.get_user(user_id) if user_id else None
            if not user:
                session.clear()
                return jsonify(error="sign in required"), 401
            g.user = user
            return view(*args, **kwargs)

        return wrapped

    return decorator


def owned_business(store, business_id):
    """The business, if the signed-in user owns it; otherwise 404."""
    biz = store.get_business(business_id)
    if not biz or biz["owner_user_id"] != g.user["id"]:
        abort(404)
    return biz


def register_auth_routes(app, store):
    throttle = LoginThrottle()

    def credentials():
        data = request.get_json(silent=True) or {}
        return str(data.get("email", "")).strip(), str(data.get("password", ""))

    @app.post("/auth/register")
    def register():
        email, password = credentials()
        if "@" not in email or len(email) > 254:
            return jsonify(error="a valid email is required"), 400
        if len(password) < MIN_PASSWORD_LENGTH:
            return jsonify(error=f"password must be at least {MIN_PASSWORD_LENGTH} characters"), 400
        user_id = store.create_user(email, generate_password_hash(password))
        if user_id is None:
            return jsonify(error="that email is already registered"), 409
        session.clear()
        session.permanent = True
        session["user_id"] = user_id
        return jsonify(user_id=user_id, email=email.lower()), 201

    @app.post("/auth/login")
    def login():
        email, password = credentials()
        key = request.remote_addr or "unknown"
        if throttle.blocked(key):
            return jsonify(error="too many failed sign-ins; try again later"), 429
        user = store.get_user_by_email(email) if email else None
        ok = check_password_hash(user["password_hash"] if user else _DUMMY_HASH, password)
        if not (user and ok):
            throttle.fail(key)
            return jsonify(error="wrong email or password"), 401
        throttle.reset(key)
        session.clear()
        session.permanent = True
        session["user_id"] = user["id"]
        return jsonify(user_id=user["id"], email=user["email"])

    @app.post("/auth/logout")
    def logout():
        session.clear()
        return "", 204

    @app.get("/auth/me")
    @login_required(store)
    def me():
        return jsonify(user=g.user, businesses=store.list_businesses(g.user["id"]))
