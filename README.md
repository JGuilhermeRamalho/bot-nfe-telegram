# 🤖 Bot NFe Telegram

Bot do Telegram para gerenciamento e análise de Notas Fiscais Eletrônicas (NFe) brasileiras. O bot permite upload de arquivos XML de NFe, armazenamento em banco de dados, geração de relatórios estatísticos e exportação para PDF.

## 📋 Índice

- [Características](#características)
- [Tecnologias](#tecnologias)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Como Usar](#como-usar)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Comandos do Bot](#comandos-do-bot)
- [API REST](#api-rest)
- [Desenvolvimento](#desenvolvimento)
- [Troubleshooting](#troubleshooting)

---

## ✨ Características

### Funcionalidades Principais

- 📤 **Upload de XML de NFe**: Envie arquivos XML de notas fiscais diretamente pelo Telegram
- 💾 **Armazenamento Inteligente**: Dados salvos em banco MySQL com relacionamentos
- 📊 **Relatórios Estatísticos**: 4 tipos de relatórios com dados consolidados
- 📄 **Exportação PDF**: Gere relatórios profissionais em PDF
- 🔍 **Validações Robustas**: Sistema completo de validação e tratamento de erros
- 🎨 **Interface Amigável**: Menus interativos com botões inline

### Relatórios Disponíveis

1. **💰 Total de Impostos**: Consolidado por tipo (ICMS, IPI, PIS, COFINS) com valores totais
2. **📦 Total de Itens**: Estatísticas completas incluindo:
   - Total de itens e quantidade
   - Ranking dos 10 produtos mais comprados
   - Valor total de produtos
3. **📅 Notas por Mês**: Quantidade e valor total de NFes agrupados por mês/ano
4. **📈 Resumo Geral**: Visão consolidada com:
   - Total de NFes cadastradas
   - Soma de valores
   - Estatísticas de fornecedores

---

## 🛠️ Tecnologias

### Backend
- **Python 3.11+**
- **FastAPI 0.109.0**: Framework web assíncrono
- **python-telegram-bot 20.7**: SDK do Telegram
- **SQLAlchemy 2.0.25**: ORM para banco de dados
- **MySQL 8.x**: Banco de dados relacional

### Bibliotecas Principais
- **xmltodict 0.13.0**: Parse de XML de NFe
- **reportlab 4.0.9**: Geração de PDFs
- **pydantic-settings**: Gerenciamento de configurações
- **aiomysql**: Driver MySQL assíncrono

### Arquitetura
- **Clean Architecture**: Separação clara de responsabilidades
- **Async/Await**: Processamento assíncrono nativo
- **Webhook & Polling**: Suporte para ambos os modos

---

## 📦 Requisitos

### Sistema Operacional
- Windows 10/11
- Linux (Ubuntu 20.04+)
- macOS 10.15+

### Software Necessário
- Python 3.11 ou superior
- MySQL 8.0 ou superior
- pip (gerenciador de pacotes Python)
- Git (opcional)

### Conta Telegram
- Bot Token do [@BotFather](https://t.me/BotFather)

---

## 🚀 Instalação

### 1. Clone o Repositório

```bash
git clone https://github.com/seu-usuario/bot-nfe-telegram.git
cd bot-nfe-telegram
```

### 2. Crie o Ambiente Virtual

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as Dependências

```bash
pip install -r requirements.txt
```

### 4. Configure o Banco de Dados

**Inicie o MySQL:**
```bash
# Windows (via MySQL Workbench ou Services)
# Linux
sudo systemctl start mysql
```

**Crie o banco de dados:**
```bash
mysql -u root -p < database/schema.sql
```

Ou manualmente:
```sql
CREATE DATABASE bot_nfe CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

**Execute o schema:**
```bash
mysql -u root -p bot_nfe < database/schema.sql
```

---

## ⚙️ Configuração

### 1. Obtenha o Token do Bot

1. Abra o Telegram e procure por [@BotFather](https://t.me/BotFather)
2. Envie `/newbot` e siga as instruções
3. Copie o token fornecido (formato: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Configure o Arquivo `.env`

Crie o arquivo `.env` na raiz do projeto:

```bash
# Bot Configuration
TELEGRAM_BOT_TOKEN=seu-token-aqui

# Webhook (apenas para produção)
USE_WEBHOOK=false
# TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/telegram/webhook
# TELEGRAM_WEBHOOK_SECRET=seu-secret-aqui

# Database (MySQL)
DATABASE_URL=mysql+aiomysql://root:sua-senha@localhost:3306/bot_nfe

# Application
APP_NAME=Bot NFe Telegram
APP_VERSION=0.1.0
DEBUG=true

# Security
SECRET_KEY=sua-chave-secreta-super-segura-aqui
```

### 3. Ajuste as Configurações

**Para desenvolvimento (localhost):**
- `USE_WEBHOOK=false` (usa polling)
- `DEBUG=true`

**Para produção:**
- `USE_WEBHOOK=true`
- `TELEGRAM_WEBHOOK_URL=https://seu-dominio.com/telegram/webhook`
- `DEBUG=false`
- Altere `SECRET_KEY` para algo seguro

---

## 🎮 Como Usar

### Modo Polling (Desenvolvimento)

**Inicie o bot:**
```bash
python run_bot.py
```

**Saída esperada:**
```
2026-01-27 21:00:00 - INFO - TelegramBot inicializado
2026-01-27 21:00:01 - INFO - ✅ Bot conectado: @SeuBot (ID: 123456789)
2026-01-27 21:00:02 - INFO - ✅ Bot iniciado com sucesso em modo polling!
```

### Modo Webhook (Produção)

**Inicie o servidor FastAPI:**
```bash
python run_webhook.py
```

Ou com uvicorn diretamente:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Usando o Bot no Telegram

1. **Inicie uma conversa:**
   - Abra o Telegram
   - Procure seu bot pelo username
   - Envie `/start`

2. **Envie um XML de NFe:**
   - Clique no ícone de anexo 📎
   - Selecione o arquivo XML da NFe
   - Aguarde o processamento

3. **Visualize relatórios:**
   - Envie `/relatorio`
   - Escolha o tipo de relatório
   - Clique em "📄 Gerar PDF" para exportar

---

## 📁 Estrutura do Projeto

```
bot-nfe-telegram/
├── app/
│   ├── bot/
│   │   ├── bot_config.py       # Configuração do bot Telegram
│   │   └── handlers.py         # Handlers de comandos e callbacks
│   ├── models/
│   │   ├── db_models.py        # Modelos SQLAlchemy (ORM)
│   │   ├── nfe.py              # Schemas Pydantic NFe
│   │   └── user.py             # Schemas Pydantic Usuário
│   ├── repositories/
│   │   └── nfe_repository.py   # Acesso a dados de NFe
│   ├── routes/
│   │   ├── telegram_routes.py  # Endpoints webhook Telegram
│   │   └── nfe_routes.py       # Endpoints REST API NFe
│   ├── services/
│   │   ├── nfe_processor_service.py    # Processa XML e salva
│   │   ├── nfe_service.py              # Lógica de negócio NFe
│   │   ├── relatorio_service.py        # Gera relatórios estatísticos
│   │   ├── pdf_generator_service.py    # Gera PDFs profissionais
│   │   └── telegram_service.py         # Integração com Telegram
│   ├── utils/
│   │   ├── exceptions.py       # Exceções customizadas
│   │   ├── helpers.py          # Funções auxiliares
│   │   ├── logging_config.py   # Configuração de logs
│   │   └── nfe_parser.py       # Parser de XML NFe
│   ├── config.py               # Configurações da aplicação
│   ├── database.py             # Engine e sessão do banco
│   └── main.py                 # Aplicação FastAPI principal
├── database/
│   └── schema.sql              # Schema MySQL completo
├── logs/                       # Logs da aplicação (rotação)
├── temp_pdfs/                  # PDFs temporários gerados
├── .env                        # Variáveis de ambiente (criar)
├── requirements.txt            # Dependências Python
├── run_bot.py                  # Script para modo polling
├── run_webhook.py              # Script para modo webhook
├── test_*.py                   # Scripts de teste
└── README.md                   # Este arquivo
```

---

## 🤖 Comandos do Bot

| Comando | Descrição |
|---------|-----------|
| `/start` | Inicia o bot e mostra menu principal |
| `/help` | Exibe ajuda detalhada |
| `/nfe` | Menu de gerenciamento de NFes |
| `/relatorio` | Abre menu de relatórios e estatísticas |
| `/listar` | Lista todas as NFes cadastradas |
| `/buscar` | Busca NFe específica por chave de acesso |

### Funcionalidades Interativas

- **Upload de XML**: Envie arquivos XML diretamente para processamento automático
- **Botões Inline**: Navegação intuitiva por menus interativos
- **Geração de PDF**: Clique em "📄 Gerar PDF" em qualquer relatório
- **Listagem de NFes**: Visualize todas as notas cadastradas com paginação
- **Busca por Chave**: Encontre NFes específicas pela chave de acesso de 44 dígitos
- **Detalhes Completos**: Veja informações detalhadas de cada NFe (emitente, valor, data, impostos, itens)

---

## 🌐 API REST

O projeto inclui uma API REST (quando rodando em modo webhook):

### Endpoints do Bot

```
GET  /telegram/bot-info          # Informações do bot
GET  /telegram/webhook-info      # Status do webhook
POST /telegram/set-webhook       # Configurar webhook
POST /telegram/delete-webhook    # Remover webhook
POST /telegram/webhook           # Receber updates (Telegram)
```

### Endpoints de NFe

```
GET  /nfe                        # Listar NFes
POST /nfe                        # Criar NFe
GET  /nfe/{id}                   # Buscar NFe por ID
```

### Endpoints Gerais

```
GET  /                           # Status da API
GET  /health                     # Health check
```

**Exemplo de uso:**
```bash
# Ver informações do bot
curl http://localhost:8000/telegram/bot-info

# Verificar health
curl http://localhost:8000/health
```

---

## 💻 Desenvolvimento

### Estrutura de Clean Architecture

```
Presentation Layer (Routes/Handlers)
        ↓
Business Layer (Services)
        ↓
Data Layer (Repositories/Models)
        ↓
Database (MySQL)
```

### Padrões Utilizados

- **Dependency Injection**: Via parâmetros de função
- **Repository Pattern**: Acesso a dados
- **Service Layer**: Lógica de negócio
- **DTO Pattern**: Pydantic models para validação

### Executar Testes

```bash
# Testar geração de PDF
python test_pdf_generation.py

# Testar conexão com bot
python webhook_manager.py test

# Ver informações do webhook
python webhook_manager.py info
```

### Logs

Os logs são salvos em `logs/bot.log` com rotação automática:

```python
# Visualizar logs em tempo real
tail -f logs/bot.log

# Windows PowerShell
Get-Content logs/bot.log -Wait -Tail 50
```

---

## 🔧 Troubleshooting

### Bot não inicia

**Erro:** `Invalid token`
```bash
# Verifique o token no .env
# Token deve estar sem aspas e sem espaços
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHI...
```

**Erro:** `Connection refused`
```bash
# Verifique se o MySQL está rodando
sudo systemctl status mysql  # Linux
# ou via Services no Windows
```

### Bot não responde

**Problema:** Webhook configurado enquanto usa polling
```bash
# Solução: Remover webhook
python webhook_manager.py delete
python run_bot.py
```

**Problema:** Outra instância rodando
```bash
# Solução: Parar todas as instâncias
# Verificar processos Python ativos
```

### Erro ao processar XML

**Erro:** `XML inválido`
- Verifique se é um arquivo XML de NFe válido
- Confira se o arquivo não está corrompido
- Tamanho máximo: 20MB

**Erro:** `NFe já cadastrada`
- A chave de acesso já existe no banco
- Cada NFe só pode ser cadastrada uma vez

### Erro ao gerar PDF

**Erro:** `Nenhuma NFe encontrada`
- Envie pelo menos um XML antes de gerar PDF

**Erro:** `Erro ao gerar PDF`
- Verifique se a pasta `temp_pdfs/` existe
- Verifique permissões de escrita

### Banco de Dados

**Erro:** `Can't connect to MySQL`
```bash
# Verifique se MySQL está rodando
mysql -u root -p

# Verifique a connection string no .env
DATABASE_URL=mysql+aiomysql://usuario:senha@localhost:3306/bot_nfe
```

**Erro:** `Table doesn't exist`
```bash
# Execute o schema novamente
mysql -u root -p bot_nfe < database/schema.sql
```

---

## 📚 Documentação Adicional

- [WEBHOOK_SETUP.md](WEBHOOK_SETUP.md) - Guia completo de webhook
- [MODOS_OPERACAO.md](MODOS_OPERACAO.md) - Polling vs Webhook
- [FUNCIONALIDADE_PDF.md](FUNCIONALIDADE_PDF.md) - Detalhes da geração de PDF
- [TRATAMENTO_ERROS.md](TRATAMENTO_ERROS.md) - Sistema de tratamento de erros

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

## 👨‍💻 Autor

Desenvolvido por [Seu Nome]

- GitHub: [@seu-usuario](https://github.com/seu-usuario)
- Telegram: [@seu-telegram](https://t.me/seu-telegram)

---

## 🙏 Agradecimentos

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - SDK do Telegram
- [FastAPI](https://fastapi.tiangolo.com/) - Framework web
- [ReportLab](https://www.reportlab.com/) - Geração de PDFs
- Comunidade Python Brasil

---

## 📞 Suporte

Encontrou um bug ou tem uma sugestão?

- Abra uma [Issue](https://github.com/seu-usuario/bot-nfe-telegram/issues)
- Envie um email: seu-email@exemplo.com
- Entre no grupo do Telegram: [@grupo-bot-nfe](https://t.me/grupo-bot-nfe)

---

**⭐ Se este projeto foi útil, deixe uma estrela no GitHub!**

