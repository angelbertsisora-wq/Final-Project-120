import time

from sqlalchemy.exc import OperationalError

from app import create_app, db
from app.seed import seed_if_empty

app = create_app()


def init_database():
    """Create tables and seed sample tasks once PostgreSQL is accepting connections."""
    for attempt in range(15):
        try:
            with app.app_context():
                db.create_all()
                seed_if_empty(db.session)
            return
        except OperationalError:
            if attempt == 14:
                raise
            time.sleep(2)


init_database()
