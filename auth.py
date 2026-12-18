"""Login / Register page for the Human Eye Disease Detection System.

Self-contained: app.py only calls ``require_login()`` (right after st.set_page_config)
and ``render_user_sidebar()`` (inside the sidebar). Nothing else in the app changes.

- Email + password accounts stored locally in ``users.db`` (SQLite), passwords hashed
  with PBKDF2-SHA256 + per-user salt (never stored in plain text).
- Login survives a browser refresh through a random session token in the URL (?s=...),
  valid for 7 days, removed on logout.
- "Forgot Password?" resets the password with the 4-6 digit recovery PIN chosen at registration.
- "Continue with Google" uses Streamlit's built-in OpenID Connect login (st.login) when an
  [auth] section is configured in .streamlit/secrets.toml; otherwise it explains how to enable it.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "users.db"
BG_PATH = BASE_DIR / "assets" / "login_bg.jpg"
SESSION_DAYS = 7
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------
def _db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """CREATE TABLE IF NOT EXISTS users (
               email TEXT PRIMARY KEY, name TEXT NOT NULL,
               pw_hash TEXT NOT NULL, pw_salt TEXT NOT NULL,
               pin_hash TEXT NOT NULL, pin_salt TEXT NOT NULL,
               created REAL NOT NULL)"""
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, email TEXT NOT NULL, expires REAL NOT NULL)"
    )
    return con


def _hash(secret: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", secret.encode(), salt, 200_000)
    return digest.hex(), salt.hex()


def _verify(secret: str, hash_hex: str, salt_hex: str) -> bool:
    digest, _ = _hash(secret, bytes.fromhex(salt_hex))
    return hmac.compare_digest(digest, hash_hex)


def _create_user(name: str, email: str, password: str, pin: str) -> None:
    pw_hash, pw_salt = _hash(password)
    pin_hash, pin_salt = _hash(pin)
    with _db() as con:
        con.execute(
            "INSERT INTO users VALUES (?,?,?,?,?,?,?)",
            (email, name, pw_hash, pw_salt, pin_hash, pin_salt, time.time()),
        )


def _get_user(email: str):
    with _db() as con:
        return con.execute(
            "SELECT email, name, pw_hash, pw_salt, pin_hash, pin_salt FROM users WHERE email=?", (email,)
        ).fetchone()


def _set_password(email: str, password: str) -> None:
    pw_hash, pw_salt = _hash(password)
    with _db() as con:
        con.execute("UPDATE users SET pw_hash=?, pw_salt=? WHERE email=?", (pw_hash, pw_salt, email))
        con.execute("DELETE FROM sessions WHERE email=?", (email,))


def _new_session(email: str) -> str:
    token = secrets.token_urlsafe(24)
    with _db() as con:
        con.execute("DELETE FROM sessions WHERE expires < ?", (time.time(),))
        con.execute("INSERT INTO sessions VALUES (?,?,?)", (token, email, time.time() + SESSION_DAYS * 86400))
    return token


def _session_user(token: str):
    with _db() as con:
        row = con.execute(
            "SELECT u.email, u.name FROM sessions s JOIN users u ON u.email = s.email "
            "WHERE s.token=? AND s.expires > ?",
            (token, time.time()),
        ).fetchone()
    return row


def _end_session(token: str | None) -> None:
    if token:
        with _db() as con:
            con.execute("DELETE FROM sessions WHERE token=?", (token,))


# ---------------------------------------------------------------------------
# Google (Streamlit OIDC)
# ---------------------------------------------------------------------------
def _google_configured() -> bool:
    try:
        auth = st.secrets.get("auth", {})
        return bool(auth.get("google", {}).get("client_id") or auth.get("client_id"))
    except Exception:
        return False


def _google_user():
    try:
        if st.user.is_logged_in:
            email = st.user.get("email") or ""
            return {"email": email, "name": st.user.get("name") or email.split("@")[0], "provider": "google"}
    except Exception:
        pass
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def current_user():
    return st.session_state.get("auth_user")


def require_login() -> dict:
    """Show the login page and stop the script until the user is signed in."""
    user = st.session_state.get("auth_user")
    if not user:
        user = _google_user()
        if not user:
            token = st.query_params.get("s")
            row = _session_user(token) if token else None
            if row:
                user = {"email": row[0], "name": row[1], "provider": "email", "token": token}
            elif token:
                del st.query_params["s"]
        if user:
            st.session_state.auth_user = user
    if user:
        return user
    _render_login_page()
    st.stop()


def render_user_sidebar() -> None:
    user = current_user()
    if not user:
        return
    st.sidebar.markdown(
        f"<div style='padding:0.6rem 0.8rem;border-radius:12px;background:rgba(56,140,255,0.12);"
        f"border:1px solid rgba(56,140,255,0.35);margin-bottom:0.5rem'>"
        f"<div style='font-size:0.75rem;opacity:0.75'>Signed in as</div>"
        f"<div style='font-weight:700'>{_esc(user['name'])}</div>"
        f"<div style='font-size:0.8rem;opacity:0.8'>{_esc(user['email'])}</div></div>",
        unsafe_allow_html=True,
    )
    if st.sidebar.button("Logout", icon=":material/logout:", use_container_width=True, key="auth_logout"):
        _end_session(user.get("token"))
        st.session_state.pop("auth_user", None)
        st.session_state.auth_mode = "login"
        if "s" in st.query_params:
            del st.query_params["s"]
        if user.get("provider") == "google":
            st.logout()
        st.rerun()


def _esc(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# ---------------------------------------------------------------------------
# Login page UI
# ---------------------------------------------------------------------------
def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 120">
<defs>
 <linearGradient id="arc" x1="0" x2="1"><stop offset="0" stop-color="#1e6bff"/><stop offset="1" stop-color="#4fc3ff"/></linearGradient>
 <radialGradient id="iris" cx="45%" cy="40%" r="65%"><stop offset="0" stop-color="#4aa8ff"/><stop offset="0.6" stop-color="#1565ff"/><stop offset="1" stop-color="#0a3fb8"/></radialGradient>
 <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<g filter="url(#glow)">
 <path d="M38 34 Q100 -6 166 30" fill="none" stroke="url(#arc)" stroke-width="7" stroke-linecap="round"/>
 <path d="M22 64 Q100 2 178 64 Q100 126 22 64 Z" fill="none" stroke="#ffffff" stroke-width="7" stroke-linejoin="round"/>
 <path d="M48 64 Q100 26 152 64" fill="none" stroke="#0b1d3a" stroke-width="4"/>
 <circle cx="100" cy="64" r="31" fill="url(#iris)" stroke="#0b1d3a" stroke-width="4"/>
 <rect x="94" y="46" width="12" height="36" rx="2.5" fill="#fff"/>
 <rect x="82" y="58" width="36" height="12" rx="2.5" fill="#fff"/>
 <path d="M58 104 Q100 120 142 104" fill="none" stroke="url(#arc)" stroke-width="5" stroke-linecap="round"/>
</g></svg>"""

