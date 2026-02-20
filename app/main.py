from fastapi.security import OAuth2PasswordRequestForm
from .auth import hash_password, verify_password, create_access_token, get_current_user
from . import models
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from .database import get_db
from .models import Incident
from .schemas import IncidentCreate, IncidentResponse

app = FastAPI()

# CORS (Allow React frontend)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://incident-tracker-frontend.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# CREATE Incident
@app.post("/incidents", response_model=IncidentResponse)
def create_incident(incident: IncidentCreate, db: Session = Depends(get_db)):
    new_incident = Incident(
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
    )
    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)
    return new_incident


# GET All Incidents
@app.get("/incidents", response_model=list[IncidentResponse])
def get_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).all()


# UPDATE Incident
@app.put("/incidents/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: int,
    updated_data: IncidentCreate,
    db: Session = Depends(get_db),
):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.title = updated_data.title
    incident.description = updated_data.description
    incident.severity = updated_data.severity

    db.commit()
    db.refresh(incident)

    return incident


# DELETE Incident
@app.delete("/incidents/{incident_id}")
def delete_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    db.delete(incident)
    db.commit()

    return {"message": "Incident deleted successfully"}
@app.get("/")
def root():
    return {"message": "Incident Tracker API is running"}

@app.post("/register")
def register(username: str, password: str, db: Session = Depends(get_db)):
    user = models.User(
        username=username,
        password=hash_password(password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User created"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": user.id})

    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/incidents/")
def create_incident(incident: IncidentCreate, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    models.Base.metadata.create_all(bind=engine)
    new_incident = Incident(
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        user_id=current_user.id
    )
    db.add(new_incident)
    db.commit()
    db.refresh(new_incident)
    return new_incident