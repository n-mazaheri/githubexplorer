from pydantic import BaseModel

from app.models.metadata import RepositoryMetadata


class CloneRepositoryResponse(BaseModel):
    metadata: RepositoryMetadata