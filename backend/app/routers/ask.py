from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.ask import AskIn, AskOut
from app.services import ask as ask_service
from app.services.auth import get_current_user
from app.services.n8n import N8nClient, get_n8n
from app.services.rate_limit import limit_ask

router = APIRouter(tags=["ask"])


# A plain def, like the other endpoints: FastAPI runs it in its thread pool, so
# waiting up to 30 seconds for n8n doesn't hold up other requests.
# limit_ask runs first and shares the request's get_current_user, so the user is loaded once.
@router.post("/ask", response_model=AskOut, dependencies=[Depends(limit_ask)])
def ask(
    body: AskIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    n8n: N8nClient = Depends(get_n8n),
) -> AskOut:
    return ask_service.ask(db, body.question, user, n8n)
