from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from security import hash_password
from auth import verify_password, create_access_token, get_current_user
import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/health")

def health_check():
    return {"status": "ok"}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/accounts/", response_model=schemas.AccountCreate)
def create_account(account: schemas.AccountCreate, db: Session = Depends(get_db),  user: models.User = Depends(get_current_user)):
    db_account = db.query(models.Account).filter(models.Account.email == account.email).first()

    if db_account:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_account = models.Account(
        name=account.name,
        email=account.email
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account

@app.get("/accounts", response_model=list[schemas.AccountRead])
def get_accounts(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Account).all()

@app.get("/accounts/{account_id}", response_model=schemas.AccountRead)
def get_account(account_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    # Query the database for the account
    account = db.query(models.Account).filter(models.Account.id == account_id).first()

    # If account not found, raise 404
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Return the account
    return account

@app.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    # Find the account
    account = db.query(models.Account).filter(models.Account.id == account_id).first()

    # If not found, raise 404
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Delete the account
    db.delete(account)
    db.commit()

    # Return nothing for 204
    return

@app.put("/accounts/{account_id}", response_model=schemas.AccountRead)
def update_account(
    account_id: int,
    account_update: schemas.AccountUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user)
):
    # Find the account
    account = (
        db.query(models.Account)
        .filter(models.Account.id == account_id)
        .first()
    )

    # If not found → 404
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Update only provided fields
    if account_update.name is not None:
        account.name = account_update.name

    if account_update.email is not None:
        account.email = account_update.email

    # Persist changes
    db.commit()

    # Refresh to get latest DB state
    db.refresh(account)

    return account

@app.post("/users", response_model=schemas.UserRead)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    hashed_pw = hash_password(user.password)

    db_user = models.User(
        email=user.email,
        hashed_password=hashed_pw
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user

@app.post("/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.email})

    return {"access_token": token, "token_type": "bearer"}

