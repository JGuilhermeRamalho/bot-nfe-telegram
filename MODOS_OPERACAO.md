# 🤖 Modos de Operação do Bot

## 📋 Resumo Rápido

**Modo Atual:** Polling (Desenvolvimento) ✅

| Modo | Quando Usar | Como Iniciar |
|------|-------------|--------------|
| **Polling** | Desenvolvimento local | `python run_bot.py` |
| **Webhook** | Produção com domínio HTTPS | `python run_webhook.py` |

---

## 🔄 Modo Polling (Atual)

### ✅ Vantagens
- Simples de usar
- Funciona em localhost
- Não precisa de HTTPS
- Ideal para desenvolvimento

### 🚀 Como Usar

1. **Configurar `.env`:**
```bash
USE_WEBHOOK=false  # Já está configurado assim
```

2. **Iniciar o bot:**
```bash
python run_bot.py
```

3. **Testar no Telegram:**
- Abra o bot no Telegram
- Envie `/start`
- O bot deve responder imediatamente

---

## 📡 Modo Webhook (Produção)

### ✅ Vantagens
- Mais eficiente
- Menor latência
- Melhor para produção
- Integrado com FastAPI

### 🚀 Como Usar

#### Opção 1: Produção (com domínio próprio)

1. **Ter um domínio com HTTPS**
   - Ex: `https://meubot.com`
   - Certificado SSL válido obrigatório

2. **Configurar `.env`:**
```bash
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://meubot.com/telegram/webhook
TELEGRAM_WEBHOOK_SECRET=seu-secret-aqui  # Opcional mas recomendado
```

3. **Iniciar servidor:**
```bash
python run_webhook.py
```

4. **O webhook é configurado automaticamente no startup!**

#### Opção 2: Desenvolvimento Local (com ngrok)

1. **Instalar ngrok:**
```bash
# Download em https://ngrok.com/download
```

2. **Iniciar túnel:**
```bash
ngrok http 8000
```

3. **Copiar URL HTTPS fornecida:**
```
Forwarding: https://abc123.ngrok.io -> http://localhost:8000
```

4. **Configurar `.env`:**
```bash
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://abc123.ngrok.io/telegram/webhook
```

5. **Iniciar servidor:**
```bash
python run_webhook.py
```

---

## 🛠️ Utilitário de Gerenciamento

Use `webhook_manager.py` para gerenciar webhook manualmente:

```bash
# Ver ajuda
python webhook_manager.py

# Configurar webhook
python webhook_manager.py set https://meubot.com/telegram/webhook

# Ver informações
python webhook_manager.py info

# Remover webhook (voltar para polling)
python webhook_manager.py delete

# Testar conexão com bot
python webhook_manager.py test
```

---

## 🔀 Alternando Entre Modos

### De Polling → Webhook

```bash
# 1. Parar o bot (Ctrl+C se estiver rodando)

# 2. Editar .env
USE_WEBHOOK=true
TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/telegram/webhook

# 3. Iniciar em modo webhook
python run_webhook.py
```

### De Webhook → Polling

```bash
# 1. Remover webhook
python webhook_manager.py delete

# 2. Parar o servidor (Ctrl+C se estiver rodando)

# 3. Editar .env
USE_WEBHOOK=false

# 4. Iniciar em modo polling
python run_bot.py
```

---

## 📊 Endpoints da API (Modo Webhook)

Quando rodando em modo webhook, você tem acesso a:

```bash
# Informações do webhook
GET http://localhost:8000/telegram/webhook-info

# Informações do bot
GET http://localhost:8000/telegram/bot-info

# Configurar webhook manualmente
POST http://localhost:8000/telegram/set-webhook?webhook_url=https://...

# Remover webhook
POST http://localhost:8000/telegram/delete-webhook

# Health check
GET http://localhost:8000/health

# Receber updates (usado pelo Telegram)
POST http://localhost:8000/telegram/webhook
```

---

## ⚠️ Troubleshooting

### Erro: "Conflict: terminated by other getUpdates request"

**Causa:** Webhook configurado enquanto tenta usar polling

**Solução:**
```bash
python webhook_manager.py delete
python run_bot.py
```

### Webhook não recebe updates

**Verificar:**
1. ✅ URL é HTTPS (obrigatório)
2. ✅ Certificado SSL válido
3. ✅ Porta correta (443, 80, 88, 8443)
4. ✅ Bot consegue acessar a URL

**Debug:**
```bash
python webhook_manager.py info
```

### Bot não responde (polling)

**Verificar:**
1. ✅ Token correto no `.env`
2. ✅ Internet funcionando
3. ✅ Sem webhook configurado
4. ✅ Logs em `logs/bot.log`

---

## 📝 Arquivos Importantes

- `run_bot.py` - Inicia bot em modo polling
- `run_webhook.py` - Inicia bot em modo webhook
- `webhook_manager.py` - Gerencia webhook manualmente
- `.env` - Configurações (USE_WEBHOOK, URLs, tokens)
- `app/main.py` - FastAPI com webhook
- `app/routes/telegram_routes.py` - Endpoints do webhook

---

## 🎯 Recomendação

- **Desenvolvimento:** Use `python run_bot.py` (polling)
- **Produção:** Use `python run_webhook.py` (webhook)

---

✅ **Configuração atual:** Polling ativo, pronto para desenvolvimento!
