# Zariya — Way of Marketing (Flask website)

## Project structure

- `app.py` — Flask backend and enquiry API
- `templates/index.html` — website HTML
- `static/css/style.css` — responsive styles
- `static/js/main.js` — website interactions and enquiry submission
- `.env.example` — environment-variable template

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill in your credentials. Flask loads this file automatically.
6. Run `python app.py`.
7. Open `http://127.0.0.1:5000` on your computer. To test on a phone on the same Wi-Fi, open `http://YOUR-COMPUTER-LAN-IP:5000`.

## Configure email delivery

For Gmail:
- Enable 2-Step Verification on the Google account.
- Create a Google App Password.
- Put that App Password in `SMTP_PASSWORD` in your local `.env` file.
- Do not publish or commit `.env`.

## Configure direct WhatsApp delivery (optional)

The backend can send enquiries to your WhatsApp Business number through Meta's WhatsApp Cloud API.
Set `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, and `WHATSAPP_NOTIFY_TO` using credentials from your Meta developer/WhatsApp Business app. `WHATSAPP_NOTIFY_TO` is the number that receives the alert; it should not be the same as the registered Cloud API sender number. The WhatsApp Cloud API may require business verification, approved templates, and policy-compliant opt-in depending on the message and conversation window.

If WhatsApp Cloud API notifications are not configured, the form returns a prefilled `wa.me` link to the supplied business WhatsApp number. The client must click it and tap Send; websites cannot silently send WhatsApp messages through a normal link. The Cloud API sends an alert from your registered business API number to the configured notification recipient, not into the same WhatsApp sender inbox.

## LinkedIn

The LinkedIn URL is currently a placeholder:
`https://www.linkedin.com/company/YOUR-LINKEDIN-PAGE/`

Replace it in `templates/index.html` with the official Zariya LinkedIn company/profile URL when available.

## Instagram

Already connected:
`https://www.instagram.com/zariyaa.digital?evlk=MXZvN2ZwOW1rMGl3dQ==`

## Deployment

Deploy this Flask project to a Python-compatible host (Render, Railway, PythonAnywhere, VPS, etc.). Set the same environment variables in the hosting provider's dashboard. For production, use Gunicorn (example: `gunicorn app:app`) and HTTPS. Do not use Flask's development server as the public production server.

## Privacy and security

- Enquiry details are sent to the business email/WhatsApp configured by the site owner.
- Do not commit `.env` or expose API tokens.
- Add a privacy policy and spam protection (such as rate limiting or CAPTCHA) before public launch.
