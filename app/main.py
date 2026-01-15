from fastapi import FastAPI
from app.db.session import init_db
from app.utils.fastapi_admin.app import app as admin_app
from app.utils.fastapi_admin.providers.login import UsernamePasswordProvider as LoginProvider
from app.db.models import Admin
# import redis.asyncio as redis
from app.config import get_settings
from app.config import BASE_DIR
from starlette.responses import RedirectResponse
from starlette.staticfiles import StaticFiles
from tortoise.contrib.fastapi import register_tortoise
import os
from datetime import datetime, timezone
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER, HTTP_404_NOT_FOUND,HTTP_401_UNAUTHORIZED
from fastapi import Depends, HTTPException
from app.utils.fastapi_admin.app import app as ap
from app.utils.fastapi_admin.depends import get_resources
from app.utils.fastapi_admin.template import templates
from app.db.models import Agency,Log
from app.utils.fastapi_admin.providers.permission import PermissionProvider
from app.utils.fastapi_admin.providers.admin_log import AdminLogProvider
from app.routers.user import router

app = FastAPI()

settings = get_settings()

app.mount(
    "/static",
    StaticFiles(directory=os.path.join(BASE_DIR, "static")),
    name="static",
)
# app.mount("/static",StaticFiles(directory="./app/utils/fastapi_admin/templates/"),name="static")


@app.get("/")
async def index():
    return RedirectResponse(url="/admin")


@app.on_event("startup")
async def on_startup():
    await init_db()
    
    await admin_app.configure(
        logo_url="/static/img/logo.png",
        favicon_url="https://raw.githubusercontent.com/fastapi-admin/fastapi-admin/dev/images/favicon.png",
        providers=[
            LoginProvider(
                login_logo_url="/static/img/logo.png",
                admin_model=Admin,
                
            ),
            PermissionProvider(
                Admin,
                # Resource,
                # Permission,
            ),
            AdminLogProvider(Log)
        ],
        
    )
    
    app.mount("/admin", admin_app)
    app.include_router(router)



    register_tortoise(
        app,
        config={
            "connections": {
                "default": {
                    "engine": "tortoise.backends.asyncpg",
                    "credentials": {
                        "database": settings.db_name,
                        "host": settings.db_host,
                        "password": settings.db_password,
                        "user": settings.db_user,
                        # "port": int(settings.db_port),
                    }
                }
            },
            "apps": {
                "models": {
                    "models": ["app.db.models", "aerich.models"],
                    "default_connection": "default",
                }
            },
        },
        generate_schemas=True,
    )

from app.utils.fastapi_admin.exceptions import forbidden_error_exception, not_found_error_exception, server_error_exception,unauthorized_error_exception
from starlette.status import HTTP_403_FORBIDDEN, HTTP_404_NOT_FOUND, HTTP_500_INTERNAL_SERVER_ERROR

admin_app.add_exception_handler(HTTP_500_INTERNAL_SERVER_ERROR, server_error_exception)
admin_app.add_exception_handler(HTTP_404_NOT_FOUND, not_found_error_exception)
admin_app.add_exception_handler(HTTP_403_FORBIDDEN, forbidden_error_exception)
admin_app.add_exception_handler(HTTP_401_UNAUTHORIZED, unauthorized_error_exception)
