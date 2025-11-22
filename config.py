import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN")
ADMIN_IDS = list(map(int, os.getenv("ADMIN_IDS", "1705098070").split(",")))
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "@raiden_bro")
DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "uz")

# Bank kartasi sozlamalari
BANK_CARD_NUMBER = os.getenv("BANK_CARD_NUMBER", "5614681626716744")
CARD_HOLDER_NAME = os.getenv("CARD_HOLDER_NAME", "RamazanovMirjon")
BANK_NAME = os.getenv("BANK_NAME", "Kapitalbank")