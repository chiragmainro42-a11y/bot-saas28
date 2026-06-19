from flask import Flask, request, jsonify
import json, random, smtplib

app = Flask(__name__)

DATA_FILE = "data.json"

def load():
    try:
        return json.load(open(DATA_FILE))
    except:
        return {"users": {}, "bots": [], "keys": []}

def save(d):
    json.dump(d, open(DATA_FILE, "w"), indent=4)

data = load()
otp_store = {}

# ---------- ROOT ----------
@app.route("/")
def home():
    return "SECURE SERVER RUNNING ✅"

# ---------- OTP ----------
@app.route("/send_otp", methods=["POST"])
def send_otp():
    email = request.json["email"]
    otp = str(random.randint(100000, 999999))
    otp_store[email] = otp

    sender = "yourgmail@gmail.com"
    password = "your_app_password"

    try:
        s = smtplib.SMTP("smtp.gmail.com", 587)
        s.starttls()
        s.login(sender, password)

        msg = f"Subject: Login OTP\n\nYour OTP is {otp}"
        s.sendmail(sender, email, msg)
        s.quit()
    except:
        return jsonify({"status": "email_fail"})

    return jsonify({"status": "sent"})

@app.route("/verify_otp", methods=["POST"])
def verify():
    email = request.json["email"]
    otp = request.json["otp"]

    if otp_store.get(email) == otp:
        if email not in data["users"]:
            data["users"][email] = {"bots": []}
        save(data)
        return jsonify({"status": "ok"})
    return jsonify({"status": "fail"})

# ---------- BOTS ----------
@app.route("/bots")
def bots():
    return jsonify(data["bots"])

# ---------- ADMIN ----------
@app.route("/add_bot", methods=["POST"])
def add_bot():
    bot = request.json
    data["bots"].append(bot)
    save(data)
    return jsonify({"ok": True})

@app.route("/gen_key")
def gen_key():
    key = "KEY" + str(random.randint(10000, 99999))
    data["keys"].append(key)
    save(data)
    return jsonify({"key": key})

# ---------- PAYMENT VERIFY ----------
@app.route("/verify_payment", methods=["POST"])
def verify_payment():
    # ⚠️ Replace with Razorpay webhook validation
    return jsonify({"status": "success"})

# ---------- BUY ----------
@app.route("/buy", methods=["POST"])
def buy():
    email = request.json["email"]
    bot_id = request.json["bot_id"]

    if email not in data["users"]:
        return jsonify({"status": "no_user"})

    if bot_id not in data["users"][email]["bots"]:
        data["users"][email]["bots"].append(bot_id)
        save(data)

    return jsonify({"status": "unlocked"})

# ---------- MY BOTS ----------
@app.route("/mybots", methods=["POST"])
def mybots():
    email = request.json["email"]
    return jsonify(data["users"].get(email, {}).get("bots", []))