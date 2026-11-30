import json
import os
import boto3

# Cliente SQS apontando para o ElasticMQ local.
sqs = boto3.client(
    "sqs",
    endpoint_url="http://localhost:9324",
    region_name="us-east-1",
    aws_access_key_id="x",
    aws_secret_access_key="x",
)

# Descobre a URL da fila
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]

def processar(pedido):
    # Se não tiver requisicaoId, lança um erro (mensagem inválida)
    if "requisicaoId" not in pedido:
        raise ValueError("mensagem sem requisicaoId")
    # Imprime o PID do processo e a guia gerada
    print(os.getpid(), "guia G-" + pedido["requisicaoId"], pedido.get("hospital"))

while True:
    # Recebe mensagens (espera até 10s e pega até 10 de uma vez)
    resp = sqs.receive_message(
        QueueUrl=url,
        MaxNumberOfMessages=10,
        WaitTimeSeconds=10,
        MessageSystemAttributeNames=["ApproximateReceiveCount"],
    )

    for m in resp.get("Messages", []):
        try:
            processar(json.loads(m["Body"]))
            # ACK: só apaga DEPOIS de processar com sucesso
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
        except Exception as e:
            # Em caso de falha, NÃO apaga. A mensagem volta após 15s.
            print("falhou; volta para a fila:", e, m.get("Attributes"))