GOOGLE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><path fill="#FFC107" d="M43.611 20.083H42V20H24v8h11.303c-1.649 4.657-6.08 8-11.303 8-6.627 0-12-5.373-12-12s5.373-12 12-12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 12.955 4 4 12.955 4 24s8.955 20 20 20 20-8.955 20-20c0-1.341-.138-2.65-.389-3.917z"/><path fill="#FF3D00" d="M6.306 14.691l6.571 4.819C14.655 15.108 18.961 12 24 12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 16.318 4 9.656 8.337 6.306 14.691z"/><path fill="#4CAF50" d="M24 44c5.166 0 9.86-1.977 13.409-5.192l-6.19-5.238A11.91 11.91 0 0 1 24 36c-5.202 0-9.619-3.317-11.283-7.946l-6.522 5.025C9.505 39.556 16.227 44 24 44z"/><path fill="#1976D2" d="M43.611 20.083H42V20H24v8h11.303a12.04 12.04 0 0 1-4.087 5.571l.003-.002 6.19 5.238C36.971 39.205 44 34 44 24c0-1.341-.138-2.65-.389-3.917z"/></svg>"""

_ICON = {
    "mail": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#d7e3f7"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L3.8 7v.1L12 13l8.2-5.9V7z"/></svg>',
    "lock": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#d7e3f7"><path d="M17 9V7a5 5 0 0 0-10 0v2H5v13h14V9zm-8 0V7a3 3 0 0 1 6 0v2zm3 4a2 2 0 0 1 1 3.7V19h-2v-2.3A2 2 0 0 1 12 13z"/></svg>',
    "user": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#d7e3f7"><path d="M12 12a5 5 0 1 0-5-5 5 5 0 0 0 5 5zm0 2c-4.4 0-8 2.2-8 5v2h16v-2c0-2.8-3.6-5-8-5z"/></svg>',
    "pin": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#d7e3f7"><path d="M12 1 3 5v6c0 5.5 3.8 10.7 9 12 5.2-1.3 9-6.5 9-12V5zm-1 15-4-4 1.4-1.4L11 13.2l5.6-5.6L18 9z"/></svg>',
}

# Which text inputs get which icon (by widget key)
_INPUT_ICONS = {
    "li_email": "mail", "li_pw": "lock",
    "rg_name": "user", "rg_email": "mail", "rg_pw": "lock", "rg_pw2": "lock", "rg_pin": "pin",
    "fp_email": "mail", "fp_pin": "pin", "fp_pw": "lock", "fp_pw2": "lock",
}


@st.cache_data(show_spinner=False)
def _css() -> str:
    bg = _b64(BG_PATH.read_bytes()) if BG_PATH.exists() else ""
    google = _b64(GOOGLE_SVG.encode())
    icon_rules = "\n".join(
        f".st-key-{key} [data-testid='stTextInputField'] {{ background-image: url('data:image/svg+xml;base64,{_b64(_ICON[icon].encode())}'); }}"
        for key, icon in _INPUT_ICONS.items()
    )
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ---------- page ---------- */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"], [data-testid="stDecoration"], footer { display: none !important; }
.stApp {
    background: #071a30 url('app/static/login_bg.jpg') left bottom / cover no-repeat fixed !important;
    font-family: 'Segoe UI', 'Inter', system-ui, sans-serif;
}
.stApp::before {  /* soft vignette on the right like the design */
    content: ""; position: fixed; inset: 0; pointer-events: none;
    background: linear-gradient(90deg, rgba(4,14,30,0) 45%, rgba(4,14,30,0.35) 100%);
}
.block-container { max-width: 1500px !important; padding: 5vh 3.2vw 1vh 3.2vw !important; }

/* ---------- glass card ---------- */
.st-key-login_card {
    background: linear-gradient(165deg, rgba(66,104,160,0.42) 0%, rgba(22,48,88,0.50) 45%, rgba(10,28,58,0.62) 100%);
    border: 1.5px solid rgba(150,190,255,0.42);
    border-radius: 30px;
    padding: 1.05rem 2.3rem 1.05rem 2.3rem !important;
    backdrop-filter: blur(18px) saturate(140%);
    -webkit-backdrop-filter: blur(18px) saturate(140%);
    box-shadow: 0 0 0 1px rgba(255,255,255,0.05) inset, 0 1px 0 rgba(255,255,255,0.25) inset,
                0 0 38px rgba(40,130,255,0.28), 0 30px 60px rgba(0,0,0,0.45);
    gap: 0.6rem !important;
}

.lg-logo { display: flex; justify-content: center; margin-bottom: -0.25rem; }
.lg-logo svg { width: 118px; height: auto; }
.lg-title { text-align: center; line-height: 1.12; }
.lg-title .l1 { font-size: 2.45rem; font-weight: 800; color: #ffffff; letter-spacing: -0.5px;
                text-shadow: 0 2px 12px rgba(0,0,0,0.35); }
.lg-title .l1 .eye { background: linear-gradient(180deg, #5fd0ff 0%, #2d8cff 70%);
                     -webkit-background-clip: text; background-clip: text; color: transparent; }
.lg-title .l2 { font-size: 1.6rem; font-weight: 700; color: #ffffff; margin-top: 0.1rem;
                text-shadow: 0 2px 12px rgba(0,0,0,0.35); }
.lg-tag { display: flex; align-items: center; gap: 0.9rem; margin: 0.55rem 0 0.25rem 0;
          color: #e6eefc; font-style: italic; font-size: 0.98rem; white-space: nowrap; }
.lg-tag::before, .lg-tag::after { content: ""; flex: 1; height: 1.5px; background: rgba(210,225,255,0.55); }
.lg-tag b { font-weight: 400; color: #e6eefc; opacity: 0.9; padding: 0 0.15rem; }

/* ---------- tabs ---------- */
.st-key-lg_tabs { background: rgba(255,255,255,0.05); border: 1.5px solid rgba(150,190,255,0.30);
                  border-radius: 18px; overflow: hidden; gap: 0 !important; padding: 0 !important; }
.st-key-lg_tabs [data-testid="stHorizontalBlock"] { gap: 0 !important; flex-wrap: nowrap !important; flex-direction: row !important; }
.st-key-lg_tabs [data-testid="stColumn"] { min-width: 0 !important; width: 50% !important; flex: 1 1 50% !important; }
.st-key-lg_tabs button {
    width: 100%; height: 52px; border-radius: 0 !important; border: none !important;
    font-size: 1.12rem !important; font-weight: 500 !important; box-shadow: none !important;
}
.st-key-lg_tabs button p { font-size: 1.12rem !important; }
.st-key-lg_tabs button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(180deg, #2b9bff 0%, #0d6efd 100%) !important; color: #fff !important;
    border-radius: 18px 0 0 18px !important; box-shadow: 0 0 22px rgba(30,140,255,0.55) !important;
}
.st-key-tab_register button[data-testid="stBaseButton-primary"] { border-radius: 0 18px 18px 0 !important; }
.st-key-lg_tabs button[data-testid="stBaseButton-secondary"] { background: transparent !important; color: #d3def2 !important; }
.st-key-lg_tabs button[data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,0.06) !important; color: #fff !important; }

/* ---------- inputs ---------- */
.st-key-login_card [data-testid="stTextInputRootElement"] {
    background: rgba(255,255,255,0.05) !important; border: 1.5px solid rgba(160,195,255,0.30) !important;
    border-radius: 16px !important; height: 52px; transition: border-color .2s, box-shadow .2s;
}
.st-key-login_card [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #3d9bff !important; box-shadow: 0 0 0 3px rgba(61,155,255,0.25), 0 0 18px rgba(61,155,255,0.35) !important;
}
.st-key-login_card [data-testid="stTextInputRootElement"] > div { background: transparent !important; }
.st-key-login_card [data-testid="stTextInputField"] {
    height: 100% !important; border: none !important; outline: none !important; box-shadow: none !important;
    color: #f1f6ff !important; font-size: 1.05rem !important; caret-color: #5fb4ff;
    padding-left: 56px !important; background-color: transparent !important;
    background-repeat: no-repeat !important; background-position: 18px center !important; background-size: 23px 23px !important;
}
.st-key-login_card [data-testid="stTextInputField"]::placeholder { color: #b6c4dc !important; opacity: 1; }
.st-key-login_card [data-testid="stTextInput"] button { color: #d7e3f7 !important; padding-right: 14px; }
.st-key-login_card [data-testid="stTextInput"] button svg { width: 26px; height: 26px; }
.st-key-login_card input:-webkit-autofill { -webkit-text-fill-color: #f1f6ff !important;
    -webkit-box-shadow: 0 0 0 1000px rgba(20,40,75,1) inset !important; transition: background-color 9999s; }
__ICONS__

/* ---------- forms ---------- */
.st-key-login_card [data-testid="stForm"] { border: none !important; padding: 0 !important; background: transparent !important; }
.st-key-login_card [data-testid="stForm"] > div { gap: 0.6rem; }
[data-testid="InputInstructions"] { display: none !important; }

/* primary action button */
.st-key-login_card [data-testid="stFormSubmitButton"] button, .st-key-login_card [data-testid="stBaseButton-primaryFormSubmit"] {
    width: 100%; height: 54px; border-radius: 18px !important; border: 1px solid rgba(140,200,255,0.55) !important;
    background: linear-gradient(180deg, #2ea0ff 0%, #0f6ffb 55%, #0a5ce0 100%) !important; color: #fff !important;
    box-shadow: 0 0 26px rgba(30,140,255,0.6), 0 1px 0 rgba(255,255,255,0.35) inset !important;
    transition: transform .12s, box-shadow .2s;
}
.st-key-login_card [data-testid="stFormSubmitButton"] button p { font-size: 1.25rem !important; font-weight: 600 !important; }
.st-key-login_card [data-testid="stFormSubmitButton"] button span[data-testid="stIconMaterial"] { font-size: 1.7rem !important; }
.st-key-login_card [data-testid="stFormSubmitButton"] button:hover { transform: translateY(-1px);
    box-shadow: 0 0 36px rgba(30,140,255,0.85), 0 1px 0 rgba(255,255,255,0.35) inset !important; }

/* OR divider */
.lg-or { display: flex; align-items: center; gap: 1.1rem; color: #e6eefc; font-size: 0.92rem; margin: 0.05rem 3.5rem; line-height: 1.4; }
.lg-or::before, .lg-or::after { content: ""; flex: 1; height: 1px; background: rgba(210,225,255,0.45); }

/* Google button */
.st-key-google_btn button {
    width: 100%; height: 52px; border-radius: 18px !important; background: rgba(4,14,30,0.55) !important;
    border: 1.5px solid rgba(235,242,255,0.85) !important; color: #fff !important; padding-left: 0 !important;
}
.st-key-google_btn button p { font-size: 1.12rem !important; font-weight: 500 !important; display: inline-flex; align-items: center; gap: 0.9rem; }
.st-key-google_btn button p::before { content: ""; width: 26px; height: 26px; display: inline-block;
    background: url('data:image/svg+xml;base64,__GOOGLE__') center / contain no-repeat; }
.st-key-google_btn button:hover { background: rgba(255,255,255,0.08) !important; }

/* text links (forgot / back) */
.st-key-forgot_btn [data-testid="stButton"], .st-key-back_btn [data-testid="stButton"] { display: flex; justify-content: center; }
.st-key-forgot_btn button, .st-key-back_btn button { color: #4fa8ff !important; margin: -0.45rem auto -0.3rem auto; min-height: 0 !important; padding: 0 !important; }
.st-key-forgot_btn button p, .st-key-back_btn button p { font-size: 1.02rem !important; }
.st-key-forgot_btn button span[data-testid="stIconMaterial"] { color: #2f8fff; }
.st-key-forgot_btn button:hover p, .st-key-back_btn button:hover p { text-decoration: underline; }

/* icon sizes & centering */
.st-key-lg_tabs button [data-testid="stIconMaterial"] { font-size: 1.5rem !important; margin-right: 0.35rem; }
.st-key-login_card [data-testid="stFormSubmitButton"] button [data-testid="stIconMaterial"] { font-size: 1.6rem !important; margin-right: 0.4rem; }
.st-key-login_card [data-testid="stTextInputRootElement"] button [data-testid="stIconMaterial"] { font-size: 1.5rem !important; }
.st-key-forgot_btn, .st-key-back_btn { width: 100% !important; display: flex !important; justify-content: center !important; }
.st-key-forgot_btn button [data-testid="stIconMaterial"] { font-size: 1.3rem !important; }

/* alerts inside card */
.st-key-login_card [data-testid="stAlert"] { border-radius: 14px; }
.lg-note { color: #c8d6ee; font-size: 0.9rem; text-align: center; margin-top: -0.3rem; }

/* ---------- responsive ---------- */
@media (max-height: 800px) and (min-width: 761px) {
    .block-container { padding-top: 2.5vh !important; }
    .st-key-login_card { padding: 0.85rem 2rem 0.9rem 2rem !important; gap: 0.55rem !important; }
    .st-key-login_card [data-testid="stForm"] > div { gap: 0.55rem; }
    .lg-logo svg { width: 92px; }
    .lg-title .l1 { font-size: 2.05rem; } .lg-title .l2 { font-size: 1.35rem; }
    .lg-tag { font-size: 0.88rem; margin: 0.4rem 0 0.15rem 0; }
    .st-key-lg_tabs button { height: 44px; }
    .st-key-login_card [data-testid="stTextInputRootElement"] { height: 45px; }
    .st-key-login_card [data-testid="stFormSubmitButton"] button { height: 47px; }
    .st-key-google_btn button { height: 45px; }
}
@media (max-width: 1100px) {
    .lg-title .l1 { font-size: 2.5rem; } .lg-title .l2 { font-size: 1.65rem; }
    .lg-tag { font-size: 0.95rem; }
}
@media (max-width: 760px) {
    .stApp { background-position: 30% center !important; }
    .block-container { padding: 2vh 14px !important; }
    .st-key-login_card { padding: 1.3rem 1.2rem !important; margin-top: 20vh; }
    .st-key-lg_tabs button { height: 54px; } .st-key-lg_tabs button p { font-size: 1.05rem !important; }
    .lg-title .l1 { font-size: 2.1rem; } .lg-title .l2 { font-size: 1.35rem; }
    .lg-tag { font-size: 0.8rem; white-space: normal; }
    .lg-or { margin: 0.1rem 1rem; }
}
</style>
""".replace("__BG__", bg).replace("__GOOGLE__", google).replace("__ICONS__", icon_rules)


