from sqlalchemy import (
    Column, 
    String, 
    Integer, 
    DateTime, 
    func, 
    Text, 
    Boolean, 
    Index,
    ForeignKey,
    UniqueConstraint
)
from datetime import datetime
from sqlalchemy.orm import relationship
from app.db.base import Base



class ModelBase:
    ativo = Column(Boolean, default=False, name=False)
    criado_em = Column(DateTime, server_default=func.now(), nullable=False)
    atualizado_em = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=True)

class Cidade(Base, ModelBase):
    __tablename__ = "cidades"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nome = Column(String(100), nullable=False, index=True)
    codigo_ibge = Column(String(7), nullable=True, unique=True, index=True)
    estado_id = Column(Integer, ForeignKey('estados.id', ondelete="CASCADE"), nullable=False, index=True)

    estados = relationship("Estado", back_populates="cidades")
    fornecedores = relationship("Fornecedor", back_populates="cidade")
    __table_args__ = (
        UniqueConstraint('nome', 'estado_id', name='uq_cidade_nome_estado'),
        Index('idx_cidade_estado', 'estado_id'),
        Index('idx_cidade_nome', 'nome'),
        Index('idx_cidade_ativo', 'ativo'),
        Index('idx_cidade_codigo_ibge', 'codigo_ibge'),
    )
    
    def __repr__(self):
        return f"<Cidade(id={self.id}, nome='{self.nome}', estado_id={self.estado_id})>"

class Estado(Base, ModelBase):
    __tablename__ = "estados"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nome = Column(String(255), nullable=False, unique=True)
    sigla = Column(String(2), nullable=False, index=True)
    pais_id = Column(Integer, ForeignKey('pais.id', ondelete="CASCADE"), nullable=False, index=True)

    pais = relationship("Pais", back_populates="estados")
    cidades = relationship("Cidade", back_populates="estado", cascade="all, delete-orphan")
    fornecedores = relationship("Fornecedores", back_populates="estado")

    __table_args__ = (
        UniqueConstraint('sigla', 'pais_id', name='uq_estado_sigla_pais'),
        Index('idx_estado_pais', 'pais_id'),
        Index('idx_estado_ativo', 'ativo'),
    )

    def __repr__(self):
        return f"<Estado(id={self.id}, nome='{self.nome}', sigla='{self.sigla}')>"

class Porte(Base, ModelBase):
    __tablename__ = "porte"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nome = Column(String(25), nullable=False, unique=True) ## MICROEMPRESA, EMPRESA DE PEQUENO PORTE
    
    def __repr__(self):
        return "<nome='{self.nome}')>"

class Pais():
    __tablename__ = "pais"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    nome = Column(String(), nullable=False, unique=True)
    codigo_iso = Column(String(3), nullable=True, unique=True, index=True)
    sigla = Column(String(2), nullable=True, unique=True, index=True)

    estados = relationship("Estados", back_populates="pais", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_pais_nome', 'nome'),
        Index('idx_pais_ativo', 'ativo')
    )
    def __repr__(self):
        return f"<Pais(id={self.id}, nome='{self.nome}')>"

class NaturezaJuridica(Base, ModelBase):
    __tablename__ = "naturezas_juridicas"
    id = Column(Integer, autoincrement=True, primary_key=True, index=True)
    codigo = Column(String(10), nullable=False, unique=True, index=True) # Código da Receita Federal (ex: 2011, 2062)
    descricao = Column(String(255), nullable=False, index=True) # Ex: "Empresa Individual de Responsabilidade Limitada"
    sigla = Column(String(20), nullable=True, index=True) # Ex: "EIRELI", "LTDA", "SA"
    tipo = Column(String(50), nullable=True)  # Ex: "Empresarial", "Cooperativa", "Associação"

    fornecedores = relationship("Fornecedor", back_populates="naturezas_juridicas")
    __table_args__ = (
        Index('idx_natureza_juridica_codigo', 'codigo'),
        Index('idx_natureza_juridica_ativo', 'ativo'),
    )
    
    def __repr__(self):
        return f"<NaturezaJuridica(id={self.id}, codigo='{self.codigo}', descricao='{self.descricao}')>"

class TelefoneFornecedor(Base, ModelBase):
    __tablename__ = "telefones_fornecedor"
    id = Column(Integer, autoincrement=True, primary_key=True, index=True)
    fornecedor_id = Column(Integer, ForeignKey('fornecedores.id', ondelete='CASCADE'), nullable=False, index=True)
    tipo = Column(String(50), nullable=False, index=True)
    numero = Column(String(20), nullable=False)
    observacao  = Column(String(255), nullable=True)
    fornecedor = relationship("Fornecedor", back_populates="telefones")
    
    __table_args__ = (
        Index('idx_telefone_fornecedor', 'fornecedor_id'),
        Index('idx_telefone_tipo', 'tipo'),
    )
    
    def __repr__(self):
        return f"<TelefoneFornecedor(id={self.id}, tipo='{self.tipo}', numero='{self.numero}')>"
    
