from pydantic import BaseModel


class Symbol(BaseModel):

    name: str

    qualified_name: str