# WhatsApp Connector API

API para envio de mensagens via WhatsApp usando Twilio, desenvolvida com FastAPI.

## 📋 Funcionalidades

- Envio de mensagens para WhatsApp via Twilio
- Validação de dados de entrada com Pydantic v2
- Formatação automática de data para o padrão brasileiro
- Validação de telefone no formato brasileiro
- Validação de quantidade com unidade
- Validação de data e hora no formato ISO 8601

## 🚀 Como Executar

### Pré-requisitos

- Python 3.8 ou superior
- Conta no Twilio com WhatsApp Business API ativada
- Variáveis de ambiente configuradas

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd whatsapp-connector
```

### 2. Crie um ambiente virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
TWILIO_ACCOUNT_SID=seu_account_sid_aqui
TWILIO_AUTH_TOKEN=seu_auth_token_aqui
TWILIO_WHATSAPP_DESTINATION=whatsapp:+5511999999999
TWILIO_FROM_NUMBER=whatsapp:+1234567890
```

**Onde:**
- `TWILIO_ACCOUNT_SID`: Seu Account SID do Twilio
- `TWILIO_AUTH_TOKEN`: Seu Auth Token do Twilio
- `TWILIO_WHATSAPP_DESTINATION`: Número de destino (formato: whatsapp:+5511999999999)
- `TWILIO_FROM_NUMBER`: Número de origem do Twilio (formato: whatsapp:+1234567890)

### 5. Execute a aplicação

```bash
# Desenvolvimento
python main.py

# Ou usando uvicorn diretamente
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

A API estará disponível em: `http://localhost:8000`

## 📚 Documentação da API

### Endpoints Disponíveis

#### GET `/`
Health check básico

**Resposta:**
```json
{
  "message": "WhatsApp Connector API está funcionando!",
  "status": "healthy",
  "version": "1.0.0"
}
```

#### GET `/health`
Health check detalhado

**Resposta:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T14:30:00",
  "service": "whatsapp-connector"
}
```

#### POST `/enviar-pedido`
Envia um pedido para WhatsApp

**Corpo da requisição:**
```json
{
  "nome": "João Silva",
  "telefone": "(49) 98413-3347",
  "pedido": "Pizza Margherita",
  "quantidade": "2 unidades",
  "dataHoraColeta": "2025-09-18T16:25"
}
```

**Resposta de sucesso:**
```json
{
  "success": true,
  "message": "Pedido enviado para WhatsApp com sucesso!",
  "data": {
    "cliente": "João Silva",
    "telefone": "(49) 98413-3347",
    "message_id": "SM1234567890abcdef",
    "status": "sent"
  }
}
```

## 🔍 Validações

### Telefone
- Formato: `(XX) XXXXX-XXXX` ou `(XX) XXXXXXXXX`
- Exemplos válidos: `(49) 98413-3347`, `(11) 99999-9999`

### Quantidade
- Formato: `número + espaço + unidade`
- Exemplos válidos: `2 unidades`, `10 kg`, `25 peças`

### Data e Hora
- Formato: `yyyy-mm-ddThh:mm` (ISO 8601)
- Exemplos válidos: `2025-09-18T16:25`, `2024-12-31T23:59`

## 📖 Documentação Interativa

Acesse a documentação interativa da API:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testando a API

### Usando curl

```bash
curl -X POST "http://localhost:8000/enviar-pedido" \
  -H "Content-Type: application/json" \
  -d '{
    "nome": "João Silva",
    "telefone": "(49) 98413-3347",
    "pedido": "Pizza Margherita",
    "quantidade": "2 unidades",
    "dataHoraColeta": "2025-09-18T16:25"
  }'
```

### Usando Python

```python
import requests

url = "http://localhost:8000/enviar-pedido"
data = {
    "nome": "João Silva",
    "telefone": "(49) 98413-3347",
    "pedido": "Pizza Margherita",
    "quantidade": "2 unidades",
    "dataHoraColeta": "2025-09-18T16:25"
}

response = requests.post(url, json=data)
print(response.json())
```

## 🚀 Deploy

### AWS Lambda (usando Mangum)

O projeto já está configurado para deploy no AWS Lambda usando Mangum. Para fazer o deploy:

1. Configure as variáveis de ambiente no Lambda
2. Crie um pacote de deployment com as dependências
3. Configure o handler como `main.handler`

### Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔧 Configuração do Twilio

1. Crie uma conta no [Twilio](https://www.twilio.com/)
2. Ative o WhatsApp Business API
3. Obtenha suas credenciais (Account SID e Auth Token)
4. Configure o número de origem do WhatsApp
5. Configure as variáveis de ambiente

## 📝 Estrutura do Projeto

```
whatsapp-connector/
├── main.py              # Código principal da API
├── requirements.txt     # Dependências do projeto
├── README.md           # Este arquivo
└── .env               # Variáveis de ambiente (criar)
```

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.
