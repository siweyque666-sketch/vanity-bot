HOW TO RUN

cd ~/vanitybot_ready
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py

ENABLE IN DEVELOPER PORTAL:
- Presence Intent
- Server Members Intent

BOT PERMISSIONS:
- Manage Roles
- Send Messages
- Embed Links
- View Channels

COMMANDS:
/vanity set
/vanity remove
/vanity list
/vanity check
/vanity logs
/vanity enable
/vanity disable
/bot avatar
/bot banner
/bot bio
