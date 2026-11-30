import json
import boto3

# Cliente SQS apontando para o ElasticMQ local.
# As credenciais são falsas ("x") de propósito: o ElasticMQ aceita qualquer valor,
# mas a biblioteca boto3 exige que existam.
sqs = boto3.client(
    "sqs",
    endpoint_url="http://localhost:9324",
    region_name="us-east-1",
    aws_access_key_id="x",
    aws_secret_access_key="x",
)

# Descobre a URL da fila pelo nome (evita hardcode da URL)
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]

# 20 pedidos válidos, cada um com um requisicaoId único
for i in range(1, 21):
    pedido = {"requisicaoId": f"R-{i:03d}", "hospital": "H-Recife"}
    sqs.send_message(QueueUrl=url, MessageBody=json.dumps(pedido))

# 1 pedido inválido: sem "requisicaoId".
# O consumidor vai falhar ao processar e NÃO vai confirmar (ACK),
# então essa mensagem voltará à fila após o Visibility Timeout.
sqs.send_message(QueueUrl=url, MessageBody=json.dumps({"hospital": "H-Recife"}))

print("21 mensagens enviadas")