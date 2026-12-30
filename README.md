# Telegram API Monitor Bot (Python)

A small `aiogram 3` Telegram bot with inline buttons, admin gating, environment-based
secrets, timeouts, and an API-host availability check.

## Privacy and endpoint scope

The supplied API list contains endpoints that can retrieve Aadhaar, PAN, voter,
mobile, ration, vehicle, family, UPI, and other personal records. This project
intentionally does **not** call those lookup endpoints or accept personal
identifiers. It only checks whether the configured API host responds.

Before integrating any data endpoint, obtain provider documentation and confirm
that the provider supports a lawful, consent-based flow with reliable ownership
verification. Do not use a person's identifier alone as proof of permission.

## Setup (Windows 10/11)

1. Install Python 3.11 or newer.
2. Extract this ZIP and open the folder in Command Prompt.
3. Create a virtual environment:

   ```bat
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bat
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env`.
6. In `.env`, add your Telegram bot token and your numeric Telegram user ID
   under `ADMIN_IDS`. Keep `.env` private; never upload it to GitHub.
7. Start the bot:

   ```bat
   python main.py
   ```

## Commands

- `/start` — open the inline menu
- `/help` — command list
- `/status` — check API host availability
- `/admin` — admin-only configuration summary

## Notes

- The bot does not store user data in a database.
- The API key is read from `.env` and is never printed in chat or logs.
- A host response such as HTTP 401/403 still means the host is reachable; it
  does not mean the API credentials or any endpoint are authorized.
- Do not commit `.env` to source control.
