from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.praticante import Praticante
from app.models.planos import Plano
from app.models.pagamentos import Pagamento 
from datetime import datetime

praticante_bp = Blueprint('praticante_bp', __name__)

@praticante_bp.route('/praticantes', methods=['GET', 'POST'])
def gerenciar_praticantes():
    if request.method == 'GET':
        status_filtro = int(request.args.get('status_filtro', '1'))
        # INCLUÍDO: Captura o termo de busca da URL
        busca = request.args.get('busca', '').strip() 
        
        query = db.session.query(Praticante, Plano.nome).join(
            Plano, Praticante.plano_id == Plano.id
        )

        # Se o filtro for 0 (Inativos), traz também o status 2 (Pausa)
        if status_filtro == 0:
            query = query.filter(Praticante.ativo.in_([0, 2]))
        else:
            query = query.filter(Praticante.ativo == status_filtro)
            
        # INCLUÍDO: Filtro de busca por nome sem alterar a lógica de status
        if busca:
            query = query.filter(Praticante.nome.ilike(f"%{busca}%"))
        
        praticantes = query.all()
        
        lista = []
        for p, plano_nome in praticantes:
            lista.append({
                "id": p.id,
                "nome": p.nome,
                "telefone": p.telefone,
                "plano_id": p.plano_id,
                "plano_nome": plano_nome,
                "ativo": int(p.ativo), 
                "data_nascimento": p.data_nascimento.strftime('%Y-%m-%d') if p.data_nascimento else None
            })
        return jsonify(lista), 200

    if request.method == 'POST':
        dados = request.get_json()
        try:
            novo_praticante = Praticante(
                nome=dados.get('nome'),
                telefone=dados.get('telefone'),
                plano_id=dados.get('plano_id'),
                status='Ativo',
                ativo=int(dados.get('ativo', 1)), 
                data_nascimento=datetime.strptime(dados.get('data_nascimento'), '%Y-%m-%d').date() if dados.get('data_nascimento') else None
            )
            db.session.add(novo_praticante)
            db.session.flush() 

            plano = Plano.query.get(novo_praticante.plano_id)
            
            novo_pagamento = Pagamento(
                praticante_id=novo_praticante.id,
                plano_id=novo_praticante.plano_id,
                valor=plano.valor if plano else 0,
                data_vencimento=datetime.now(),
                pago=False
            )
            db.session.add(novo_pagamento)
            db.session.commit()
            
            return jsonify({"mensagem": "Sucesso!"}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({"erro": str(e)}), 500

@praticante_bp.route('/praticantes/<int:id>', methods=['PUT', 'DELETE'])
def gerenciar_praticante_individual(id):
    praticante = Praticante.query.get(id)
    if not praticante: 
        return jsonify({"erro": "Não encontrado"}), 404

    # ROTA DE EXCLUSÃO
    if request.method == 'DELETE':
        try:
            # Remove pagamentos vinculados antes de excluir o praticante
            Pagamento.query.filter_by(praticante_id=id).delete()
            db.session.delete(praticante)
            db.session.commit()
            return jsonify({"mensagem": "Excluído com sucesso!"}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({"erro": str(e)}), 500

    # ROTA DE EDIÇÃO (PUT)
    if request.method == 'PUT':
        dados = request.get_json()
        praticante.nome = dados.get('nome', praticante.nome)
        praticante.telefone = dados.get('telefone', praticante.telefone)
        praticante.plano_id = dados.get('plano_id', praticante.plano_id)
        
        if 'ativo' in dados:
            praticante.ativo = int(dados.get('ativo'))

        db.session.commit()
        return jsonify({"mensagem": "Atualizado!"}), 200