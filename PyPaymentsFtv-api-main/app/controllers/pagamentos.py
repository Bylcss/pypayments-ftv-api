from app.extensions import db
from app.models.pagamentos import Pagamento
from app.models.praticante import Praticante
from datetime import datetime, timedelta

def baixar_pagamento(pagamento_id):
    try:
        pagamento = Pagamento.query.get(pagamento_id)
        if not pagamento:
            return False

        # 1. Marca como pago no banco de dados
        pagamento.pago = True
        pagamento.data_pagamento = datetime.now()

        # 2. Busca o praticante para checar o status
        praticante = Praticante.query.get(pagamento.praticante_id)
        
        # 3. RECORRÊNCIA: Se estiver Ativo, gera o mês seguinte automaticamente
        if praticante and praticante.status == 'Ativo':
            proxima_data = pagamento.data_vencimento + timedelta(days=30)
            
            nova_mensalidade = Pagamento(
                praticante_id=praticante.id,
                plano_id=pagamento.plano_id,
                valor=pagamento.valor,
                data_vencimento=proxima_data,
                pago=False
            )
            db.session.add(nova_mensalidade)
        
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"Erro na recorrência: {e}")
        return False