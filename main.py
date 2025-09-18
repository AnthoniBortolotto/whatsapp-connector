import os
import json
import re
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from mangum import Mangum
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="WhatsApp Connector API",
    description="API para envio de mensagens via WhatsApp",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"], 
)


class PedidoRequest(BaseModel):
    nome: str = Field(..., description="Nome do cliente", min_length=3)
    telefone: str = Field(..., description="Telefone do cliente no formato (XX) XXXXX-XXXX", min_length=1)
    pedido: str = Field(..., description="Descrição do pedido", min_length=1)
    quantidade: str = Field(..., description="Quantidade do pedido", min_length=1)
    dataHoraColeta: str = Field(..., description="Data e hora da coleta no formato yyyy-mm-ddThh:mm", min_length=1)
    
    @field_validator('telefone')
    @classmethod
    def validar_telefone(cls, v):
        pattern = r'^\(\d{2}\)\s\d{4,5}-?\d{4}$'
        if not re.match(pattern, v):
            raise ValueError('Telefone deve estar no formato (XX) XXXXX-XXXX ou (XX) XXXXXXXXX')
        return v
    
    @field_validator('quantidade')
    @classmethod
    def validar_quantidade(cls, v):
        pattern = r'^[1-9][0-9]*\s[a-zA-Z]+$'
        if not re.match(pattern, v):
            raise ValueError('Quantidade deve estar no formato: número (sem zeros à esquerda) + espaço + unidade (letras)')
        return v
    
    @field_validator('dataHoraColeta')
    @classmethod
    def validar_data_hora_coleta(cls, v):
        pattern = r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$'
        if not re.match(pattern, v):
            raise ValueError('Data e hora da coleta deve estar no formato yyyy-mm-ddThh:mm')
        return v


TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_DESTINATION = os.getenv("TWILIO_WHATSAPP_DESTINATION")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER")  # (formato: whatsapp:+1234567890)

if not all([TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_DESTINATION, TWILIO_FROM_NUMBER]):
    raise ValueError("Variáveis de ambiente do Twilio não configuradas corretamente")

twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

def enviar_whatsapp(pedido_data: PedidoRequest) -> dict:
    """
    Envia mensagem para WhatsApp com os dados do pedido
    """
    try:
        data_hora_coleta = datetime.strptime(pedido_data.dataHoraColeta, '%Y-%m-%dT%H:%M')
        hora_coleta = data_hora_coleta.strftime('%H:%M')
        data_coleta = data_hora_coleta.strftime('%d/%m/%Y')
        mensagem = f"""
 *NOVO PEDIDO RECEBIDO* 

 *Cliente:* {pedido_data.nome}
 *Telefone para Contato:* {pedido_data.telefone}
 *Pedido:* {pedido_data.pedido}
 *Quantidade:* {pedido_data.quantidade}
 *Data Coleta:* {data_coleta}
 *Hora Coleta:* {hora_coleta}

 *Recebido em:* {datetime.now().strftime('%d/%m/%Y às %H:%M')}
        """.strip()

        print('Mensagem:', mensagem)
        
        message = twilio_client.messages.create(
            body=mensagem,
            from_=TWILIO_FROM_NUMBER,
            to=TWILIO_WHATSAPP_DESTINATION
        )
        
        return {
            "success": True,
            "message_id": message.sid,
            "status": message.status,
            "to": TWILIO_WHATSAPP_DESTINATION
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao enviar mensagem para WhatsApp: {str(e)}"
        )

@app.get("/")
async def root():
    """
    Endpoint de health check
    """
    return {
        "message": "WhatsApp Connector API está funcionando!",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """
    Endpoint de health check detalhado
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "whatsapp-connector"
    }

@app.post("/enviar-pedido")
async def enviar_pedido(pedido: PedidoRequest):
    """
    Endpoint principal para receber dados do pedido e enviar para WhatsApp
    
    - **nome**: Nome do cliente
    - **telefone**: Telefone do cliente (apenas para contato, não é o destino da mensagem)
    - **pedido**: Descrição do pedido
    - **quantidade**: Quantidade do pedido
    - **dataHoraColeta**: Data e hora da coleta
    
    A mensagem será enviada para o número configurado na variável TWILIO_WHATSAPP_DESTINATION
    """
    try:
        resultado = enviar_whatsapp(pedido)
        print(resultado)
        return {
            "success": True,
            "message": "Pedido enviado para WhatsApp com sucesso!",
            "data": {
                "cliente": pedido.nome,
                "telefone": pedido.telefone,
                "message_id": resultado["message_id"],
                "status": resultado["status"]
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        )

handler = Mangum(app, lifespan="off")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