def _set_mode(mode: str) -> None:
    st.session_state.auth_mode = mode


def _login_success(email: str, name: str) -> None:
    token = _new_session(email)
    st.session_state.auth_user = {"email": email, "name": name, "provider": "email", "token": token}
    st.query_params["s"] = token
    st.rerun()


def _render_login_page() -> None:
    st.markdown(_css(), unsafe_allow_html=True)
    mode = st.session_state.setdefault("auth_mode", "login")

    _, right = st.columns([1.38, 1], gap="large")
    with right:
        with st.container(key="login_card"):
            st.markdown(
                f"""<div class="lg-logo">{LOGO_SVG}</div>
                <div class="lg-title"><div class="l1">Human <span class="eye">Eye</span></div>
                <div class="l2">Disease Detection System</div></div>
                <div class="lg-tag">Early Detection <b>•</b> Better Vision <b>•</b> Healthier Life</div>""",
                unsafe_allow_html=True,
            )

            if mode in ("login", "register"):
                with st.container(key="lg_tabs"):
                    c1, c2 = st.columns(2, gap=None) if _supports_gap_none() else st.columns(2)
                    with c1:
                        st.button("Login", key="tab_login", icon=":material/group:",
                                  type="primary" if mode == "login" else "secondary",
                                  use_container_width=True, on_click=_set_mode, args=("login",))
                    with c2:
                        st.button("Register", key="tab_register", icon=":material/person_add:",
                                  type="primary" if mode == "register" else "secondary",
                                  use_container_width=True, on_click=_set_mode, args=("register",))

            if mode == "login":
                _login_form()
            elif mode == "register":
                _register_form()
            else:
                _forgot_form()


