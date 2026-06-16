from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from db import test_connection, get_schemas, get_db
from models import ConcreteRequest, ConcreteGrade
from routers.requests import router as requests_router
from models import (
    ConcreteRequest,
    ConcreteGrade,
    RequestStatus,
    ProductionPlan,
    ProductionPlanStatus
)
from datetime import datetime
from services.request_validation import (
    validate_delivery_date,
    get_min_allowed_delivery_date
)
from services.production_planner import auto_plan_production

app = FastAPI(
    title="Temporary Concrete Operations Register",
    version="0.1.0"
)

templates = Jinja2Templates(directory="templates")

app.include_router(requests_router)


@app.get("/")
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):
    total_requests = db.query(func.count(ConcreteRequest.id)).scalar()

    total_volume = db.query(func.coalesce(func.sum(ConcreteRequest.volume), 0)).scalar()

    active_requests = (
        db.query(func.count(ConcreteRequest.id))
        .filter(ConcreteRequest.status_code.in_(["APPROVED", "PLANNED", "IN_PRODUCTION"]))
        .scalar()
    )

    cancelled_requests = (
        db.query(func.count(ConcreteRequest.id))
        .filter(ConcreteRequest.status_code == "CANCELLED")
        .scalar()
    )

    status_summary = (
        db.query(
            ConcreteRequest.status_code,
            func.count(ConcreteRequest.id).label("cnt")
        )
        .group_by(ConcreteRequest.status_code)
        .order_by(ConcreteRequest.status_code)
        .all()
    )

    latest_requests = (
        db.query(ConcreteRequest)
        .order_by(ConcreteRequest.created_at.desc())
        .limit(10)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "total_requests": total_requests,
            "total_volume": total_volume,
            "active_requests": active_requests,
            "cancelled_requests": cancelled_requests,
            "status_summary": status_summary,
            "latest_requests": latest_requests
        }
    )

@app.get("/requests")
def requests_page(
    request: Request,
    q: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(ConcreteRequest)

    if q:
        search_text = f"%{q.strip()}%"
        query = query.filter(
            or_(
                ConcreteRequest.request_no.ilike(search_text),
                ConcreteRequest.object_name.ilike(search_text)
            )
        )

    if status:
        query = query.filter(ConcreteRequest.status_code == status)

    requests_list = (
        query
        .order_by(ConcreteRequest.delivery_date.desc(), ConcreteRequest.id.desc())
        .all()
    )

    statuses = (
        db.query(RequestStatus)
        .order_by(RequestStatus.code)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="requests_list.html",
        context={
            "requests": requests_list,
            "statuses": statuses,
            "q": q,
            "selected_status": status
        }
    )

@app.get("/requests/new")
def new_request_page(
    request: Request,
    db: Session = Depends(get_db)
):
    grades = (
        db.query(ConcreteGrade)
        .filter(ConcreteGrade.is_active == True)
        .order_by(ConcreteGrade.code)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="request_form.html",
        context={
            "grades": grades,
            "error_message": None,
            "form_data": None,
            "min_delivery_date": get_min_allowed_delivery_date()
        }
    )

@app.post("/requests/new")
def create_request_from_form(
    request: Request,
    request_no: str = Form(...),
    object_name: str = Form(...),
    concrete_grade_id: int = Form(...),
    volume: float = Form(...),
    delivery_date: str = Form(...),
    delivery_time: str = Form(None),
    comment: str = Form(None),
    db: Session = Depends(get_db)
):
    grades = (
        db.query(ConcreteGrade)
        .filter(ConcreteGrade.is_active == True)
        .order_by(ConcreteGrade.code)
        .all()
    )

    delivery_date_obj = datetime.strptime(
        delivery_date,
        "%Y-%m-%d"
    ).date()

    is_valid, error_message = validate_delivery_date(
        delivery_date_obj
    )

    if not is_valid:
        return templates.TemplateResponse(
            request=request,
            name="request_form.html",
            context={
                "grades": grades,
                "error_message": error_message,
                "form_data": {
                    "request_no": request_no,
                    "object_name": object_name,
                    "concrete_grade_id": concrete_grade_id,
                    "volume": volume,
                    "delivery_date": delivery_date,
                    "delivery_time": delivery_time,
                    "comment": comment
                },
                "min_delivery_date": get_min_allowed_delivery_date()
            },
            status_code=400
        )

    item = ConcreteRequest(
        request_no=request_no,
        object_name=object_name,
        concrete_grade_id=concrete_grade_id,
        volume=volume,
        delivery_date=delivery_date_obj,
        delivery_time=delivery_time or None,
        comment=comment
    )

    db.add(item)
    db.commit()

    return RedirectResponse(url="/requests", status_code=303)

@app.get("/requests/{request_id}/edit")
def edit_request_page(
    request_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    item = (
        db.query(ConcreteRequest)
        .filter(ConcreteRequest.id == request_id)
        .first()
    )

    if not item:
        return RedirectResponse(url="/requests", status_code=303)

    grades = (
        db.query(ConcreteGrade)
        .filter(ConcreteGrade.is_active == True)
        .order_by(ConcreteGrade.code)
        .all()
    )

    statuses = (
        db.query(RequestStatus)
        .order_by(RequestStatus.code)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="request_edit.html",
        context={
            "item": item,
            "grades": grades,
            "statuses": statuses
        }
    )


@app.post("/requests/{request_id}/edit")
def update_request_from_form(
    request_id: int,
    request_no: str = Form(...),
    object_name: str = Form(...),
    concrete_grade_id: int = Form(...),
    volume: float = Form(...),
    delivery_date: str = Form(...),
    delivery_time: str = Form(None),
    status_code: str = Form(...),
    comment: str = Form(None),
    db: Session = Depends(get_db)
):
    item = (
        db.query(ConcreteRequest)
        .filter(ConcreteRequest.id == request_id)
        .first()
    )

    if not item:
        return RedirectResponse(url="/requests", status_code=303)

    item.request_no = request_no
    item.object_name = object_name
    item.concrete_grade_id = concrete_grade_id
    item.volume = volume
    item.delivery_date = delivery_date
    item.delivery_time = delivery_time or None
    item.status_code = status_code
    item.comment = comment

    db.commit()
    return RedirectResponse(url="/requests", status_code=303)

@app.get("/production-plans")
def production_plans_page(
    request: Request,
    db: Session = Depends(get_db)
):
    plans = (
        db.query(ProductionPlan)
        .order_by(
            ProductionPlan.plan_date.desc(),
            ProductionPlan.planned_time.asc(),
            ProductionPlan.id.desc()
        )
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="production_plans.html",
        context={
            "plans": plans,
            "result": None
        }
    )


@app.post("/production-plans/auto")
def auto_create_production_plan(
    request: Request,
    db: Session = Depends(get_db)
):
    result = auto_plan_production(db)

    plans = (
        db.query(ProductionPlan)
        .order_by(
            ProductionPlan.plan_date.desc(),
            ProductionPlan.planned_time.asc(),
            ProductionPlan.id.desc()
        )
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="production_plans.html",
        context={
            "plans": plans,
            "result": result
        }
    )

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-test")
def db_test():
    db_name, schema_name = test_connection()
    return {
        "database": db_name,
        "schema": schema_name,
        "connection": "ok"
    }


@app.get("/schemas")
def schemas():
    return get_schemas()