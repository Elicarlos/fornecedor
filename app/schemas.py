import re
from pydantic import BaseModel, validator, EmailStr
from  typing import Optional
from datetime import datetime


class CadastrUsuarioPasso1(BaseModel):
    nome_completo: str
    email: EmailStr

    @validator('nome_completo')
    def validate_nome_completo(cls, v):
        
        if not v or len(v.strip()) < 3:
            raise ValueError("Nome completo deve ter pelo memos 3 caracteres")
        return v.strip()
    


class CadastroUsuarioPasso2(BaseModel):
    cpf: str
    telefone: str
    foto: Optional[str] = None
    senha: str

    @validator('cpf')
    def validate_cpf(cls, v):
        cpf = re.sub(r'[^0-9]', '', v)
        if len(cpf) != 11:
            raise ValueError("CPF deve ter 11  digitos")
        
        return cpf
    
    @validator('senha')
    def validate_senha(cls, v):
        if len(v) < 8:
            raise ValueError("Senha deve ter pelo menos 8 caracteres.")
        
        return v
    
    @validator('telefone')
    def validate_telefone(cls, v):
        telefone = re.sub(r'[^0-9]', '', v)

        if len(telefone) < 10:
            raise ValueError('Telefone inválido')
        
        return telefone
    
class EmailConfirmacao(BaseModel):
    email: EmailStr

class CadastroUsuarioReponse(BaseModel):
    mensagem: str
    email: str

class UsurarioRespose(BaseModel):
    id: int
    nome_completo: str
    email: str
    email_verificado: bool
    ativo: bool
    criado_em: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    


