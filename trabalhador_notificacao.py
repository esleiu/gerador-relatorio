import pika
import json

URL_AMQP = "amqps://muxhjmpv:WFR_lZBPNXtxPVgIqHc7rHD82A45oGG_@jackal.rmq.cloudamqp.com/muxhjmpv"
FILA_DE_NOTIFICACOES = 'fila_notificacoes_relatorios'

def main():
    parametros = pika.URLParameters(URL_AMQP)
    conexao = pika.BlockingConnection(parametros)
    canal = conexao.channel()

    canal.queue_declare(queue=FILA_DE_NOTIFICACOES, durable=True)
    
    print(' [NOTIFICADOR] Aguardando por relatórios concluídos. Pressione CTRL+C para sair.')

    def callback(canal, metodo, propriedades, corpo):
        dados_notificacao = json.loads(corpo)
        id_usuario = dados_notificacao['id_usuario']
        url_download = dados_notificacao['url_download']
        
        print("\n-------------------------------------------")
        print(f" [NOTIFICADOR] Enviando notificação para o usuário: {id_usuario}")
        print(f"     Assunto: Seu relatório está pronto!")
        print(f"     Corpo: Olá! O seu relatório foi gerado com sucesso.")
        print(f"     Faça o download em: {url_download}")
        print("-------------------------------------------\n")
        
        canal.basic_ack(delivery_tag=metodo.delivery_tag) # Confirma que a notificação foi lida

    canal.basic_consume(queue=FILA_DE_NOTIFICACOES, on_message_callback=callback)

    canal.start_consuming()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Interrompido')