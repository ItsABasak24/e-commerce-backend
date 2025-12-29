from fastapi import APIRouter, Request, Depends, UploadFile, File
from controllers import authController
from typing import Any, Annotated
from models import authModel 
from middlewares.verifyToken import verifyToken

router = APIRouter(prefix="/api/v1/auth", tags=['auth'])

# register
@router.post("/register")
async def registerView(data:authModel.RegisterUser):
    return await authController.registerController(data)

# login
@router.post("/login")
async def loginView(data:authModel.LoginUser):
    return await authController.loginController(data)

# profile data fetching
@router.get("/profile")
async def profileView(userId = Depends(verifyToken)):
    return await authController.profileController(userId)
    
# Updating profile photo
@router.put("/update-avatar")
async def updateAvatar(avatar:Annotated[UploadFile, File()],userId = Depends(verifyToken)):
    return await authController.updateAvatarController(avatar)


@router.put("/update-basic-details")
async def UpdateBasicDetails(data:authModel.UpdateBasicDetails, userId = Depends(verifyToken)):
    return await authController.updateBasicDetailsController(data, userId)

@router.post("/add-address")
async def AddNewAddress(data:authModel.AddressModel, userId = Depends(verifyToken)):
    return await authController.AddNewAddressController(data, userId)

@router.delete("/auth/delete-address/{id}")
async def deleteAddress(id:str, userId = Depends(verifyToken)):
    return await authController.deleteAddressController(id, userId)