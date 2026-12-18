# Insight-Desk
## Insight Desk
LINE bot that pushes weekly digests (AI skills: trending / new / popular).
- `send_line.py` pushes text + images through the LINE Messaging API.
- Secrets (Settings > Secrets and variables > Actions): `LINE_CHANNEL_TOKEN` (required), `LINE_USER_ID` (own ID, for self-tests).
- Real digests are broadcast to everyone who added the bot, so keep the bot QR private.
- Images in `images/` are public so LINE can fetch them. Never commit tokens.
