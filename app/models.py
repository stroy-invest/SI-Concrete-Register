from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Date,
    Time,
    Numeric,
    Text,
    ForeignKey,
    Boolean,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship

from db import Base
from sqlalchemy import DateTime
from sqlalchemy import func

class ConcreteGrade(Base):
    __tablename__ = "concrete_grade"
    __table_args__ = {"schema": "concrete_ops"}

    id = Column(BigInteger, primary_key=True)
    code = Column(String(50), nullable=False, unique=True)
    name = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False)


class ConcreteRequest(Base):
    __tablename__ = "concrete_request"
    __table_args__ = {"schema": "concrete_ops"}

    id = Column(BigInteger, primary_key=True)

    request_no = Column(String(50), nullable=False, unique=True)
    object_name = Column(String(255), nullable=False)

    concrete_grade_id = Column(
        BigInteger,
        ForeignKey("concrete_ops.concrete_grade.id"),
        nullable=False
    )

    volume = Column(Numeric(12, 3), nullable=False)

    delivery_date = Column(Date, nullable=False)
    delivery_time = Column(Time)

    status_code = Column(
        String(30),
        nullable=False,
        default="DRAFT"
    )

    comment = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    concrete_grade = relationship("ConcreteGrade")

class RequestStatus(Base):
    __tablename__ = "request_status"
    __table_args__ = {"schema": "concrete_ops"}

    code = Column(String(30), primary_key=True)
    name = Column(String(100), nullable=False)

class ProductionPlanStatus(Base):
    __tablename__ = "production_plan_status"
    __table_args__ = {"schema": "concrete_ops"}

    code = Column(String(30), primary_key=True)
    name = Column(String(100), nullable=False)


class ProductionPlan(Base):
    __tablename__ = "production_plan"
    __table_args__ = {"schema": "concrete_ops"}

    id = Column(BigInteger, primary_key=True)

    plan_date = Column(Date, nullable=False)

    request_id = Column(
        BigInteger,
        ForeignKey("concrete_ops.concrete_request.id"),
        nullable=False
    )

    planned_volume = Column(Numeric(12, 3), nullable=False)
    planned_time = Column(Time)

    status_code = Column(
        String(30),
        ForeignKey("concrete_ops.production_plan_status.code"),
        nullable=False,
        default="DRAFT"
    )

    comment = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    request = relationship("ConcreteRequest")
    status = relationship("ProductionPlanStatus")


class ProductionSettings(Base):
    __tablename__ = "production_settings"
    __table_args__ = {"schema": "concrete_ops"}

    id = Column(BigInteger, primary_key=True)

    setting_code = Column(String(50), nullable=False, unique=True)
    setting_value = Column(Numeric(12, 3), nullable=False)
    description = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )