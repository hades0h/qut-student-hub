# Practice UC Application (prototype)

Flask + SQLite backend, vanilla JS front end. Not connected to UC; payment is a stub.

## Run
    pip install -r requirements.txt
    python app.py        # http://localhost:5000

Set SECRET_KEY in production. Delete app.db to reset.

## Files
- rules.py: all validation, A-G eligibility logic, fees, prompts (edit policy numbers here)
- app.py: auth, autosave API, submit
- static/: index.html, app.js (all section forms), style.css

## You still need to
- Replace paraphrased PIQ prompts with official wording
- Confirm A-G minimums in rules.py (AG dict) against current UC policy
- Add real payment (Stripe) in /api/submit, HTTPS, password reset, CSRF protection, rate limiting
- Deploy (e.g. gunicorn behind a host) and move SQLite to Postgres if needed
