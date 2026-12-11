from pydantic import BaseModel, ConfigDict

class RecipientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str

class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    ga_property_id: str
    active: bool
    recipients: list[RecipientOut]