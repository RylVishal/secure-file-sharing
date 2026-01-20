from cryptography.fernet import Fernet
from django.conf import settings
import os

KEY_PATH = os.path.join(settings.BASE_DIR, 'secret.key')


def generate_key():
    if not os.path.exists(KEY_PATH):
        key = Fernet.generate_key()
        with open(KEY_PATH, 'wb') as key_file:
            key_file.write(key)


def load_fernet():
    generate_key()  # ensure key exists
    with open(KEY_PATH, 'rb') as key_file:
        key = key_file.read()
    return Fernet(key)


def encrypt_data(data: bytes) -> bytes:
    f = load_fernet()
    return f.encrypt(data)


def decrypt_data(data: bytes) -> bytes:
    f = load_fernet()
    return f.decrypt(data)
