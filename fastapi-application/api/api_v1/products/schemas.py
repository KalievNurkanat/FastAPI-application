from pydantic import BaseModel, ConfigDict, Field


class BaseProduct(BaseModel):
    model_config = ConfigDict(
        strict=True,
    )
    title: str = Field(
        max_length=55
    )
    price: float = Field(
        gt=0,
    )
    count: int = Field(
        gt=0,
        le=10000
    )
    description: str = Field(
        max_length=250
    )
    category_id: int
    images_id: list[int]


class ProductByID(BaseProduct):
    id: int

class ReadProduct(BaseProduct):
    pass

class CreateProduct(BaseProduct):
    pass

class UpdateProduct(BaseProduct):
    pass


class BaseImage(BaseModel):
    image_path: str
    product_id: int

class ImageByID(BaseImage):
    id: int

class CreateImage(BaseImage):
    pass

class UpdateImage(BaseImage):
    pass

class ReadImage(BaseImage):
    pass




