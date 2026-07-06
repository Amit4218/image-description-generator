from fastapi import FastAPI, UploadFile, File, status, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.services.gemeni import GeminiAPI
from src.services.aws_s3 import AwsS3Uploader
import src.controllers.products as product_cotroller
from src.schemas.products_info import EditProductInfo, ProductInfo


app = FastAPI()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "detail": exc.detail,
        },
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "statusCode": 422,
            "detail": "Validation failed",
        },
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "statusCode": 500,
            "detail": "Internal Server Error",
        },
    )


@app.get("/api/health")
async def root():
    return {"status": "ok"}



@app.post("/api/upload")
async def upload_image(
    images: list[UploadFile] = File(...),
):
    
    if not images:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No images provided")
    
    images_urls = await AwsS3Uploader().upload_image_to_bucket(images)
        
    gemini_response = await GeminiAPI().generate_image_description(images_urls)
    
    product = ProductInfo(**gemini_response.model_dump(),image_urls=images_urls)
    
    await product_cotroller.save_product_info(product) # type: ignore

    return JSONResponse(content=product)


@app.put("/api/product")
async def edit_product(id:str, updated_product: EditProductInfo):
    await product_cotroller.edit_product_info(id, new_obj=updated_product)
    return JSONResponse({"message":"success"})


@app.delete("/api/product")
async def delete_product(id:str):
    await product_cotroller.delete_product_info(id)
    return JSONResponse({"message":"success"})