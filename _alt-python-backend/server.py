#!/usr/bin/env python3
"""Queen Salon & Academy - static site + booking API (stdlib only).

Run:  python3 server.py        (reads settings from .env if present)
Open: http://localhost:8000

POST /api/book  -> saves booking to data/bookings.jsonl and notifies the owner via
every channel configured in .env (Telegram, Twilio WhatsApp/SMS, webhook).
"""
import json, os, re, secrets, sys, threading, time, urllib.parse, urllib.request, base64
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
PUBLIC = ROOT / "public"
DATA = ROOT / "data"


def load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
DATA = Path(os.environ.get("DATA_DIR") or ROOT / "data")
DATA.mkdir(parents=True, exist_ok=True)
LOCK = threading.Lock()
RATE = {}  # ip -> [timestamps]


def format_message(b):
    return (
        "New appointment request - Queen Salon & Academy\n"
        f"Name: {b['name']}\nPhone: {b['phone']}\n"
        f"Branch: {b['branch']}\nService: {b['service']}\n"
        f"Date/Time: {b['date']} {b['time']}\n"
        f"Notes: {b.get('notes') or '-'}\n"
        "Please contact the customer to confirm."
    )


def post(url, data=None, headers=None, as_json=False):
    headers = dict(headers or {})
    if as_json:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    else:
        body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status


def notify_telegram(msg):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if token and chat:
        post(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id": chat, "text": msg})
        return "telegram"


def notify_twilio(msg):
    sid, tok = os.getenv("TWILIO_ACCOUNT_SID"), os.getenv("TWILIO_AUTH_TOKEN")
    frm, to = os.getenv("TWILIO_FROM"), os.getenv("OWNER_PHONE")  # e.g. whatsapp:+14155238886 / whatsapp:+919648676976
    if sid and tok and frm and to:
        auth = base64.b64encode(f"{sid}:{tok}".encode()).decode()
        post(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
             {"From": frm, "To": to, "Body": msg}, {"Authorization": f"Basic {auth}"})
        return "twilio"


def notify_webhook(msg, booking):
    url = os.getenv("NOTIFY_WEBHOOK_URL")  # Zapier / Make / n8n / Google Apps Script etc.
    if url:
        post(url, {"text": msg, "booking": booking}, as_json=True)
        return "webhook"


def notify_owner(booking):
    msg, sent = format_message(booking), []
    for fn in (lambda: notify_telegram(msg), lambda: notify_twilio(msg), lambda: notify_webhook(msg, booking)):
        try:
            r = fn()
            if r:
                sent.append(r)
        except Exception as e:  # never lose a booking because a channel failed
            print("notify error:", e, file=sys.stderr)
    if not sent:
        print("\n=== NO NOTIFICATION CHANNEL CONFIGURED - booking only saved ===\n" + msg + "\n", file=sys.stderr)
    return sent


def validate(d):
    clean = {k: str(d.get(k, "")).strip()[:300] for k in
             ("name", "phone", "branch", "service", "date", "time", "notes")}
    if len(clean["name"]) < 2:
        return None, "Please enter your name."
    if not re.fullmatch(r"\+?[0-9 \-]{10,15}", clean["phone"]):
        return None, "Please enter a valid phone number."
    for k in ("branch", "service", "date"):
        if not clean[k]:
            return None, f"Please choose {k}."
    return clean, None


def read_bookings():
    f = DATA / "bookings.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def set_status(bid, status):
    with LOCK:
        rows = read_bookings()
        hit = False
        for r in rows:
            if r.get("id") == bid:
                r["status"], hit = status, True
        if hit:
            tmp = DATA / "bookings.tmp"
            tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
            tmp.replace(DATA / "bookings.jsonl")
        return hit


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(PUBLIC), **kw)

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authed(self):
        pw = os.getenv("ADMIN_PASSWORD")
        h = self.headers.get("Authorization", "")
        if pw and h.startswith("Basic "):
            try:
                user, _, given = base64.b64decode(h[6:]).decode().partition(":")
                import hmac
                return hmac.compare_digest(given, pw)
            except Exception:
                return False
        if not pw:
            return False
        return False

    def deny(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Queen Salon Admin"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/admin", "/admin/", "/api/bookings"):
            if not os.getenv("ADMIN_PASSWORD"):
                return self.reply(503, {"ok": False, "error": "Set ADMIN_PASSWORD in .env"})
            if not self.authed():
                return self.deny()
            if path == "/api/bookings":
                rows = read_bookings()
                return self.reply(200, {"ok": True, "bookings": rows[::-1]})
            self.path = "/admin.html"
        return super().do_GET()

    def do_POST(self):
        if self.path == "/api/bookings/status":
            if not self.authed():
                return self.deny()
            try:
                d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 2000)))
            except Exception:
                return self.reply(400, {"ok": False})
            if d.get("status") not in ("new", "contacted", "confirmed", "cancelled"):
                return self.reply(400, {"ok": False, "error": "Bad status"})
            return self.reply(200 if set_status(d.get("id"), d["status"]) else 404, {"ok": True})
        if self.path != "/api/book":
            return self.reply(404, {"ok": False, "error": "Not found"})
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()
        now = time.time()
        RATE[ip] = [t for t in RATE.get(ip, []) if now - t < 600]
        if len(RATE[ip]) >= 5:
            return self.reply(429, {"ok": False, "error": "Too many requests. Please call us instead."})
        RATE[ip].append(now)
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 10_000)
            data = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return self.reply(400, {"ok": False, "error": "Bad request."})
        if data.get("website"):  # honeypot
            return self.reply(200, {"ok": True})
        booking, err = validate(data)
        if err:
            return self.reply(400, {"ok": False, "error": err})
        booking["created_at"] = datetime.now().isoformat(timespec="seconds")
        booking["id"] = secrets.token_hex(4)
        booking["status"] = "new"
        with LOCK, open(DATA / "bookings.jsonl", "a") as f:
            f.write(json.dumps(booking) + "\n")
        threading.Thread(target=notify_owner, args=(booking,), daemon=True).start()
        self.reply(200, {"ok": True})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(f"Queen Salon & Academy running on http://localhost:{port}")
    ThreadingHTTPServer(("", port), Handler).serve_forever()
