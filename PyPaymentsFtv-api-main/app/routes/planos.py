from flask import Blueprint, request, jsonify
from app.controllers.planos import (
    criar_plano,
    listar_planos,
    buscar_plano,
    atualizar_plano,
    deletar_plano
)

planos_bp = Blueprint("planos", __name__)

@planos_bp.route("/planos", methods=["GET", "POST"])
def gerenciar_planos():
    if request.method == "POST":
        data = request.json
        plano = criar_plano(nome=data["nome"], valor=data["valor"])
        return jsonify({"id": plano.id, "nome": plano.nome, "valor": float(plano.valor)}), 201
    
    planos = listar_planos()
    return jsonify([{"id": p.id, "nome": p.nome, "valor": float(p.valor)} for p in planos]), 200

@planos_bp.route("/planos/<int:plano_id>", methods=["GET", "PUT", "DELETE"])
def plano_individual(plano_id):
    if request.method == "GET":
        plano = buscar_plano(plano_id)
        if not plano: return jsonify({"erro": "Não encontrado"}), 404
        return jsonify({"id": plano.id, "nome": plano.nome, "valor": float(plano.valor)}), 200

    if request.method == "PUT":
        data = request.json
        plano = atualizar_plano(plano_id, data)
        if not plano: return jsonify({"erro": "Não encontrado"}), 404
        return jsonify({"mensagem": "Atualizado com sucesso"}), 200

    if request.method == "DELETE":
        try:
            sucesso = deletar_plano(plano_id)
            if not sucesso: return jsonify({"erro": "Não encontrado"}), 404
            return jsonify({"mensagem": "Deletado com sucesso"}), 200
        except Exception as e:
            # Caso o plano esteja vinculado a algum aluno
            return jsonify({"erro": "Não é possível excluir um plano que possui alunos vinculados"}), 400