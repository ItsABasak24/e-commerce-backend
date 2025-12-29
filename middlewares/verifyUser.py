from middlewares.verifyToken import verifyToken
from models.authModel import RolesEnum
from typing import Optional
from fastapi import Depends, status
from config import db
import bson
from fastapi import HTTPException


# async def: This keyword is used to define an asynchronous function, also known as a coroutine. It tells Python that this function can pause its execution to wait for an I/O operation to complete without blocking the entire application's main thread (the event loop).
# await: This keyword can only be used inside an async def function. It is a "suspendable point" where you tell the program to pause the current function's execution and go do other work while the awaited operation (e.g., a network request) is in progress. 

def validateUser(role: RolesEnum):

    async def wrapper(user_id:str = Depends(verifyToken)):
        user = await db.user_collection.find_one({"_id":bson.ObjectId(user_id)})
        if not user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found")
    
        if user['role'] != role.value:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"User is not {role.value}")
    
        return user_id
    
    return wrapper

          