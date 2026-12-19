from datetime import date
from typing import List
from sqlalchemy import String, Date, ForeignKey, CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
from services.validacao import calcular_assertividade

class Usuario(Base):
    __tablename__ = 'usuario'
    #uso de ia
    __table_args__ = {'sqlite_autoincrement': True}
    
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable = False)
    idade: Mapped[int] = mapped_column(nullable = False)
    condicao: Mapped[str] = mapped_column(String(100), nullable = False)
    data_cadastro: Mapped[date] = mapped_column(Date, nullable = False, default=date.today)

    avaliacoes: Mapped[List['Avaliacao']] = relationship(back_populates='usuario')

class Avaliacao(Base):
    __tablename__ = 'avaliacao'

    #uso de ia
    __table_args__ = (
        CheckConstraint('total_tentativas > 0', name='ck_total_positivo'),
        CheckConstraint('acertos >= 0 AND acertos <= total_tentativas', name='ck_acertos_validos'),
        {'sqlite_autoincrement': True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    data_teste: Mapped[date] = mapped_column(Date, nullable = False)
    tipo_teste: Mapped[str] = mapped_column(String(20), nullable = False)
    total_tentativas: Mapped[int] = mapped_column(nullable = False)
    acertos: Mapped[int] = mapped_column(nullable = False)
    observacoes: Mapped[str] = mapped_column(Text, nullable = False, default='')
    sugestao_melhoria: Mapped[str] = mapped_column(Text, nullable = False, default='')

    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuario.id'), nullable = False)
    usuario: Mapped['Usuario'] = relationship(back_populates='avaliacoes')

    #uso de ia
    @property
    def assertividade(self):
        return calcular_assertividade(self.acertos, self.total_tentativas)
