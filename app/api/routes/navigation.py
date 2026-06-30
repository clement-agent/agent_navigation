"""Routes API du domaine navigation.

Endpoint principal : ``POST /api/navigation/ask``. Il recoit une question en
langage (semi) naturel, la fait analyser par le dispatcher (regex en V0) et
renvoie une :class:`AskResponse` unifiee.
"""

from fastapi import APIRouter, Depends

from app.api.deps import get_dispatcher
from app.schemas.navigation import AskRequest, AskResponse
from app.services.dispatcher import ToolDispatcher

router = APIRouter(prefix="/navigation", tags=["navigation"])


@router.post("/ask", response_model=AskResponse)
async def ask(
    request: AskRequest,
    dispatcher: ToolDispatcher = Depends(get_dispatcher),
) -> AskResponse:
    """Analyse la question et execute l'outil correspondant."""

    return await dispatcher.handle(request.question)
