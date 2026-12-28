from pydantic import BaseModel, ConfigDict, Field

# ------- image shemas -----------

class BaseImage(BaseModel):
    image_path: str
    product_id: int

class ImageByID(BaseImage):
    id: int

class CreateImage(BaseImage):
    pass

class UpdateImage(BaseImage):
    pass



# ------- product shemas -----------

class BaseProduct(BaseModel):
    model_config = ConfigDict(
        strict=True,
    )
    title: str = Field(
        max_length=255
    )
    price: float = Field(
        gt=0,
    )
    count: int = Field(
        gt=0,
        le=10000
    )
    description: str = Field(
        max_length=255
    )
    category_id: int | None = None


class ProductByID(BaseProduct):
    id: int
    images: list[ImageByID]

class ReadProduct(BaseProduct):
    pass

class CreateProduct(BaseProduct):
    pass

class UpdatePartialProduct(BaseModel):
    model_config = ConfigDict(strict=True)

    title: str = Field(default=None, max_length=255)
    price: float = Field(default=None, gt=0)
    count: int = Field(default=None, gt=0, le=10000)
    description: str = Field(default=None, max_length=255)
    category_id: int = Field(default=None)


class UpdateProduct(BaseProduct):
    pass



