import unittest
from unittest.mock import patch

import bcrypt
import jwt
import pyotp
from fastapi import HTTPException
from starlette.requests import Request

from server import app, security
from server.models import LoginIn
from server.ratelimit import RateLimiter


class Security(unittest.TestCase):
    def test_sessions_roles_and_mfa(self):
        req = Request({'type': 'http', 'method': 'POST', 'path': '/', 'headers': [],
                       'client': ('127.0.0.1', 30000)})
        seed = pyotp.random_base32()
        user = {'pwd': bcrypt.hashpw(b'test fixture', bcrypt.gensalt()).decode(), 'role': 'user', 'totp_secret': seed}
        with patch.dict(security.USERS, {'demo': user}, clear=True), patch.object(app, 'rl', RateLimiter()):
            with self.assertRaises(HTTPException) as error:
                app.login(req, LoginIn(username='demo', password='test fixture'))
            self.assertEqual(error.exception.status_code, 401)
            token = app.login(req, LoginIn(username='demo', password='test fixture', otp=pyotp.TOTP(seed).now()))
            payload = security.decode_token(token.access_token)
            with self.assertRaises(HTTPException) as error:
                app.admin(payload)
            self.assertEqual(error.exception.status_code, 403)
            self.assertEqual(app.admin({'role': 'admin'}), {'ok': True})
            with self.assertRaises(HTTPException):
                app.require_token(req)
            with patch.object(security, 'JWT_TTL', -1):
                with self.assertRaises(jwt.ExpiredSignatureError):
                    security.decode_token(security.create_token('demo', 'user'))
        limiter = RateLimiter(login_limit=1)
        self.assertTrue(limiter.allow_login('127.0.0.1', 'demo'))
        self.assertFalse(limiter.allow_login('127.0.0.1', 'demo'))
