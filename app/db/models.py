from sqlalchemy import Column, String, Integer, DateTime, func, Text, Boolean
from app.db.base import Base
from datetime import datetime



class UserModel(Base):
    __tablename__ = "users"

    id = Column('id', Integer, primary_key=True, nullable=False, autoincrement=True)
    nome_completo = Column(String(255), nullable=False)
    email = Column(String(255), name=False, unique=True)
    cpf = Column(String(14), nullable=False, unique=True)
    foto = Column(Text, nullable=True)
    senha = Column(String(255), nullable=False)

    email_varificado = Column(Boolean, default=False, nullable=False)
    ativo = Column(Boolean, default=False, nullable=False)


    criado_em  = Column(DateTime, server_default=func.now(), nullable=False)
    email_verifica_em = Column(DateTime, nullable=False)
    completado_em = Column(DateTime, nullable=False)


class TokenDeConfirmacaoEmail(Base):
    id = Column(Integer, primary_key=True, nullable=False, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    token = Column(String(255), nullable=False, unique=True)
    expira_em = Column(DateTime, nullable=False)
    usado = Column(Boolean, default=False, nullable=False)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)

    

