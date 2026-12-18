from contextlib import asynccontextmanager

from fastapi import FastAPI

from .agent import make_client
from .config import Settings, get_settings
from .db import Base, make_engine, make_session_factory
from .errors import install_error_handlers
from .mcp_client import McpService
from .routes import chat, insights, sessions


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine = make_engine(settings.database_url)
        Base.metadata.create_all(engine)
        app.state.session_factory = make_session_factory(engine)
        app.state.ai = make_client(settings)
        app.state.mcp = McpService()
        await app.state.mcp.start()
        try:
            yield
        finally:
            await app.state.mcp.stop()
            if app.state.ai:
                await app.state.ai.aio.aclose()
            engine.dispose()

    app = FastAPI(title="MiniAgent API", lifespan=lifespan)
    app.state.settings = settings
    app.state.busy_sessions = set()
    install_error_handlers(app)
    app.include_router(sessions.router)
    app.include_router(chat.router)
    app.include_router(insights.router)
    return app


app = create_app()
