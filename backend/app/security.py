from datetime import datetime, timedelta, timezone
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(value): return pwd.hash(value)
def verify_password(value, hashed): return pwd.verify(value, hashed)
def make_token(user_id):
    exp = datetime.now(timezone.utc) + timedelta(hours=24)
    return jwt.encode({"sub": user_id, "exp": exp}, settings.secret_key, algorithm="HS256")
def read_token(token):
    return jwt.decode(token, settings.secret_key, algorithms=["HS256"])["sub"]
