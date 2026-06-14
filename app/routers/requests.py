from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db import get_db
from models import ConcreteRequest
from schemas import ConcreteRequestCreate, ConcreteRequestRead

router = APIRouter(
    prefix="/api/requests",
    tags=["Concrete Requests"]
)


@router.get("/", response_model=list[ConcreteRequestRead])
def list_requests(db: Session = Depends(get_db)):
    return (
        db.query(ConcreteRequest)
        .order_by(ConcreteRequest.delivery_date.desc(), ConcreteRequest.id.desc())
        .all()
    )


@router.post("/", response_model=ConcreteRequestRead)
def create_request(
    payload: ConcreteRequestCreate,
    db: Session = Depends(get_db)
):
    request = ConcreteRequest(**payload.model_dump())

    db.add(request)
    db.commit()
    db.refresh(request)

    return request


@router.get("/{request_id}", response_model=ConcreteRequestRead)
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    request = (
        db.query(ConcreteRequest)
        .filter(ConcreteRequest.id == request_id)
        .first()
    )

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    return request