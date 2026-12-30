"""Day 13 Lab 3: the tickets resource. Nouns in the URL, HTTP methods as verbs.

    POST   /tickets                       create a ticket                      201 Created
    GET    /tickets                       list, filter, search, page           200 + X-Total-Count header
    GET    /tickets/{ticket_no}           one ticket                           200 / 404
    PATCH  /tickets/{ticket_no}/status    change its status                    200 / 404 / 422
    GET    /tickets/{ticket_no}/events    its history                          200 / 404
    DELETE /tickets/{ticket_no}           delete it (and its events)           204 / 404

Every route is short: check the input, call one function from db/crud.py, return the result.
The routes never write SQL; the CRUD layer (Day 11) does.
"""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Query, Response, status

from ...db import crud
from ...db.models import Customer, Ticket
from ..deps import AppSettings, DbSession
from ..errors import BadInput, NotFound
from ..schemas import ErrorOut, EventOut, Priority, Status, StatusUpdate, TicketIn, TicketOut

router = APIRouter(prefix="/tickets", tags=["tickets"])
ERRORS: dict[int | str, dict[str, Any]] = {404: {"model": ErrorOut}, 422: {"model": ErrorOut}}


def _get_or_404(db: DbSession, ticket_no: str) -> Ticket:
    ticket = crud.get_ticket(db, ticket_no)
    if ticket is None:
        raise NotFound("ticket", ticket_no.upper())
    return ticket


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED, responses=ERRORS)
def create_ticket(body: TicketIn, db: DbSession, response: Response) -> Ticket:
    if db.get(Customer, body.customer_id) is None:
        raise BadInput(f"customer_id {body.customer_id} does not exist")
    try:
        ticket = crud.create_ticket(
            db, body.customer_id, body.subject, body.body, body.order_no, body.category, body.priority
        )
    except ValueError as e:  # e.g. "No order ORD-9999"
        raise BadInput(str(e)) from e
    response.headers["Location"] = f"/tickets/{ticket.ticket_no}"  # where the new resource lives
    return ticket


@router.get("", response_model=list[TicketOut])
def list_tickets(
    db: DbSession,
    settings: AppSettings,
    response: Response,
    status: Status | None = None,
    priority: Priority | None = None,
    customer_id: Annotated[int | None, Query(gt=0)] = None,
    q: Annotated[str | None, Query(min_length=2, max_length=100, description="text in subject or body")] = None,
    limit: Annotated[int | None, Query(ge=1, description="page size (default 20, or the maximum if lower)")] = None,
    offset: Annotated[int, Query(ge=0, description="how many to skip")] = 0,
) -> list[Ticket]:
    if limit is None:
        limit = min(20, settings.max_page)
    elif limit > settings.max_page:
        raise BadInput(f"limit must be at most {settings.max_page}")
    response.headers["X-Total-Count"] = str(crud.count_tickets(db, status, priority, customer_id, q))
    return crud.list_tickets(db, status, priority, customer_id, limit, offset, q)


@router.get("/{ticket_no}", response_model=TicketOut, responses=ERRORS)
def read_ticket(ticket_no: str, db: DbSession) -> Ticket:
    return _get_or_404(db, ticket_no)


@router.patch("/{ticket_no}/status", response_model=TicketOut, responses=ERRORS)
def change_status(ticket_no: str, body: StatusUpdate, db: DbSession) -> Ticket:
    ticket = crud.update_status(db, ticket_no, body.status)
    if ticket is None:
        raise NotFound("ticket", ticket_no.upper())
    return ticket


@router.get("/{ticket_no}/events", response_model=list[EventOut], responses=ERRORS)
def ticket_events(ticket_no: str, db: DbSession) -> list[Any]:
    return list(_get_or_404(db, ticket_no).events)


@router.delete("/{ticket_no}", status_code=status.HTTP_204_NO_CONTENT, responses=ERRORS)
def delete_ticket(ticket_no: str, db: DbSession) -> Response:
    if not crud.delete_ticket(db, ticket_no):
        raise NotFound("ticket", ticket_no.upper())
    return Response(status_code=status.HTTP_204_NO_CONTENT)  # 204 = done, nothing to send back
