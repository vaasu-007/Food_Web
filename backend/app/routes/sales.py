from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.business import Business
from app.models.inventory import Product, Sale
from app.security.dependencies import get_current_donor_business

router = APIRouter(prefix="/api/sales", tags=["Sales"])


class SaleCreateRequest(BaseModel):
    product_id: int
    quantity_sold: float = Field(..., ge=0)
    sale_date: date


@router.post("", status_code=status.HTTP_201_CREATED)
def record_sale(
    payload: SaleCreateRequest,
    business: Business = Depends(get_current_donor_business),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == payload.product_id, Product.business_id == business.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    sale = Sale(**payload.model_dump())
    db.add(sale)
    db.commit()
    return {"id": sale.id}
