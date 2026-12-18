from contextlib import asynccontextmanager

from fastapi import FastAPI

from .config import Settings, get_settings
from .db import Base, make_engine, make_session_factory
from .errors import install_error_handlers
from .routes import sessions


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = make_engine(settings.database_url)
        Base.metadata.create_all(engine)
        app.state.session_factory = make_session_factory(engine)
        yield
        engine.dispose()

    app = FastAPI(title="MiniAgent API", lifespan=lifespan)
    app.state.settings = settings
    app.state.busy_sessions = set()
    install_error_handlers(app)
    app.include_router(sessions.router)
    return app


app = create_app()
