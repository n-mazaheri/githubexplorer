from fastapi import APIRouter

from app.controllers.repository_controller import RepositoryController
from app.models.requests import CloneRepositoryRequest
from app.models.responses import CloneRepositoryResponse

router = APIRouter(prefix="/repositories", tags=["Repositories"])

controller = RepositoryController()


@router.post("", response_model=CloneRepositoryResponse)
def clone_repository(request: CloneRepositoryRequest):

    metadata = controller.clone(str(request.url))

    return CloneRepositoryResponse(
        metadata=metadata,
    )