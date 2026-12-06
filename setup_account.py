import argparse
import getpass
import json
import os
from pathlib import Path

import bcrypt

parser = argparse.ArgumentParser()
parser.add_argument('user')
parser.add_argument('--role', choices=('user', 'admin'), default='user')
args = parser.parse_args()
path = Path(os.environ.get('USERS_PATH', 'accounts.json'))
accounts = json.loads(path.read_text()) if path.exists() else {}
password = getpass.getpass('Пароль: ').encode()
if not 12 <= len(password) <= 72:
    parser.error('Пароль має містити 12-72 байти')
accounts[args.user] = {'pwd': bcrypt.hashpw(password, bcrypt.gensalt()).decode(),
                       'role': args.role, 'totp_secret': None}
path.touch(mode=0o600)
path.write_text(json.dumps(accounts))
