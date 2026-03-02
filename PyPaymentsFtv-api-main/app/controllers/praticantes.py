from app.extensions import db
from app.models.praticante import Praticante
from app.models.planos import Plano 
from app.models.pagamentos import Pagamento 
from datetime import datetime, timedelta

def criar_praticante(nome, telefone, personal=0, plano_id=None):
    try:
        # 1. Cria o praticante primeiro
        praticante = Praticante(
            nome=nome,
            telefone=telefone,
            personal=personal,
            plano_id=plano_id,
            ativo=1
        )
        db.session.add(praticante)
        db.session.commit()

        # 2. Se houver um plano, gera o pagamento
        if plano_id and str(plano_id).isdigit():
            plano = Plano.query.get(int(plano_id))
            
            if plano:
                nova_mensalidade = Pagamento(
                    praticante_id=praticante.id,
                    plano_id=plano.id,
                    valor=plano.valor,
                    data_vencimento=datetime.now() + timedelta(days=30),
                    pago=False,
                    data_pagamento=None 
                )
                db.session.add(nova_mensalidade)
                db.session.commit()
                print(f"Sucesso: Praticante {praticante.id} e Pagamento gerados.")
        
        return praticante
    except Exception as e:
        db.session.rollback()
        print(f"ERRO CRÍTICO NO CADASTRO: {str(e)}")
        raise e

# --- FUNÇÕES QUE ESTAVAM FALTANDO ---

# ... (mantenha a função criar_praticante que já corrigimos antes)

def listar_praticantes():
    """Retorna a lista de todos os praticantes"""
    return Praticante.query.all()

def buscar_praticante(id): # Nome alterado de buscar_praticante_por_id para buscar_praticante
    """Busca um praticante específico pelo ID"""
    return Praticante.query.get(id)

def atualizar_praticante(id, dados):
    """Atualiza os dados de um praticante existente"""
    praticante = Praticante.query.get(id)
    if praticante:
        praticante.nome = dados.get('nome', praticante.nome)
        praticante.telefone = dados.get('telefone', praticante.telefone)
        praticante.plano_id = dados.get('plano_id', praticante.plano_id)
        db.session.commit()
    return praticante

def deletar_praticante(id):
    """Remove um praticante do banco de dados"""
    praticante = Praticante.query.get(id)
    if praticante:
        db.session.delete(praticante)
        db.session.commit()
        return True
    return False