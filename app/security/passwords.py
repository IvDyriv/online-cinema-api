from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    b = password.encode("utf-8")
    print("HASH_PASSWORD len(chars)=", len(password), "len(bytes)=", len(b), "repr=", repr(password))
    if len(b) > 72:
        raise ValueError("Password is longer than 72 bytes for bcrypt")
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
