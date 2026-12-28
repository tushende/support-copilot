# migrations/ (Day 11 Lab 4)

Alembic keeps every change to the database structure here, as numbered Python files in `versions/`.

    alembic revision --autogenerate -m "init tables"   # write a new migration by comparing models.py with the database
    alembic upgrade head                               # apply all migrations that have not run yet
    alembic current                                    # which migration the database is on
    alembic history                                    # list all migrations
    alembic downgrade -1                               # undo the last migration

`versions/` starts empty: YOU create the first migration in Lab 4. Commit the files it creates.
Never edit a migration that others have already run; write a new one instead.
