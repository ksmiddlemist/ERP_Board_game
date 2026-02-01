from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from schemas.sale import SaleCreate, SaleResponse, SaleItemResponse
from services.sale_service import SaleService

router = APIRouter(prefix="/sales", tags=["sales"])


@router.get("/", response_model=List[SaleResponse])
def get_sales(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    sales = SaleService.get_all(db, skip, limit)
    # For each sale, get its items
    result = []
    for sale in sales:
        items = SaleService.get_items_by_sale(db, sale.id)
        sale_dict = {
            "id": sale.id,
            "sale_date": sale.sale_date,
            "items": items
        }
        result.append(sale_dict)
    return result


@router.get("/{sale_id}", response_model=SaleResponse)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    sale = SaleService.get_by_id(db, sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    items = SaleService.get_items_by_sale(db, sale.id)
    return {
        "id": sale.id,
        "sale_date": sale.sale_date,
        "items": items
    }


@router.get("/{sale_id}/items", response_model=List[SaleItemResponse])
def get_sale_items(sale_id: int, db: Session = Depends(get_db)):
    sale = SaleService.get_by_id(db, sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    items = SaleService.get_items_by_sale(db, sale_id)
    return items


@router.post("/", response_model=SaleResponse)
def create_sale(sale: SaleCreate, db: Session = Depends(get_db)):
    try:
        print(f"Creating sale with {len(sale.items)} items")
        for item in sale.items:
            print(f"  - Product {item.product_id}: quantity {item.quantity}")

        created_sale = SaleService.create(db, sale)
        items = SaleService.get_items_by_sale(db, created_sale.id)

        print(f"Sale {created_sale.id} created successfully")

        return {
            "id": created_sale.id,
            "sale_date": created_sale.sale_date,
            "items": items
        }
    except ValueError as e:
        print(f"Sale creation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Unexpected error in sale creation: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/{sale_id}")
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    success = SaleService.delete(db, sale_id)
    if not success:
        raise HTTPException(status_code=404, detail="Sale not found")
    return {"message": "Sale deleted successfully"}

