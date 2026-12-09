from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from app.routers import attendance, auth, children, directory, pages, payments

app = FastAPI(
    title="ІС «Дитячий садок»",
    description="Система внутрішнього обліку закладу дошкільної освіти «Веселка»",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.exception_handler(IntegrityError)
def integrity_error_handler(request: Request, exc: IntegrityError):
    diag = getattr(exc.orig, "diag", None)
    message = (
        getattr(diag, "message_primary", None)
        or "Дані не пройшли перевірку обмежень бази даних"
    )
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": message})


@app.get("/api/health", tags=["Система"])
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(children.router)
app.include_router(directory.router)
app.include_router(attendance.router)
app.include_router(payments.router)
app.include_router(pages.router)