def _supports_gap_none() -> bool:
    import inspect

    try:
        return "gap" in inspect.signature(st.columns).parameters
    except Exception:
        return False


def _login_form() -> None:
    flash = st.session_state.pop("auth_flash", None)
    if flash:
        st.success(flash)
    with st.form("login_form", border=False, enter_to_submit=True):
        email = st.text_input("Email Address", placeholder="Email Address", key="li_email", label_visibility="collapsed")
        pw = st.text_input("Password", placeholder="Password", type="password", key="li_pw", label_visibility="collapsed")
        submitted = st.form_submit_button("Login", icon=":material/login:", type="primary", use_container_width=True)
    if submitted:
        email = email.strip().lower()
        if not email or not pw:
            st.error("Please enter your email and password.")
        else:
            row = _get_user(email)
            if row and _verify(pw, row[2], row[3]):
                _login_success(row[0], row[1])
            else:
                st.error("Incorrect email or password.")

    st.markdown('<div class="lg-or">OR</div>', unsafe_allow_html=True)
    _google_button()
    st.button("Forgot Password?", key="forgot_btn", type="tertiary", icon=":material/help:",
              on_click=_set_mode, args=("forgot",))


def _register_form() -> None:
    with st.form("register_form", border=False, enter_to_submit=True):
        name = st.text_input("Full Name", placeholder="Full Name", key="rg_name", label_visibility="collapsed")
        email = st.text_input("Email Address", placeholder="Email Address", key="rg_email", label_visibility="collapsed")
        c1, c2 = st.columns(2, gap="small")
        with c1:
            pw = st.text_input("Password", placeholder="Password", type="password", key="rg_pw", label_visibility="collapsed")
        with c2:
            pw2 = st.text_input("Confirm Password", placeholder="Confirm", type="password", key="rg_pw2", label_visibility="collapsed")
        pin = st.text_input("Recovery PIN", placeholder="Recovery PIN (4-6 digits)", type="password",
                            max_chars=6, key="rg_pin", label_visibility="collapsed")
        submitted = st.form_submit_button("Create Account", icon=":material/person_add:", type="primary", use_container_width=True)
    if submitted:
        name, email = name.strip(), email.strip().lower()
        error = None
        if len(name) < 2:
            error = "Please enter your full name."
        elif not EMAIL_RE.match(email):
            error = "Please enter a valid email address."
        elif len(pw) < 6:
            error = "Password must be at least 6 characters."
        elif pw != pw2:
            error = "Passwords do not match."
        elif not re.fullmatch(r"\d{4,6}", pin or ""):
            error = "Recovery PIN must be 4 to 6 digits."
        elif _get_user(email):
            error = "An account with this email already exists. Please login."
        if error:
            st.error(error)
        else:
            _create_user(name, email, pw, pin)
            _login_success(email, name)

    st.markdown('<div class="lg-or">OR</div>', unsafe_allow_html=True)
    _google_button()


