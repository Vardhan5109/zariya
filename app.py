import os
import re
import smtplib
from email.message import EmailMessage
from urllib.parse import quote

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL", "zariya.digital16@gmail.com")
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "918690856747")
WHATSAPP_NOTIFY_TO = os.getenv("WHATSAPP_NOTIFY_TO", "")


def clean(value, limit=5000):
    return str(value or "").strip()[:limit]


def send_email(enquiry):
    """Send enquiry through SMTP when SMTP credentials are configured."""
    host = os.getenv("SMTP_HOST")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    if not (host and username and password):
        return False, "Email not configured"
    port = int(os.getenv("SMTP_PORT", "587"))
    msg = EmailMessage()
    msg["Subject"] = f"New Zariya website enquiry — {enquiry['name']}"
    msg["From"] = os.getenv("SMTP_FROM", username)
    msg["To"] = BUSINESS_EMAIL
    msg["Reply-To"] = enquiry["email"]
    msg.set_content(
        "New enquiry from the Zariya website\n\n"
        f"Name: {enquiry['name']}\n"
        f"Brand / company: {enquiry.get('brand', 'Not provided')}\n"
        f"Email: {enquiry['email']}\n"
        f"Phone: {enquiry['phone']}\n"
        f"Service: {enquiry['need']}\n"
        f"Question: {enquiry['message']}\n"
    )
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.ehlo()
        if os.getenv("SMTP_USE_TLS", "true").lower() == "true":
            smtp.starttls()
            smtp.ehlo()
        smtp.login(username, password)
        smtp.send_message(msg)
    return True, "Email sent"


def send_whatsapp(enquiry):
    """Send via WhatsApp Cloud API if Meta credentials are configured."""
    token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    if not (token and phone_id and WHATSAPP_NOTIFY_TO):
        return False, "WhatsApp Cloud API notification recipient not configured"
    version = os.getenv("WHATSAPP_API_VERSION", "v21.0")
    message = (
        "New website enquiry — Zariya\\n"
        f"Name: {enquiry['name']}\\n"
        f"Brand: {enquiry.get('brand') or 'Not provided'}\\n"
        f"Email: {enquiry['email']}\\n"
        f"Phone: {enquiry['phone']}\\n"
        f"Service: {enquiry['need']}\\n"
        f"Question: {enquiry['message']}"
    )
    url = f"https://graph.facebook.com/{version}/{phone_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": WHATSAPP_NOTIFY_TO,
        "type": "text",
        "text": {"preview_url": False, "body": message[:4000]},
    }
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=20,
    )
    response.raise_for_status()
    return True, "WhatsApp message sent"


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok", app="Zariya — Way of Marketing")


@app.post("/api/enquiry")
def enquiry():
    payload = request.get_json(silent=True) or request.form.to_dict()
    data = {
        "name": clean(payload.get("name"), 120),
        "brand": clean(payload.get("brand"), 160),
        "email": clean(payload.get("email"), 254),
        "phone": clean(payload.get("phone"), 40),
        "need": clean(payload.get("need"), 160),
        "message": clean(payload.get("message"), 5000),
    }
    if not all(data[k] for k in ("name", "email", "phone", "need", "message")):
        return jsonify(error="Please complete your name, email, phone, service and question."), 400
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        return jsonify(error="Please enter a valid email address."), 400

    email_sent = whatsapp_sent = False
    errors = []
    try:
        email_sent, detail = send_email(data)
        if not email_sent:
            errors.append(detail)
    except Exception:
        app.logger.exception("Email delivery failed")
        errors.append("Email delivery failed")

    try:
        whatsapp_sent, detail = send_whatsapp(data)
        if not whatsapp_sent:
            errors.append(detail)
    except Exception:
        app.logger.exception("WhatsApp delivery failed")
        errors.append("WhatsApp delivery failed")

    # A wa.me link is provided as a fallback, but requires a human click.
    wa_text = (
        "New website enquiry — Zariya\\n"
        f"Name: {data['name']}\\nBrand: {data['brand'] or 'Not provided'}\\n"
        f"Email: {data['email']}\\nPhone: {data['phone']}\\n"
        f"Service: {data['need']}\\nQuestion: {data['message']}"
    )
    whatsapp_link = f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(wa_text)}"

    if email_sent or whatsapp_sent:
        channels = []
        if email_sent:
            channels.append("email")
        if whatsapp_sent:
            channels.append("WhatsApp")
        message = "Enquiry sent successfully by " + " and ".join(channels) + "."
        if errors:
            message += " One channel still needs configuration."
        return jsonify(ok=True, message=message, email_sent=email_sent,
                       whatsapp_sent=whatsapp_sent, whatsapp_link=whatsapp_link)

    # Do not claim the enquiry was delivered when no credentials are set.
    return jsonify(
        ok=False,
        error="The enquiry could not be delivered automatically yet. Configure SMTP email and/or WhatsApp Cloud API. You can still open the prefilled WhatsApp message below.",
        email_sent=False,
        whatsapp_sent=False,
        whatsapp_link=whatsapp_link,
    ), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
