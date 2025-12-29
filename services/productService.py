import config.cloudinaryConfig
import cloudinary.uploader
from slugify import slugify
import uuid
from config.db import profile_collection, product_collection
import bson   # BSON (Binary JSON) is primarily used with FastAPI when integrating with a MongoDB database

async def allProductService(userId:str):
    all_products = []
    async for product in product_collection.find({"user.user_id":userId}):
        all_products.append({
            "title":product['title'],
            "category":product['category'],
            "slug":product['slug'],
            "_id":str(product['_id']),
            "created_at":product['created_at'],
            "image":product['images'][0]['image_url']
        })
        return all_products


async def addProductService(images,data,userId):

    upload_images = []
    for image in images:
        content = await image.read()
        result = cloudinary.uploader.upload(content)
        upload_images.append({
            "image_url":result['secure_url'],
            "public_id":result['public_id']
        })
    data = data.dict()

    # slug field 
    # a slug is the part of a URL that identifies a specific web page in a human-readable format
    data['slug'] = slugify(data['title']+"-------"+str(uuid.uuid4())) # uuid (Universal unique id) = for their ability to provide globally unique identifiers in distributed systems
    user = await profile_collection.find_one({"user_id": userId},{
        "name":1,
        "user_id":1,
        "_id":0
    })
    await profile_collection.insert_one(data | {"images":upload_images} | {"user":user})  # Merging of dictionaries

    return{
        "msg":"Product added successfully."
    }
    