def _forgot_form() -> None:
    st.markdown("<div class='lg-note'>Enter your email and the recovery PIN you chose at registration.</div>",
                unsafe_allow_html=True)
    with st.form("forgot_form", border=False, enter_to_submit=True):
        email = st.text_input("Email Address", placeholder="Email Address", key="fp_email", label_visibility="collapsed")
        pin = st.text_input("Recovery PIN", placeholder="Recovery PIN", type="password", max_chars=6, key="fp_pin", label_visibility="collapsed")
        c1, c2 = st.columns(2, gap="small")
        with c1:
            pw = st.text_input("New Password", placeholder="New Password", type="password", key="fp_pw", label_visibility="collapsed")
        with c2:
            pw2 = st.text_input("Confirm New Password", placeholder="Confirm", type="password", key="fp_pw2", label_visibility="collapsed")
        submitted = st.form_submit_button("Reset Password", icon=":material/lock_reset:", type="primary", use_container_width=True)
    if submitted:
        email = email.strip().lower()
        row = _get_user(email)
        if not row or not pin or not _verify(pin, row[4], row[5]):
            st.error("Email or recovery PIN is incorrect.")
        elif len(pw) < 6:
            st.error("Password must be at least 6 characters.")
        elif pw != pw2:
            st.error("Passwords do not match.")
        else:
            _set_password(email, pw)
            st.session_state.auth_mode = "login"
            st.session_state.auth_flash = "Password reset successfully. Please login with your new password."
            st.rerun()
    st.button("← Back to Login", key="back_btn", type="tertiary", on_click=_set_mode, args=("login",))


def _google_button() -> None:
    if st.button("Continue with Google", key="google_btn", use_container_width=True):
        if _google_configured():
            st.login("google")
        else:
            st.info(
                "Google sign-in is not configured yet. Add your Google OAuth client to "
                "`.streamlit/secrets.toml` (see `secrets.toml.example`) and restart the app. "
                "Meanwhile, please use email login or Register."
            )
