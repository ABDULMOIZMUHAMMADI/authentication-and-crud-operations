from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from auth import verify_token
from database import read_users

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    user_id = verify_token(token)
    users = read_users()

    for user in users:
        if user["ID"] == user_id:
            return user

    raise HTTPException(status_code=401, detail="User not found")