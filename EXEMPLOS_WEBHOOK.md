# 🧪 Exemplos de Uso - Webhook

## 📋 Cenários Práticos

### Cenário 1: Desenvolvimento Local (Atual) ✅

**Situação:** Você está desenvolvendo e testando o bot em sua máquina

```bash
# 1. Verificar configuração
# .env deve ter: USE_WEBHOOK=false

# 2. Iniciar bot
python run_bot.py

# 3. Testar no Telegram
# - Abra @NFeValidatorBot
# - Envie /start
# - Envie um XML de NFe
# - Use /relatorio
```

**Resultado:** Bot responde instantaneamente via polling

---

### Cenário 2: Desenvolvimento Local com ngrok 🔧

**Situação:** Você quer testar webhook localmente

```bash
# 1. Instalar ngrok
# Download: https://ngrok.com/download

# 2. Iniciar túnel
ngrok http 8000
# Copiar URL: https://abc123.ngrok.io

# 3. Configurar .env
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://abc123.ngrok.io/telegram/webhook

# 4. Iniciar servidor
python run_webhook.py

# 5. Verificar webhook
curl https://abc123.ngrok.io/telegram/webhook-info
```

---

## 🧰 Comandos Úteis

```bash
# Verificar modo atual
python -c "from app.config import settings; print(f'Modo: {\"WEBHOOK\" if settings.use_webhook else \"POLLING\"}')"

# Testar bot
python webhook_manager.py test

# Ver info webhook
python webhook_manager.py info

# Configurar webhook
python webhook_manager.py set https://seu-dominio.com/telegram/webhook

# Remover webhook
python webhook_manager.py delete
```

---

**Modo Atual:** POLLING ✅  
**Para produção:** Configure domínio HTTPS e use webhook
