from typing import Optional
from pydantic import BaseModel, Field


class ResultSchema(BaseModel):
    title: str = Field(description="The title of the workflow")
    description: str = Field(description="The description of the workflow")
    url: str = Field(description="The URL of the workflow")
    name: str = Field(description="The name of the workflow")


class ProductDetailSchema(BaseModel):
    name: str = Field(description="Product name")
    ingredient: Optional[str] = Field(
        default=None,
        description="Ingredients/Composition of the product",
    )
    usage: Optional[str] = Field(
        default=None,
        description="Usage/Indications, pharmacology, pharmacokinetics",
    )
    dosage: Optional[str] = Field(
        default=None,
        description="Dosage and administration, handling missed or overdose",
    )
    adverse_effects: Optional[str] = Field(
        default=None,
        description="Adverse effects",
    )
    careful: Optional[str] = Field(
        default=None,
        description=(
            "Precautions/Warnings, contraindications, "
            "drug interactions, use in pregnancy"
        ),
    )
    preservation: Optional[str] = Field(default=None, description="Storage/Preservation methods")
    category: Optional[str] = Field(default=None, description="Product category")
    dosage_form: Optional[str] = Field(default=None, description="Dosage form")
    manufacturer: Optional[str] = Field(default=None, description="Manufacturer")
    made_in: Optional[str] = Field(default=None, description="Made in/Country of origin")
    brand_origin: Optional[str] = Field(default=None, description="Brand origin")
    prescription_drug: Optional[bool] = Field(
        default=None,
        description="Is prescription drug? (True if prescription only)",
    )
    registration_number: Optional[str] = Field(
        default=None,
        description="Registration number or product code",
    )
    url: Optional[str] = Field(default=None, description="Product URL")
