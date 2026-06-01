
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from src.controlers import acount, auth, transaction
from src.exceptions import AccountNotFoundException, BusinessError
from src.database import database


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    yield
    await database.disconnect()


tags_metadata = [
    {
        "name": "auth",
        "description": "Operations for authentication.",
    },
    {
        "name": "account",
        "description": "Operations to maintain accounts.",
    },
    {
        "name": "transaction",
        "description": "Operations to maintain transactions.",
    },
]


app = FastAPI(
    title="Transactions API",
    version="1.0.0",
    summary="Microservice to maintain withdrawal and deposit operations from current accounts.",
    description="""
Transactions API is a microservice for recording current account transactions.

## Acount

* **Create account**.
* **List accounts**.
* **List account transactions by ID**.

## Transaction

* **Create transaction**.
""",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(auth.router, tags=["auth"])
app.include_router(acount.router, tags=["account"])
app.include_router(transaction.router, tags=["transaction"])


@app.exception_handler(AccountNotFoundException)
async def account_not_found_exception_handler(request: Request, exc: AccountNotFoundException):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Account not found."},
    )

@app.exception_handler(BusinessError)
async def business_error_exception_handler(request: Request, exc: BusinessError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )
