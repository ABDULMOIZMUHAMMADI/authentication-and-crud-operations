from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.security import OAuth2PasswordRequestForm
from database import read_users, write_users
from auth import hash_password, verify_password, create_access_token
from dependencies import get_current_user

app = FastAPI()

@app.post("/user")
def create_user(name: str, age: int, text: str, username: str, password: str):
    users = read_users()
    new_id = len(users) + 1 if users else 1

    if any(u["Username"] == username for u in users):
        raise HTTPException(status_code=400, detail="Username already exists")

    password_hash = hash_password(password)

    new_user = {
        "ID": new_id,
        "Name": name,
        "Age": age,
        "Text": text,
        "Username": username,
        "PasswordHash": password_hash
    }

    users.append(new_user)
    write_users(users)

    return {"message": "User added successfully", "User": new_user}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username
    password = form_data.password
    users = read_users()

    for user in users:
        if user["Username"] == username:
            if verify_password(password, user["PasswordHash"]):
                token = create_access_token({"user_id": user["ID"]})
                return {"access_token": token, "token_type": "bearer"}
            raise HTTPException(status_code=401, detail="Invalid password")

    raise HTTPException(status_code=401, detail="User not found")


def get_users(
    limit: int = Query(10),
    offset: int = Query(0),
    sort: str = Query("asc"),
    current_user: dict = Depends(get_current_user)
):
    users = read_users()
    reverse_order = True if sort == "desc" else False
    sorted_users = sorted(users, key=lambda x: x["ID"], reverse=reverse_order)
    paginated_users = sorted_users[offset: offset + limit]

    return {
        "total_users": len(users),
        "limit": limit,
        "offset": offset,
        "data": paginated_users
    }


@app.get("/user/{user_id}")
def get_single_user(user_id: int, current_user: dict = Depends(get_current_user)):
    users = read_users()
    for user in users:
        if user["ID"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")


@app.delete("/user/{user_id}")
def delete_user(user_id: int, current_user: dict = Depends(get_current_user)):
    users = read_users()
    for user in users:
        if user["ID"] == user_id:
            users.remove(user)
            write_users(users)
            return {"message": "User deleted successfully"}
    raise HTTPException(status_code=404, detail="User not found")


# ---------------- UPDATE USER ----------------
@app.put("/user/{user_id}")
def update_user(
    user_id: int,
    name: str = None,
    age: int = None,
    text: str = None,
    current_user: dict = Depends(get_current_user)
):
    users = read_users()
    for user in users:
        if user["ID"] == user_id:
            if name:
                user["Name"] = name
            if age:
                user["Age"] = age
            if text:
                user["Text"] = text
            write_users(users)
            return {"message": "User updated successfully", "user": user}
    raise HTTPException(status_code=404, detail="User not found")