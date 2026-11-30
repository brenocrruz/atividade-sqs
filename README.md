# Atividade Individual 2 — Mensageria (SQS)

Este repositório contém a implementação da atividade de mensageria utilizando o **ElasticMQ** (compatível com Amazon SQS), um produtor e dois consumidores.

## Como rodar

1. **Suba a fila com o Docker:**
   ```bash
   docker run -d --name elasticmq -p 9324:9324 softwaremill/elasticmq-native
   ```

2. **Crie a fila (com Visibility Timeout de 15s):**
   ```bash
   export AWS_ACCESS_KEY_ID=x
   export AWS_SECRET_ACCESS_KEY=x
   export AWS_DEFAULT_REGION=us-east-1
   aws sqs create-queue --queue-name guias --attributes VisibilityTimeout=15 --endpoint-url http://localhost:9324
   ```

3. **Ative o ambiente virtual e instale as dependências:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # No Windows: .\.venv\Scripts\Activate.ps1
   pip install boto3
   ```

4. **Para testar com dois consumidores:**
   - Abra dois terminais e rode `python consumidor.py` em cada um.
   - Em um terceiro terminal, rode `python produtor.py`.

---

## Respostas às Perguntas

### 1. Por que o consumidor só apaga a mensagem depois de processar? O que aconteceria se apagasse antes?
Se o consumidor apagar a mensagem antes de processá-la (antes do `try/except`), e o processo falhar no meio (por exemplo, a máquina desligar), a mensagem já terá sido apagada da fila e será perdida para sempre. Apagar só depois do sucesso (ACK) garante que, se houver falha, a mensagem fique invisível, o *Visibility Timeout* expire, e ela volte para a fila para ser processada novamente por outro consumidor.

### 2. Com dois consumidores, como as mensagens se dividiram? A ordem foi mantida? O que a documentação do SQS diz sobre ordem nas filas padrão?
As mensagens se dividiram de forma intercalada entre os dois PIDs. A ordem **não** foi mantida. A documentação do SQS afirma que as filas padrão (*Standard Queues*) não garantem ordem, oferecendo alto *throughput* em vez disso. Elas tentam entregar na ordem, mas não há garantia.

### 3. A fila padrão garante entrega pelo menos uma vez, e a mesma mensagem pode chegar duas vezes. O que isso exige do consumidor? Como vocês o tornariam idempotente?
Isso exige que o consumidor seja tolerante a duplicatas. Na nossa execução, vimos um erro `ReceiptHandleIsInvalid`, que ocorre justamente quando a mensagem é entregue mais de uma vez e um consumidor tenta apagar após o prazo. Para torná-lo idempotente, usaríamos o `requisicaoId` como chave de idempotência: antes de gerar a guia, verificaríamos num banco de dados se aquela requisição já foi processada.

### 4. Expliquem o visibility timeout com o que viram na mensagem inválida. Para que serve uma DLQ?
O *visibility timeout* é o tempo que a mensagem fica invisível após ser lida. Vi isso na prática com a mensagem inválida: ela falhava, não era apagada, ficava "não visível" por 15s e voltava com o `ApproximateReceiveCount` incrementado (`1`, `2`, `3`...). Uma **DLQ** (*Dead Letter Queue*) serve para capturar mensagens que falharam várias vezes (ex: após 3 tentativas) e ficam "presas" em loop, permitindo analisá-las depois sem travar a fila principal.

### 5. No Rota Vital, qual a diferença entre o hospital chamar a emissão de guia diretamente (síncrono) e passar por uma fila (assíncrono)? O que se ganha e o que se perde?
De forma **síncrona**, o hospital fica "preso" esperando a guia ser gerada, o que é ruim se o sistema estiver lento. Passando por uma fila (**assíncrono**), o hospital só avisa que precisa da guia e segue livre. 
- **O que se ganha:** Resiliência (se o gerador de guias cair, a fila retém os pedidos) e escalabilidade (vários consumidores processam em paralelo). 
- **O que se perde:** A resposta imediata, pois a guia não fica pronta na hora, e a arquitetura fica mais complexa.

---

## Uso de IA
- **Ferramenta:** DeepSeek / ChatGPT.
- **Finalidade:** Auxílio na estruturação do código, esclarecimento de conceitos do SQS (*Visibility Timeout* e Idempotência) e formatação do README.
- **Como validei:** Testei o código localmente, observando a fila e o comportamento da mensagem inválida durante a execução.

## Vídeo de Demonstração
- [Assista ao vídeo da execução aqui](https://youtu.be/qXBwtOolfxo)

## Evidências
As capturas de tela estão na pasta `evidencias/`.
