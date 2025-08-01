import pika
import json
import time
import random

# ↓↓↓ COLE A SUA URL DO CLOUDAMQP AQUI ↓↓↓
URL_AMQP = "amqps://muxhjmpv:WFR_lZBPNXtxPVgIqHc7rHD82A45oGG_@jackal.rmq.cloudamqp.com/muxhjmpv" 
FILA_DE_SOLICITACOES = 'fila_solicitacoes_relatorios'
FILA_DE_NOTIFICACOES = 'fila_notificacoes_relatorios'

def publicar_notificacao(dados):
    """Publica uma notificação de que o relatório foi concluído."""
    parametros = pika.URLParameters(URL_AMQP)
    conexao = pika.BlockingConnection(parametros)
    canal = conexao.channel()
    canal.queue_declare(queue=FILA_DE_NOTIFICACOES, durable=True)
    canal.basic_publish(
        exchange='',
        routing_key=FILA_DE_NOTIFICACOES,
        body=json.dumps(dados),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    conexao.close()

def gerar_relatorio(corpo_da_mensagem):
    """Simula a geração de um relatório demorado."""
    dados_solicitacao = json.loads(corpo_da_mensagem)
    id_relatorio = dados_solicitacao['id_relatorio']
    print(f" [TRABALHADOR] Recebido pedido para gerar relatório: {id_relatorio}")
    
    print(" [TRABALHADOR] Coletando dados e montando o relatório...")
    time.sleep(random.randint(5, 15)) 
    
    url_download = f"http://cdn.minhaempresa.com/relatorios/{id_relatorio}.pdf"
    print(f" [TRABALHADOR] Relatório {id_relatorio} gerado com sucesso!")
    
    mensagem_notificacao = {
        'id_relatorio': id_relatorio,
        'id_usuario': dados_solicitacao['id_usuario'],
        'status': 'CONCLUIDO',
        'url_download': url_download
    }
    publicar_notificacao(mensagem_notificacao)

def main():
    parametros = pika.URLParameters(URL_AMQP)
    conexao = pika.BlockingConnection(parametros)
    canal = conexao.channel()

    canal.queue_declare(queue=FILA_DE_SOLICITACOES, durable=True)
    canal.queue_declare(queue=FILA_DE_NOTIFICACOES, durable=True)
    
    print(' [TRABALHADOR] Aguardando por solicitações de relatório. Pressione CTRL+C para sair.')

    def callback(canal, metodo, propriedades, corpo):
        gerar_relatorio(corpo)
        canal.basic_ack(delivery_tag=metodo.delivery_tag) 

    canal.basic_qos(prefetch_count=1) 
    canal.basic_consume(queue=FILA_DE_SOLICITACOES, on_message_callback=callback)

    canal.start_consuming()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Interrompido')

def gerar_relatorio_real(id_relatorio, id_usuario):
    caminho_arquivo = f"relatorio_{id_relatorio}.txt"
    with open(caminho_arquivo, 'w', encoding='utf-8') as f:
        f.write(f"Relatório do usuário: {id_usuario}\n")
        f.write("Dados simulados...\n")
        f.write("Outro dado qualquer.\n")
    return caminho_arquivo
