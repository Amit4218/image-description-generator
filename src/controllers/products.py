from bson import ObjectId
from pymongo import ReturnDocument
from fastapi import HTTPException, status

from src.config.db import get_collection
from src.schemas.products_info import ProductInfo, EditProductInfo
from src.services.aws_s3 import AwsS3Uploader



async def get_all_products_info():
    prod_coll = get_collection()
    cursor = prod_coll.find()
    return await cursor.to_list(length=None)


async def save_product_info(obj: ProductInfo):
    prod_coll = get_collection()
    
    result = await prod_coll.insert_one(obj.model_dump())
    
    if result.inserted_id:
        return True



async def edit_product_info(id: str, new_obj: EditProductInfo):
    prod_coll = get_collection()
    
    del new_obj.id

    updated_product = await prod_coll.find_one_and_update(
        {"_id": ObjectId(id)},
        {"$set": new_obj.model_dump(exclude={"_id"})},
        return_document=ReturnDocument.AFTER
    )

    if updated_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )


async def delete_product_info(id: str):
    
    prod_coll = get_collection()
    
    result = await prod_coll.delete_one({"_id": ObjectId(id)})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
        
    images = result.raw_result.get("image_urls")
    
    if images is None:
        raise Exception("Error extracting image_urls for delete")

    await AwsS3Uploader().delete_image_from_bucket(images)