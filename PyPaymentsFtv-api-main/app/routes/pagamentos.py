from flask import Blueprint, request, jsonify
from app.models.praticante import Praticante
from app.models.pagamentos import Pagamento
from app.models.planos import Plano # Importado para o relatório de adesão
from app.extensions import db
from datetime import datetime
from sqlalchemy import func # Importado para permitir contagem e soma (count/sum)

pagamentos_bp = Blueprint("pagamentos", __name__)

@pagamentos_bp.route("/pagamentos/pendentes", methods=["GET"])
def get_pendentes():
    # INCLUÍDO: Captura o termo de busca da URL
    busca = request.args.get('busca', '').strip()
    
    # JOIN para trazer o nome e filtro para ignorar pagamentos de alunos excluídos ou totalmente inativos
    query = db.session.query(
        Pagamento.id,
        Pagamento.valor,
        Pagamento.data_vencimento,
        Praticante.nome
    ).join(Praticante, Pagamento.praticante_id == Praticante.id)\
     .filter(Pagamento.pago == False)\
     .filter(Praticante.ativo.in_([1, 2]))

    # INCLUÍDO: Filtro de busca por nome se o parâmetro for enviado
    if busca:
        query = query.filter(Praticante.nome.ilike(f"%{busca}%"))

    resultados = query.all()

    return jsonify([
        {
            "id": r.id,
            "valor": float(r.valor),
            "data_vencimento": r.data_vencimento.strftime("%Y-%m-%d"),
            "praticante_nome": r.nome
        }
        for r in resultados
    ]), 200

@pagamentos_bp.route("/pagamentos/baixar/<int:id>", methods=["PUT"])
def baixar_pagamento(id):
    p = Pagamento.query.get(id)
    if p:
        p.pago = True
        p.data_pagamento = datetime.now() 
        db.session.commit()
        return jsonify({"msg": "Pago com sucesso"}), 200
    return jsonify({"erro": "Não encontrado"}), 404

# ROTA ADICIONAL: Histórico de pagamentos concluídos
@pagamentos_bp.route("/pagamentos/historico", methods=["GET"])
def get_historico():
    resultados = db.session.query(
        Pagamento.id,
        Pagamento.valor,
        Pagamento.data_pagamento,
        Praticante.nome
    ).join(Praticante, Pagamento.praticante_id == Praticante.id)\
     .filter(Pagamento.pago == True)\
     .order_by(Pagamento.data_pagamento.desc()).all()

    return jsonify([
        {
            "id": r.id,
            "valor": float(r.valor),
            "data_pagamento": r.data_pagamento.strftime("%Y-%m-%d") if r.data_pagamento else None,
            "praticante_nome": r.nome
        }
        for r in resultados
    ]), 200

# NOVA ROTA: Relatórios para o Dashboard
@pagamentos_bp.route("/relatorios/geral", methods=["GET"])
def relatorio_geral():
    hoje = datetime.now()
    
    # 1. Relatório de faturamento no mês atual (apenas pagamentos confirmados)
    faturamento_mes = db.session.query(func.sum(Pagamento.valor))\
        .filter(Pagamento.pago == True)\
        .filter(func.extract('month', Pagamento.data_pagamento) == hoje.month)\
        .filter(func.extract('year', Pagamento.data_pagamento) == hoje.year)\
        .scalar() or 0

    # 2. Relatório de Planos mais aderidos (Ranking)
    planos_query = db.session.query(
        Plano.nome, 
        func.count(Praticante.id).label('total')
    ).join(Praticante, Praticante.plano_id == Plano.id)\
     .group_by(Plano.nome)\
     .order_by(func.count(Praticante.id).desc()).all()

    return jsonify({
        "faturamento_mes": float(faturamento_mes),
        "planos": [{"nome": p.nome, "quantidade": p.total} for p in planos_query]
    }), 200