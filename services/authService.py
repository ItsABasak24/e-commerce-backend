from config.db import user_collection, profile_collection
from models import authModel 
from fastapi.exceptions import HTTPException
import bcrypt
from config.Env import ENVConfig
import jwt
from datetime import datetime, timedelta
import bson
from typing import Annotated
from fastapi import UploadFile, File
# from config.cloudinaryConfig import cloudinary
import config.cloudinaryConfig
import cloudinary.uploader

async def registerService(data:authModel.RegisterUser):
   check_exist = await user_collection.find_one({"email":data.email.lower()})
   if check_exist:
      raise HTTPException(status_code=400, detail="User already exist")
   
   salt = bcrypt.gensalt() # Salt is used to enhancing security by converting password in string
#    print(salt)

   hash_string  = bcrypt.hashpw(data.password.encode(), salt).decode() #bcrypt is used to store password by hash when it is not visible if the database is hacked
   #bcrypt is a hashing algorithm while salt is only a concept used with bcrypt
   user_data = data.dict()
   user_data['password'] = hash_string
   del user_data['name']
   doc = await user_collection.insert_one(user_data)
   #profile
   user_p = authModel.UserProfile(user_id=str(doc.inserted_id), name=data.name)
   await profile_collection.insert_one(user_p.dict())
   #token
   token= jwt.encode({
      "user_id":str(doc.inserted_id),
      "exp":datetime.utcnow()+timedelta(days=10),
      "iat":datetime.utcnow()
   }, ENVConfig.JWT_AUTH_SECRET, algorithm="HS256")
   
   
   return {
      "msg": "Register successfull",
      "token":token
   }

async def loginService(data:authModel.LoginUser):
   check_exist = await user_collection.find_one({"email":data.email.lower()})
   if not check_exist:
      raise HTTPException(status_code=400, detail="User not exist")
   
   is_match = bcrypt.checkpw(data.password.encode(), check_exist['password'].encode())
   if not is_match:
      raise HTTPException(status_code=400,detail="Invalid credentials")
   
   token= jwt.encode({
      "user_id":str(check_exist['_id']),
      "exp":datetime.utcnow()+timedelta(days=10),
      "iat":datetime.utcnow()
   }, ENVConfig.JWT_AUTH_SECRET, algorithm="HS256")
   del check_exist['password']
   return {
      "msg":"Login success",
      "token":token
   }


async def profileService(userId:str):
   check_exist = await user_collection.find_one({"_id":bson.ObjectId(userId)},{
      "password":0
   })
   if not check_exist:
      raise HTTPException(status_code=404, detail="User details not found")
   # del check_exist['password']
   check_exist['_id'] = str(check_exist['_id'])
   profile = await profile_collection.find_one({"user_id":check_exist['_id']})
   del profile['_id']
   del profile['user_id']
   if(profile['avatar']):
      profile['avatar'] = profile['avatar']['image_uri']
   return check_exist | profile



async def updateAvatarService(avatar: Annotated[UploadFile,File()], userId:str):
   exist = await profile_collection.find_one({"user_id":userId})
   if exist['avatar'] and exist['avatar']['image_uri']:
      cloudinary.uploader.destroy(exist['avatar']['public_id'])
   contents = await avatar.read()
   upload_result = cloudinary.uploader.upload(contents, folder="user_profile_ecom")

   await profile_collection.find_one_and_update({"user_id":userId},{
      "$set":{
         "avatar":{
            "image_uri":upload_result['secure_url'],
            "public_id":upload_result['public_id']
         },
         "update_at":datetime.now()
      }
   })
   return{
      "msg":"Avatar updated successfull"
   }

async def updateBasicDetailsService(data:authModel.UpdateBasicDetails, userId:str):
   check_exist = await profile_collection.find_one_and_update({"user_id":userId},{
      "$set":{
         "name":data.name,
         "update_at":datetime.now()
      }
   })
   if not check_exist:
      raise HTTPException(status_code=404, detail="User details not found")
   
   return{
      "msg":"Profile details updated successfull"
   }
   
async def AddnewAddressService(data:authModel.AddressModel, userId:str):
   check_exist = await profile_collection.find_one({"user_id":userId})
   if not check_exist:
      raise HTTPException(status_code=404, detail="User details not found")
   
   id = bson.ObjectId()
   data = data.dict()
   data['_id'] = str(id)
   
   await profile_collection.find_one_and_update({"user-id", userId},{
        "$push":{
         "address":data
         },"$set":{
         "update_at":datetime.now()
      }
   })
   return {
      "msg":"New address added successfully."
   }


async def deleteAddressService(id:str, userId:str):
   check_exist = await profile_collection.find_one({"user_id":userId})
   if not check_exist:
      raise HTTPException(status_code=404, detail="User details not found")
   
   
   await profile_collection.find_one_and_update({"user-id", userId},{
        "$pull":{
         "address":{
           "_id":id
         }
      },
         "$set":{
         "update_at":datetime.now()
      }
   })
   return {
      "msg":"Address removed successfully."
   }