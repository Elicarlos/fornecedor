import email
from passlib.context import CryptContext
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import HttpUrl
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
import secrets
import hashlib
from app.db.connection import Session
from app.db.models import UserModel, TokenDeConfirmacaoEmail
from app.schemas import (
    UsurarioRespose,
    CadastrUsuarioPasso1,
    CadastroUsuarioPasso2,
    EmailConfirmacao,
    CadastroUsuarioReponse
)
from app.core.config import get_settings

setting = get_settings()


router = APIRouter()

def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()

def generate_confirmation_token() -> str:
    """ Gera um token para confirmação do email """

    return secrets.token_urlsafe(32)

def envio_email_con_confirma(email: str, token: str):
    """ Envio de email de confirmação 
    TODO: Implementar envio de email com (Sandgrid, mailgun)
    """

    url_confirmacao = f"https://seu-dominio.com/confirmar-email?token={token}"

    print(f"Email enviado para {email}")
    print(f"Link de confirmação: {url_confirmacao}")


    # Exemplo com biblioteca de email:
    # from sendgrid import SendGridAPIClient
    # message = Mail(
    #     from_email='noreply@seu-dominio.com',
    #     to_emails=email,
    #     subject='Confirme seu cadastro',
    #     html_content=f'<a href="{confirmation_url}">Clique aqui para confirmar</a>'
    # )
    # sg.send(message)

@router.post("/cadastro-passo1", 
response_model=CadastroUsuarioReponse,
status_code=status.HTTP_201_CREATED
)
async def cadastro_passo1(user_data: CadastrUsuarioPasso1, db: Session = Depends(get_db)):
    """ Primeira etapa do cadastro: Nome completo e email
        Dispara email de confirmacao    
    """

    usuario_exitente = db.query(UserModel).filter(UserModel.email == user_data.email).first()

    if usuario_exitente:
        raise HTTPException (
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado"
        )


    novo_usuario = UserModel(
        nome_completo = user_data.nome_completo,
        email=user_data.email,
        email_verificado = False,
        ativo = False
    )

    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)

    token = generate_confirmation_token()
    expira_em = datetime.utcnow() + timedelta(hours=24)

    confirmacao_email = TokenDeConfirmacaoEmail(
        user_id=novo_usuario.id,
        token=token,
        expira_em=expira_em
    )

    db.add(confirmacao_email)
    db.commit()

    envio_email_con_confirma(user_data.email, token)

    return CadastroUsuarioReponse(
        mensagem="Cadastro iniciado! Verifique seu email para confirmar o seu cadastro.",
        email=user_data.email
    )

@router.post("/confirmar-email", status_code=status.HTTP_200_OK)
async def confirmar_email(email: EmailConfirmacao, db: Session = Depends(get_db)):
    """ Confirma email do usuario por meio do token recebido por email """

    token_record = db.query(TokenDeConfirmacaoEmail).filter(
        and_(
            TokenDeConfirmacaoEmail.token == email.token,
            TokenDeConfirmacaoEmail.usado == False,
            TokenDeConfirmacaoEmail.expira_em > datetime.utcnow()

        )
    ).first()

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token invalido ou expirado"
        )

    usuario = db.query(UserModel).filter(UserModel.id == token_record.user_id).first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail= "Usuario nao encontrado"
        )

    usuario.email_verificado = True
    usuario.email_verificado_em = datetime.utcnow()

    token_record.usado = True

    db.commit()

    return {
        "mensagem" : "Email confirmado com sucesso",
        "usuario_id": usuario.id,
        "next_step": "complete-registration"

    }

@router.post("/cadatro-passo2/{usuario_id}", response_model=UsurarioRespose, status_code=status.HTTP_200_OK)
async def cadastro_passo2(usuario_id: int, user_data: CadastroUsuarioPasso2, db: Session = Depends(get_db)):
    """ Segunda etapa do cadastro: CPF, telefone e foto """

    usuario = db.query(UserModel).filter(UserModel.id == usuario_id).first()

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario nao encontrado"
        )

    if not usuario.email_varificado:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email nao confirmado"
        )

    if usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario já ativo"
        )

    existe_cpf = db.query(UserModel).filter(
        and_(
            UserModel.cpf == user_data.cpf,
            UserModel.id != usuario_id
        )
    ).first()

    if existe_cpf:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail = "CPF ja cadastrado"
        )

    usuario.cpf = user_data.cpf
    usuario.telefone = user_data.telefone
    usuario.foto = user_data.foto
    usuario.senha = pwd_context.hash(user_data.senha)
    usuario.ativo = True
    usuario.completado_em = datetime.utcnow()

    db.commit()
    db.refresh(usuario)

    return UsurarioRespose(
        id=usuario.id,
        nome_completo=usuario.nome_completo,
        email=usuario.email,
        email_verificado=usuario.email_verificado, 
        ativo=usuario.ativo,
        criado_em=usuario.criado_em
    )