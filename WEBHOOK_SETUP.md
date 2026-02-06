# 🚀 Configuração de Webhook vs Polling

Este projeto suporta duas formas de receber updates do Telegram:

## 📡 Modo Webhook (Recomendado para Produção)

### Vantagens:
- ✅ Menor latência (recebe updates instantaneamente)
- ✅ Menor consumo de recursos (sem polling constante)
- ✅ Melhor para produção
- ✅ Integrado com FastAPI

### Configuração:

1. **Adicionar variáveis no `.env`:**
```bash
# Webhook
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/telegram/webhook
TELEGRAM_WEBHOOK_SECRET=seu-secret-token-aqui  # Opcional mas recomendado
```

2. **Iniciar o servidor FastAPI:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

3. **Configurar webhook no Telegram (automático ou manual):**

   **Automático:** O webhook é configurado automaticamente no startup se `USE_WEBHOOK=true`

   **Manual via API:**
   ```bash
   curl -X POST "http://localhost:8000/telegram/set-webhook?webhook_url=https://seu-dominio.com/telegram/webhook"
   ```

### Endpoints disponíveis:

- `POST /telegram/webhook` - Recebe updates do Telegram
- `POST /telegram/set-webhook` - Configura webhook
- `POST /telegram/delete-webhook` - Remove webhook
- `GET /telegram/webhook-info` - Informações do webhook
- `GET /telegram/bot-info` - Informações do bot

### Requisitos para Webhook:
- ✅ Domínio com HTTPS (obrigatório)
- ✅ Certificado SSL válido
- ✅ Porta 443, 80, 88 ou 8443
- ✅ Acessível publicamente

### Para desenvolvimento local (ngrok):
```bash
# Instalar ngrok
# https://ngrok.com/download

# Iniciar túnel
ngrok http 8000

# Copiar URL HTTPS fornecida (ex: https://abc123.ngrok.io)
# Adicionar no .env:
TELEGRAM_WEBHOOK_URL=https://abc123.ngrok.io/telegram/webhook
```

---

## 🔄 Modo Polling (Recomendado para Desenvolvimento)

### Vantagens:
- ✅ Simples de configurar
- ✅ Funciona em localhost
- ✅ Não precisa de domínio/HTTPS
- ✅ Ideal para desenvolvimento

### Configuração:

1. **Configurar `.env`:**
```bash
USE_WEBHOOK=false  # Ou simplesmente não definir (padrão é false)
```

2. **Executar o bot:**
```bash
python run_bot.py
```

### Características:
- O bot consulta o Telegram a cada segundo
- Processa updates em tempo real
- Não requer FastAPI rodando
- Funciona em qualquer ambiente

---

## 🔀 Alternando entre Modos

### De Polling para Webhook:
```bash
# 1. Parar run_bot.py (Ctrl+C)
# 2. Configurar .env
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/telegram/webhook

# 3. Iniciar FastAPI
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### De Webhook para Polling:
```bash
# 1. Remover webhook
curl -X POST "http://localhost:8000/telegram/delete-webhook"

# 2. Parar FastAPI (Ctrl+C)

# 3. Configurar .env
USE_WEBHOOK=false

# 4. Iniciar bot em polling
python run_bot.py
```

---

## 📊 Comparação

| Característica | Webhook | Polling |
|---------------|---------|---------|
| **Latência** | Muito baixa | Baixa (1s) |
| **Recursos** | Baixo | Médio |
| **Configuração** | Complexa | Simples |
| **HTTPS** | Obrigatório | Não necessário |
| **Localhost** | Não (precisa ngrok) | Sim |
| **Produção** | ✅ Recomendado | ⚠️ Não recomendado |
| **Desenvolvimento** | ⚠️ Complexo | ✅ Recomendado |

---

## 🛠️ Comandos Úteis

### Verificar status do webhook:
```bash
curl http://localhost:8000/telegram/webhook-info
```

### Informações do bot:
```bash
curl http://localhost:8000/telegram/bot-info
```

### Configurar webhook manualmente:
```bash
curl -X POST "http://localhost:8000/telegram/set-webhook" \
  -H "Content-Type: application/json" \
  -d '{"webhook_url": "https://seu-dominio.com/telegram/webhook"}'
```

### Remover webhook:
```bash
curl -X POST "http://localhost:8000/telegram/delete-webhook"
```

---

## ⚠️ Troubleshooting

### Webhook não está recebendo updates:
1. Verificar se URL é HTTPS válido
2. Verificar se porta está aberta (443, 80, 88, 8443)
3. Ver logs: `curl http://localhost:8000/telegram/webhook-info`
4. Testar conectividade: `curl -I https://seu-dominio.com/telegram/webhook`

### Polling não inicia:
1. Verificar token no `.env`
2. Remover webhook antes: `curl -X POST http://api.telegram.org/bot<TOKEN>/deleteWebhook`
3. Verificar logs em `logs/bot.log`

### Erro "Conflict: terminated by other getUpdates request":
- Existe outra instância do bot rodando
- Ou webhook configurado enquanto tenta polling
- Solução: Remover webhook e parar outras instâncias

---

## 📝 Exemplo de .env completo

```bash
# Bot Token (obrigatório)
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Modo (escolha um)
USE_WEBHOOK=false  # Para desenvolvimento local
# USE_WEBHOOK=true  # Para produção

# Webhook (apenas se USE_WEBHOOK=true)
# TELEGRAM_WEBHOOK_URL=https://meubot.com/telegram/webhook
# TELEGRAM_WEBHOOK_SECRET=meu-secret-super-seguro-123

# Database
DATABASE_URL=mysql+aiomysql://root:senha@localhost/bot_nfe
```

---

✅ **Recomendação:** Use **polling** para desenvolvimento e **webhook** para produção!