class EmailFornecedor(Base):
    __tablename__ = "emails_fornecedor"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    fornecedor_id = Column(Integer, ForeignKey('fornecedores.id', ondelete='CASCADE'), nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    principal = Column(Boolean, default=False)
    observacao = Column(String(255), nullable=True)

    fornecedor = relationship("Fornecedor", back_populates="fornecedores")

class RedesSociaisFornecedor(Base):
    __tablename__ = "redes_sociais_fornecedores"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    fornecedor_id = Column(Integer, ForeignKey("fornecedore.id", ondelete="CASCADE"), nullable=False, index=True)
    tipo = Column(String(50), nullable=False, index=True)
    observacao = Column(String(255), nullable=True)

class UserModel(Base):
    __tablename__ = "users"

    id = Column('id', Integer, primary_key=True, nullable=False, autoincrement=True)
    nome_completo = Column(String(255), nullable=False)
    email = Column(String(255), name=False, unique=True)
    cpf = Column(String(14), nullable=True, unique=True)
    foto = Column(Text, nullable=True)
    senha = Column(String(255), nullable=True)

    email_verificado = Column(Boolean, default=False, nullable=False)
    ativo = Column(Boolean, default=False, nullable=False)


    criado_em  = Column(DateTime, server_default=func.now(), nullable=False)
    email_verificado_em = Column(DateTime, nullable=True)
    completado_em = Column(DateTime, nullable=True)

class TokenDeConfirmacaoEmail(Base):
    __tablename__ = "token_de_confirmacao_email"
    id = Column(Integer, primary_key=True, nullable=False, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    token = Column(String(255), nullable=True, unique=True)
    expira_em = Column(DateTime, nullable=True)
    usado = Column(Boolean, default=False, nullable=True)
    criado_em = Column(DateTime, server_default=func.now(), nullable=True)

class Fornecedor(Base, ModelBase):
    __tablename__ = "fornecedores"
    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(2), nullable=False)
    logo = Column(String, nullable=True)

    pais_id = Column(Integer, ForeignKey('pais.id', ondelete="SET_NULL"), nullable=True, index=True)
    estado_id = Column(Integer, ForeignKey('estados.id', ondelete="SET_NULL"), nullable=True, index=True)
    cidade_id = Column(Integer, ForeignKey('cidades.id', ondelete="SET_NULL"), nullable=True, index=True)
    natureza_juridica_id = Column(Integer, ForeignKey('naturezas_juridicas.id', ondelete="SET_NULL"), nullable=True, index=True)
    porte_id = Column(Integer,ForeignKey('porte.id', onupdate="SET_NULL"), nullable=False, index=True)
    

    razao_social = Column(String(255), nullable=False)
    fantasia = Column(String(255), nullable=True)
    inscricao_municipal = Column(String(255), nullable=True)
    inscricao_estadual = Column(String(255), nullable=False)
    cpf = Column(String(14), nullable=True, unique=True)
    cnpj = Column(String(18), nullable=True, unique=True)
    email = Column(String(255), nullable=True)
    telefone = Column(String(20), nullable=False)

    cep = Column(String(255), nullable=True)
    numero = Column(String(20), nullable=True)
    complemeto = Column(String(100), nullable=True)
    empresa_multimidia = Column(Boolean, default=False)
    bairro = Column(String(), nullable=False)
    site = Column(String(255), nullable=True)

    
    # Relacionamentos
    pais = relationship("Pais", foreign_keys=[pais_id])
    estado = relationship("Estado", back_populates="fornecedores")
    cidade = relationship("Cidade", back_populates="fornecedores") 
    natureza_juridica = relationship("NaturezaJuridica", back_populates="fornecedores")

    __table_args__ = (
        Index('idx_fornecedor_tipo_ativo', 'tipo', 'ativo'),
        Index('idx_fornecedor_pais_estado', 'pais_id', 'estado_id'),
        Index('idx_fornecedor_cidade', 'cidade_id'),
        Index('idx_fornecedor_estado_cidade', 'estado_id', 'cidade_id'), 
    )
    def __repr__(self):
        return f"<Fornecedor(id={self.id}, tipo='{self.tipo}', razao_social='{self.razao_social}')>"


    

