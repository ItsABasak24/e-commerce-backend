from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status, Form
from controllers import productController
from typing import List, Annotated
from models import productModel, authModel
from middlewares.verifyUser import validateUser
router = APIRouter(prefix="/api/v1/product", tags=['Product'])

@router.get("/get-all-products")
async def allProductsView(userId:str = Depends(validateUser(authModel.RolesEnum.seller))):
    return await productController.allproductController(userId)
# Lambda is used with FastAPI to deploy serverless, highly scalable, and cost-effective APIs
# Depends is used for Dependency Injection

@router.post("/add-product")
async def addProductView(images:Annotated[List[UploadFile], File()], 
                   title: str = Form(...),
                   description: str = Form(...),
                   category: str = Form(...),
                   price: int = Form(...),
                   userId:str = Depends(validateUser(authModel.RolesEnum.seller))):
    if not images:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one image is required."
        )
    try:
        data = productModel.Product(title=title, description=description, category=category, price=price)
        productModel.Product.model_validate(data)
        return await productController.addproductController(images, data, userId)
    except Exception as e:
        # print("Product data validation failed: {e}")
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"{e}")