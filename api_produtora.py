import pika
import json
from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)

# ↓↓↓ COLE A SUA URL DO CLOUDAMQP AQUI ↓↓↓
URL_AMQP = "amqps://muxhjmpv:WFR_lZBPNXtxPVgIqHc7rHD82A45oGG_@jackal.rmq.cloudamqp.com/muxhjmpv"
FILA_DE_SOLICITACOES = 'fila_solicitacoes_relatorios'

def enviar_para_fila(dados):
    """Conecta ao RabbitMQ e envia uma mensagem para a fila de solicitações."""
    parametros = pika.URLParameters(URL_AMQP)
    conexao = pika.BlockingConnection(parametros)
    canal = conexao.channel()
    canal.queue_declare(queue=FILA_DE_SOLICITACOES, durable=True)
    
    canal.basic_publish(
        exchange='',
        routing_key=FILA_DE_SOLICITACOES,
        body=json.dumps(dados),
        properties=pika.BasicProperties(delivery_mode=2) 
    )
    print(f" [API] Solicitação enviada para a fila: {dados}")
    conexao.close()

@app.route('/solicitar-relatorio', methods=['POST'])
def solicitar_relatorio():
    """Endpoint para que o usuário solicite a geração de um relatório."""
    dados_usuario = request.json
    if not dados_usuario or 'id_usuario' not in dados_usuario:
        return jsonify({"erro": "'id_usuario' é um campo obrigatório."}), 400

    id_relatorio = str(uuid.uuid4())
    mensagem = {
        'id_relatorio': id_relatorio,
        'id_usuario': dados_usuario['id_usuario'],
        'filtros': dados_usuario.get('filtros', {}) 
    }
    
    enviar_para_fila(mensagem)
    
    return jsonify({
        "mensagem": "Sua solicitação de relatório foi recebida e está na fila para processamento.",
        "id_relatorio": id_relatorio
    }), 202

if __name__ == '__main__':
    app.run(port=5000, debug=True)