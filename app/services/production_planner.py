from decimal import Decimal
from sqlalchemy import func
from sqlalchemy.orm import Session

from models import ConcreteRequest, ProductionPlan, ProductionSettings


def get_max_day_productivity(db: Session) -> Decimal:
    setting = (
        db.query(ProductionSettings)
        .filter(ProductionSettings.setting_code == "MAX_DAY_PRODUCTIVITY_M3")
        .first()
    )

    if not setting:
        return Decimal("640.000")

    return Decimal(setting.setting_value)


def get_planned_qty_for_date(db: Session, plan_date) -> Decimal:
    planned_qty = (
        db.query(func.coalesce(func.sum(ProductionPlan.planned_volume), 0))
        .filter(ProductionPlan.plan_date == plan_date)
        .filter(ProductionPlan.status_code != "CANCELLED")
        .scalar()
    )

    return Decimal(planned_qty)


def auto_plan_production(db: Session):
    max_day_productivity = get_max_day_productivity(db)

    approved_requests = (
        db.query(ConcreteRequest)
        .filter(ConcreteRequest.status_code == "APPROVED")
        .order_by(
            ConcreteRequest.delivery_date.asc(),
            ConcreteRequest.delivery_time.asc(),
            ConcreteRequest.id.asc()
        )
        .all()
    )

    planned = []
    skipped = []

    for req in approved_requests:

        existing_plan = (
            db.query(ProductionPlan)
            .filter(ProductionPlan.request_id == req.id)
            .filter(ProductionPlan.status_code != "CANCELLED")
            .first()
        )

        if existing_plan:
            skipped.append({
                "request_no": req.request_no,
                "volume": float(req.volume),
                "plan_date": str(req.delivery_date),
                "available_qty": None,
                "reason": "Для заявки вже існує активний план виробництва"
            })
            continue

        already_planned = get_planned_qty_for_date(
            db=db,
            plan_date=req.delivery_date
        )

        available_qty = max_day_productivity - already_planned

        if Decimal(req.volume) <= available_qty:
            plan = ProductionPlan(
                plan_date=req.delivery_date,
                request_id=req.id,
                planned_volume=req.volume,
                planned_time=req.delivery_time,
                status_code="CONFIRMED",
                comment="Автоматично сформовано планувальником"
            )

            db.add(plan)

            req.status_code = "PLANNED"

            planned.append({
                "request_no": req.request_no,
                "volume": float(req.volume),
                "plan_date": str(req.delivery_date)
            })

        else:
            skipped.append({
                "request_no": req.request_no,
                "volume": float(req.volume),
                "plan_date": str(req.delivery_date),
                "available_qty": float(available_qty),
                "reason": "Недостатньо доступної добової потужності"
            })

    db.commit()

    return {
        "planned": planned,
        "skipped": skipped,
        "planned_count": len(planned),
        "skipped_count": len(skipped)
    }