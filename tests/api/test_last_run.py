from contextlib import contextmanager

from sqlalchemy import event

from app.db.models import Client, Recipient, ReportRun, RunStatus


def add_run(session, client_id, period, status):
    session.add(ReportRun(client_id=client_id, period=period, status=status))
    session.commit()


@contextmanager
def count_queries(session):
    queries = []
    engine = session.get_bind()

    def record(conn, cursor, statement, parameters, context, executemany):
        queries.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        yield queries
    finally:
        event.remove(engine, "before_cursor_execute", record)


def client_by_id(body, client_id):
    return next(c for c in body if c["id"] == client_id)


def test_last_run_is_the_latest_period(api, session):
    add_run(session, 1, "2026-10", RunStatus.SENT)
    add_run(session, 1, "2026-11", RunStatus.SENT)

    body = api.get("/clients").json()

    assert client_by_id(body, 1)["last_run"] == {"period": "2026-11", "status": "sent"}


def test_last_run_keeps_a_failed_latest_run(api, session):
    add_run(session, 1, "2026-11", RunStatus.FAILED)
    add_run(session, 1, "2026-10", RunStatus.SENT)

    body = api.get("/clients").json()

    assert client_by_id(body, 1)["last_run"] == {"period": "2026-11", "status": "failed"}


def test_last_run_is_null_without_runs(api, session):
    add_run(session, 1, "2026-11", RunStatus.SENT)

    body = api.get("/clients").json()

    assert client_by_id(body, 2)["last_run"] is None


def test_get_client_returns_last_run(api, session):
    add_run(session, 1, "2026-09", RunStatus.SENT)
    add_run(session, 1, "2026-11", RunStatus.PENDING)

    assert api.get("/clients/1").json()["last_run"] == {"period": "2026-11", "status": "pending"}
    assert api.get("/clients/2").json()["last_run"] is None


def test_listing_clients_uses_a_fixed_number_of_queries(api, session):
    add_run(session, 1, "2026-11", RunStatus.SENT)
    with count_queries(session) as few:
        api.get("/clients")

    for n in range(3, 9):
        session.add(Client(
            id=n, name=f"Cliente {n}", slug=f"cliente-{n}", ga_property_id=str(n),
            recipients=[Recipient(email=f"contato@cliente{n}.com.br")],
        ))
        session.add(ReportRun(client_id=n, period="2026-11", status=RunStatus.SENT))
    session.commit()
    session.expire_all()

    with count_queries(session) as many:
        response = api.get("/clients")

    assert len(response.json()) == 8
    assert len(many) == len(few)
