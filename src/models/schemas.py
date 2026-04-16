from typing import List, Optional
from pydantic import BaseModel, Field

class ResultSchema(BaseModel):
    title: str = Field(description="The title of the workflow")
    description: str = Field(description="The description of the workflow")
    url: str = Field(description="The URL of the workflow")
    name: str = Field(description="The name of the workflow")

class ProductDetailSchema(BaseModel):
    name: str = Field(description="Tên sản phẩm (Product name)")
    ingredient: Optional[str] = Field(default=None, description="Thành phần của sản phẩm (Ingredients/Composition)")
    usage: Optional[str] = Field(default=None, description="Công dụng, chỉ định, dược lực học, dược động học (Usage/Indications)")
    dosage: Optional[str] = Field(default=None, description="Cách dùng, liều dùng, xử lý khi quên liều hoặc quá liều (Dosage and administration)")
    adverse_effects: Optional[str] = Field(default=None, description="Tác dụng phụ (Adverse effects)")
    careful: Optional[str] = Field(default=None, description="Lưu ý, chống chỉ định, thận trọng, tương tác thuốc, dùng cho phụ nữ có thai (Precautions/Warnings)")
    preservation: Optional[str] = Field(default=None, description="Cách bảo quản (Preservation/Storage)")
    category: Optional[str] = Field(default=None, description="Danh mục sản phẩm (Category)")
    dosage_form: Optional[str] = Field(default=None, description="Dạng bào chế (Dosage form)")
    manufacturer: Optional[str] = Field(default=None, description="Nhà sản xuất (Manufacturer)")
    made_in: Optional[str] = Field(default=None, description="Nước sản xuất (Made in/Country of origin)")
    brand_origin: Optional[str] = Field(default=None, description="Xuất xứ thương hiệu (Brand origin)")
    prescription_drug: Optional[bool] = Field(default=None, description="Thuốc kê đơn hay không kê đơn (True nếu là thuốc kê đơn) (Is prescription drug?)")
    registration_number: Optional[str] = Field(default=None, description="Số đăng ký hoặc mã sản phẩm (Registration number)")
    url: Optional[str] = Field(default=None, description="URL của sản phẩm (Product URL)")
