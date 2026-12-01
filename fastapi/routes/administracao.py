from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session, select

from models.database import Usuario, get_session
from security.autenticacao import exigir_admin

router = APIRouter()


class UsuarioPublico(BaseModel):
    id: int
    username: str
    role: str


@router.get(
    "/admin/users",
    response_model=list[UsuarioPublico],
    tags=["Administração"]
)
def listar_usuarios(
        admin: Annotated[Usuario, Depends(exigir_admin)],
        session: Annotated[Session, Depends(get_session)]
):
    usuarios = session.exec(select(Usuario)).all()

    return [
        UsuarioPublico(
            id=usuario.id,
            username=usuario.username,
            role=usuario.role
        )
        for usuario in usuarios
    ]