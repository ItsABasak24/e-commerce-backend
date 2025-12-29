from services import productService
from fastapi import HTTPException, status
async def addproductController(images,data,userId):

    try:
        res_obj = await productService.addProductService(images,data,userId)
        return res_obj
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= f"{e}")
    
async def allproductController(userId):

    try:
        res_obj = await productService.allProductService(userId)
        return res_obj
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail= f"{e}")