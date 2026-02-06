"""
Handlers do bot do Telegram
"""
import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from sqlalchemy import text
from app.utils.nfe_parser import NFeXMLParser
from app.services.nfe_processor_service import NFeProcessorService
from app.services.relatorio_service import RelatorioService
from app.services.pdf_generator_service import PDFGeneratorService
from app.utils.exceptions import (
    InvalidFileError, InvalidXMLError, ValidationError,
    DatabaseError, PDFGenerationError, ProcessingError
)
from app.database import AsyncSessionLocal
from sqlalchemy.future import select
from app.models.db_models import NotaFiscal, ImpostoNota, ItemNota

logger = logging.getLogger(__name__)


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para o comando /start
    
    Exibe mensagem de boas-vindas e menu principal com botões interativos.
    
    Args:
        update: Objeto Update do Telegram com dados da mensagem
        context: Contexto da aplicação com dados do bot
        
    Comportamento:
        - Extrai informações do usuário (nome, ID)
        - Cria menu com botões inline (Listar, Buscar, Relatórios, Ajuda)
        - Envia mensagem formatada em HTML
        - Registra ação no log
    """
    user = update.effective_user
    chat_id = update.effective_chat.id
    
    logger.info(f"Comando /start recebido de {user.username} (ID: {user.id})")
    
    # Mensagem de boas-vindas
    welcome_message = f"""
🤖 <b>Bem-vindo ao Bot de Gerenciamento de NFe!</b>

Olá, {user.first_name}! 👋

Este bot permite que você gerencie suas Notas Fiscais Eletrônicas de forma simples e rápida.

<b>📋 Comandos disponíveis:</b>
/start - Mostrar esta mensagem
/help - Ajuda detalhada
/relatorio - Ver relatórios e estatísticas
/nfe - Menu de NFes
/listar - Listar NFes cadastradas
/buscar - Buscar NFe por chave de acesso

<b>📤 Envio de NFe:</b>
Você também pode enviar o arquivo XML da NFe diretamente para o bot que ele será processado automaticamente!

Use /help para mais informações.
"""
    
    # Criar teclado inline com opções
    keyboard = [
        [
            InlineKeyboardButton("📄 Listar NFes", callback_data="list_nfes"),
            InlineKeyboardButton("🔍 Buscar NFe", callback_data="search_nfe"),
        ],
        [
            InlineKeyboardButton("📊 Relatórios", callback_data="voltar_relatorios"),
        ],
        [
            InlineKeyboardButton("❓ Ajuda", callback_data="help"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_message,
        parse_mode=ParseMode.HTML,
        reply_markup=reply_markup
    )
    
    logger.info(f"Mensagem de boas-vindas enviada para {user.username}")


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para o comando /help
    
    Exibe ajuda detalhada sobre o uso do bot com instruções passo a passo.
    
    Args:
        update: Objeto Update do Telegram
        context: Contexto da aplicação
        
    Comportamento:
        - Exibe guia de uso completo
        - Lista todos os comandos disponíveis
        - Explica como enviar XMLs de NFe
        - Mostra informações de segurança
        - Fornece contato de suporte
    """
    user = update.effective_user
    logger.info(f"Comando /help recebido de {user.username} (ID: {user.id})")
    
    help_message = """
📚 <b>Ajuda - Bot de Gerenciamento de NFe</b>

<b>Como usar:</b>

1️⃣ <b>Enviar NFe</b>
   • Envie o arquivo XML da NFe diretamente para o bot
   • O bot processará automaticamente e extrairá as informações
   
2️⃣ <b>Listar NFes</b>
   • Use /listar ou o botão no menu
   • Veja todas as NFes cadastradas
   
3️⃣ <b>Buscar NFe</b>
   • Use /buscar seguido da chave de acesso
   • Exemplo: /buscar 12345678901234567890123456789012345678901234
   
4️⃣ <b>Consultar detalhes</b>
   • Ao listar as NFes, clique em uma para ver detalhes completos
   • Veja itens, impostos e valores

5️⃣ <b>Relatórios</b>
   • Use /relatorio para ver estatísticas
   • Veja totais de impostos, itens e notas por mês

<b>🔐 Segurança:</b>
Seus dados são armazenados com segurança e apenas você tem acesso às suas NFes.

<b>🐛 Problemas?</b>
Se encontrar algum erro, entre em contato com o administrador.

<b>📞 Suporte:</b>
Para mais informações, use /start para voltar ao menu principal.
"""
    
    keyboard = [
        [InlineKeyboardButton("« Voltar ao Menu", callback_data="start")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        help_message,
        parse_mode=ParseMode.HTML,
        reply_markup=reply_markup
    )


async def relatorio_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para o comando /relatorio
    
    Exibe menu de relatórios disponíveis com 4 opções:
    1. Total de impostos por tipo (ICMS, IPI, PIS, COFINS)
    2. Total de itens (ranking dos mais comprados)
    3. Notas por mês (agrupamento temporal)
    4. Resumo geral (visão consolidada)
    
    Args:
        update: Objeto Update do Telegram
        context: Contexto da aplicação
        
    Comportamento:
        - Cria menu com botões inline para cada tipo de relatório
        - Cada botão chama um callback específico
        - Permite geração de PDF após visualizar qualquer relatório
    """
    user = update.effective_user
    logger.info(f"Comando /relatorio recebido de {user.username} (ID: {user.id})")
    
    relatorio_message = """
📊 <b>Relatórios de NFe</b>

Escolha o tipo de relatório que deseja visualizar:

💰 <b>Total de Impostos</b>
   Veja o total de impostos por tipo (ICMS, IPI, PIS, COFINS, etc)

📦 <b>Total de Itens</b>
   Estatísticas dos itens/produtos das NFes e ranking dos mais comprados

📅 <b>Notas por Mês</b>
   Visualize a quantidade e valor total de notas por mês/ano

📈 <b>Resumo Geral</b>
   Visão geral de todas as suas NFes
"""
    
    # Criar teclado inline com opções de relatório
    keyboard = [
        [
            InlineKeyboardButton("💰 Total de Impostos", callback_data="relatorio_impostos"),
        ],
        [
            InlineKeyboardButton("📦 Total de Itens", callback_data="relatorio_itens"),
        ],
        [
            InlineKeyboardButton("📅 Notas por Mês", callback_data="relatorio_mes"),
        ],
        [
            InlineKeyboardButton("📈 Resumo Geral", callback_data="relatorio_resumo"),
        ],
        [
            InlineKeyboardButton("📄 Gerar PDF Consolidado", callback_data="pdf_consolidado"),
        ],
        [
            InlineKeyboardButton("« Voltar ao Menu", callback_data="start"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        relatorio_message,
        parse_mode=ParseMode.HTML,
        reply_markup=reply_markup
    )


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para mensagens de texto genéricas
    
    Responde a mensagens que não são comandos ou arquivos.
    
    Args:
        update: Objeto Update do Telegram
        context: Contexto da aplicação
        
    Comportamento:
        - Identifica mensagens de texto simples
        - Orienta usuário sobre comandos disponíveis
        - Sugere envio de XML de NFe
        - Registra mensagem no log (primeiros 50 caracteres)
    """
    user = update.effective_user
    message_text = update.message.text
    
    logger.info(f"Mensagem recebida de {user.username}: {message_text[:50]}")
    
    response = """
Mensagem recebida! 📨

Para usar o bot, utilize os comandos disponíveis:
• /start - Menu principal
• /help - Ajuda
• /relatorio - Ver relatórios

Ou envie um arquivo XML de NFe para processamento automático.
"""
    
    await update.message.reply_text(response)


async def generate_pdf_consolidado(query, user):
    """
    Gera PDF consolidado de todas as NFes do usuário
    
    Esta função implementa 5 níveis de validação:
    1. Conexão com banco de dados
    2. Existência de NFes cadastradas
    3. Busca e processamento de impostos
    4. Preparação de dados (conversões, cálculos)
    5. Geração do arquivo PDF
    
    Args:
        query: Callback query do Telegram (para editar mensagem)
        user: Objeto User do Telegram
        
    Comportamento:
        - Exibe progresso em tempo real (mensagens intermediárias)
        - Busca todas as NFes do usuário ordenadas por data
        - Calcula totalizadores (valor total, impostos, média)
        - Gera PDF com formatação profissional
        - Envia documento e limpa arquivo temporário
        
    Tratamento de erros:
        - DatabaseError: Problemas de conexão
        - ValidationError: Dados inválidos ou incompletos
        - PDFGenerationError: Falha na criação do documento
        - Cleanup garantido no bloco finally
        
    Raises:
        DatabaseError: Se não conseguir conectar ao banco
        ValidationError: Se dados estiverem inconsistentes
        PDFGenerationError: Se falhar ao gerar PDF
    """
    await query.edit_message_text(
        "⏳ <b>Gerando PDF consolidado...</b>\n\n"
        "📄 Buscando NFes...\n"
        "📊 Preparando dados...\n"
        "🖨️ Gerando documento...\n\n"
        "Isso pode levar alguns segundos.",
        parse_mode=ParseMode.HTML
    )
    
    pdf_path = None
    
    try:
        # Validação 1: Conexão com banco
        try:
            async with AsyncSessionLocal() as db:
                # Testar conexão
                await db.execute(text("SELECT 1"))
                
                # Buscar todas as NFes do usuário
                logger.info(f"Buscando NFes do usuário {user.id}")
                result = await db.execute(
                    select(NotaFiscal)
                    .where(NotaFiscal.telegram_user_id == user.id)
                    .order_by(NotaFiscal.data_emissao.desc())
                )
                notas = result.scalars().all()
        except Exception as e:
            logger.error(f"Erro ao conectar com banco: {e}", exc_info=True)
            raise DatabaseError(
                f"Erro de conexão: {e}",
                "❌ <b>Erro de Conexão!</b>\n\n"
                "Não foi possível conectar ao banco de dados.\n"
                "Tente novamente em alguns instantes."
            )
        
        # Validação 2: Verificar se há NFes
        if not notas:
            logger.info(f"Usuário {user.id} não tem NFes cadastradas")
            await query.edit_message_text(
                "❌ <b>Nenhuma NFe Encontrada!</b>\n\n"
                "Você ainda não tem NFes cadastradas.\n\n"
                "📤 <b>Para começar:</b>\n"
                "1. Envie arquivos XML de NFe para o bot\n"
                "2. Aguarde o processamento\n"
                "3. Depois gere o relatório PDF\n\n"
                "💡 Envie um arquivo XML agora!",
                parse_mode=ParseMode.HTML
            )
            return
        
        logger.info(f"Encontradas {len(notas)} NFes para o usuário {user.id}")
        
        await query.edit_message_text(
            f"⏳ <b>Gerando PDF consolidado...</b>\n\n"
            f"✅ {len(notas)} NFes encontradas\n"
            f"📊 Calculando totais...\n"
            f"🖨️ Gerando documento...\n\n"
            "Por favor, aguarde.",
            parse_mode=ParseMode.HTML
        )
        
        # Validação 3: Buscar impostos
        try:
            result_impostos = await db.execute(
                select(ImpostoNota)
                .join(NotaFiscal)
                .where(NotaFiscal.telegram_user_id == user.id)
            )
            impostos = result_impostos.scalars().all()
            logger.info(f"Encontrados {len(impostos)} impostos")
        except Exception as e:
            logger.error(f"Erro ao buscar impostos: {e}", exc_info=True)
            # Continuar sem impostos
            impostos = []
        
        # Preparar dados para o PDF
        notas_data = []
        
        try:
            for nota in notas:
                # Calcular impostos desta nota
                impostos_nota = [imp for imp in impostos if imp.nota_fiscal_id == nota.id]
                total_imp = sum(float(imp.valor) for imp in impostos_nota)
                
                notas_data.append({
                    'data_emissao': nota.data_emissao.strftime('%d/%m/%Y'),
                    'numero': f"{nota.numero}/{nota.serie}",
                    'emitente': nota.nome_emitente,
                    'valor_total': float(nota.valor_total),
                    'total_impostos': total_imp
                })
        except Exception as e:
            logger.error(f"Erro ao preparar dados: {e}", exc_info=True)
            raise ValidationError(
                f"Erro ao preparar dados: {e}",
                "❌ <b>Erro ao Preparar Dados!</b>\n\n"
                "Erro ao processar informações das NFes.\n"
                "Tente novamente."
            )
        
        # Calcular totalizadores
        try:
            total_valor = sum(n['valor_total'] for n in notas_data)
            total_impostos = sum(n['total_impostos'] for n in notas_data)
            valor_medio = total_valor / len(notas_data) if notas_data else 0
            
            totalizadores = {
                'total_valor': total_valor,
                'total_impostos': total_impostos,
                'valor_medio': valor_medio
            }
            logger.info(f"Totalizadores calculados: {totalizadores}")
        except Exception as e:
            logger.error(f"Erro ao calcular totalizadores: {e}", exc_info=True)
            raise ValidationError(
                f"Erro ao calcular totais: {e}",
                "❌ Erro ao calcular totalizadores."
            )
        
        await query.edit_message_text(
            f"⏳ <b>Gerando PDF consolidado...</b>\n\n"
            f"✅ {len(notas)} NFes processadas\n"
            f"✅ Totais calculados\n"
            f"🖨️ Criando PDF...\n\n"
            "Aguarde mais um momento.",
            parse_mode=ParseMode.HTML
        )
        
        # Validação 4: Gerar PDF
        try:
            pdf_generator = PDFGeneratorService()
            pdf_path = pdf_generator.generate_relatorio_consolidado(
                notas_data,
                totalizadores,
                user.first_name or user.username or "Usuário"
            )
            logger.info(f"PDF gerado: {pdf_path}")
        except (PDFGenerationError, ValidationError) as e:
            logger.error(f"Erro ao gerar PDF: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao gerar PDF: {e}", exc_info=True)
            raise PDFGenerationError(
                f"Erro inesperado: {e}",
                "❌ <b>Erro ao Gerar PDF!</b>\n\n"
                "Ocorreu um erro inesperado ao criar o documento.\n"
                "Tente novamente."
            )
        
        # Validação 5: Enviar PDF
        try:
            logger.info(f"Enviando PDF para usuário {user.id}")
            with open(pdf_path, 'rb') as pdf_file:
                await query.message.reply_document(
                    document=pdf_file,
                    filename=f"relatorio_nfe_{user.id}.pdf",
                    caption="📄 <b>Relatório PDF Gerado!</b>\n\nAqui está seu relatório consolidado de NFes.",
                    parse_mode=ParseMode.HTML
                )
            logger.info("PDF enviado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao enviar PDF: {e}", exc_info=True)
            raise PDFGenerationError(
                f"Erro ao enviar PDF: {e}",
                "❌ <b>Erro ao Enviar PDF!</b>\n\n"
                "O PDF foi gerado mas não pôde ser enviado.\n"
                "Tente novamente."
            )
        
        # Limpar arquivo temporário
        try:
            pdf_generator.cleanup_file(pdf_path)
        except Exception as e:
            logger.warning(f"Erro ao limpar arquivo temporário: {e}")
            # Não falhar por erro de cleanup
        
        # Atualizar mensagem
        await query.edit_message_text(
            f"✅ <b>PDF Gerado com Sucesso!</b>\n\n"
            f"📊 <b>Estatísticas:</b>\n"
            f"• {len(notas)} NFes incluídas\n"
            f"• Valor Total: R$ {total_valor:,.2f}\n"
            f"• Total Impostos: R$ {total_impostos:,.2f}\n\n"
            f"📄 O arquivo foi enviado logo abaixo.",
            parse_mode=ParseMode.HTML
        )
        
        logger.info(f"✅ PDF gerado e enviado com sucesso para {user.username}")
            
    except DatabaseError as e:
        logger.error(f"Erro de banco ao gerar PDF: {e.message}")
        await query.edit_message_text(
            f"{e.user_message}\n\n"
            "🔧 Verifique sua conexão e tente novamente.",
            parse_mode=ParseMode.HTML
        )
        
    except ValidationError as e:
        logger.error(f"Erro de validação ao gerar PDF: {e.message}")
        await query.edit_message_text(
            f"{e.user_message}\n\n"
            "📞 Se o problema persistir, contate o suporte.",
            parse_mode=ParseMode.HTML
        )
        
    except PDFGenerationError as e:
        logger.error(f"Erro ao gerar PDF: {e.message}")
        await query.edit_message_text(
            f"{e.user_message}\n\n"
            "🔧 <b>Dicas:</b>\n"
            "• Tente novamente\n"
            "• Verifique se há NFes cadastradas\n"
            "• Contate o suporte se persistir",
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Erro inesperado ao gerar PDF: {e}", exc_info=True)
        await query.edit_message_text(
            "❌ <b>Erro Inesperado!</b>\n\n"
            "Ocorreu um erro inesperado ao gerar o PDF.\n\n"
            "🔧 <b>O que fazer:</b>\n"
            "• Tente novamente em alguns instantes\n"
            "• Verifique se há NFes cadastradas\n"
            "• Contate o suporte se o problema persistir\n\n"
            f"🆔 <b>Código:</b> <code>{type(e).__name__}</code>",
            parse_mode=ParseMode.HTML
        )
    
    finally:
        # Garantir limpeza do arquivo temporário
        if pdf_path:
            try:
                pdf_generator = PDFGeneratorService()
                pdf_generator.cleanup_file(pdf_path)
            except Exception as e:
                logger.warning(f"Erro final ao limpar arquivo: {e}")


async def button_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para callbacks de botões inline
    
    Processa cliques em botões do teclado inline
    """
    query = update.callback_query
    user = query.from_user
    callback_data = query.data
    
    logger.info(f"Callback recebido de {user.username}: {callback_data}")
    
    # Responder ao callback (remove o loading)
    await query.answer()
    
    # Processar diferentes callbacks
    if callback_data == "start":
        # Simular comando /start
        welcome_message = f"""
🤖 <b>Menu Principal</b>

Olá, {user.first_name}! 👋

<b>📋 Comandos disponíveis:</b>
/start - Mostrar esta mensagem
/help - Ajuda detalhada
/relatorio - Ver relatórios
/nfe - Menu de NFes
/listar - Listar NFes cadastradas
/buscar - Buscar NFe por chave de acesso
"""
        
        keyboard = [
            [
                InlineKeyboardButton("📄 Listar NFes", callback_data="list_nfes"),
                InlineKeyboardButton("🔍 Buscar NFe", callback_data="search_nfe"),
            ],
            [
                InlineKeyboardButton("📊 Relatórios", callback_data="voltar_relatorios"),
            ],
            [
                InlineKeyboardButton("❓ Ajuda", callback_data="help"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            welcome_message,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup
        )
    
    elif callback_data == "help":
        # Mostrar ajuda
        help_message = """
📚 <b>Ajuda Rápida</b>

<b>Como usar:</b>
1. Envie arquivo XML de NFe
2. Use /listar para ver suas NFes
3. Use /buscar [chave] para buscar
4. Use /relatorio para estatísticas

Use /help para ajuda completa.
"""
        keyboard = [
            [InlineKeyboardButton("« Voltar ao Menu", callback_data="start")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            help_message,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup
        )
    
    elif callback_data == "list_nfes":
        # Listar NFes
        await query.edit_message_text(
            "📄 <b>Carregando suas NFes...</b>\n\n"
            "Aguarde...",
            parse_mode=ParseMode.HTML
        )
        
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(NotaFiscal)
                    .where(NotaFiscal.telegram_user_id == user.id)
                    .order_by(NotaFiscal.data_emissao.desc())
                    .limit(10)  # Limitar a 10 mais recentes
                )
                notas = result.scalars().all()
                
                if not notas:
                    await query.edit_message_text(
                        "📄 <b>Lista de NFes</b>\n\n"
                        "❌ Você ainda não tem NFes cadastradas.\n\n"
                        "📤 <b>Para começar:</b>\n"
                        "1. Envie um arquivo XML de NFe para o bot\n"
                        "2. Aguarde o processamento\n"
                        "3. A NFe será adicionada à sua lista\n\n"
                        "💡 Envie um XML agora!",
                        parse_mode=ParseMode.HTML
                    )
                    return
                
                # Montar lista
                message = f"📄 <b>Suas NFes ({len(notas)} mais recentes)</b>\n\n"
                
                for idx, nota in enumerate(notas, 1):
                    message += f"{idx}. <b>NFe {nota.numero}/{nota.serie}</b>\n"
                    message += f"   • <b>Emitente:</b> {nota.nome_emitente}\n"
                    message += f"   • <b>Data:</b> {nota.data_emissao.strftime('%d/%m/%Y')}\n"
                    message += f"   • <b>Valor:</b> R$ {nota.valor_total:,.2f}\n"
                    message += f"   • <b>Chave:</b> <code>{nota.chave_acesso[:20]}...</code>\n"
                    message += "\n"
                
                message += f"\n💡 Use <code>/buscar [chave]</code> para ver detalhes completos"
                
                # Botão para relatórios
                keyboard = [[InlineKeyboardButton("📊 Ver Relatórios", callback_data="voltar_relatorios")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
                logger.info(f"✅ Listagem via botão enviada para {user.username}: {len(notas)} NFes")
                
        except Exception as e:
            logger.error(f"Erro ao listar NFes via botão: {e}", exc_info=True)
            await query.edit_message_text(
                "❌ <b>Erro ao listar NFes!</b>\n\n"
                "Ocorreu um erro ao buscar suas NFes.\n"
                "Tente novamente mais tarde.",
                parse_mode=ParseMode.HTML
            )
    
    elif callback_data == "search_nfe":
        # Buscar NFe (implementar depois)
        await query.edit_message_text(
            "🔍 <b>Buscar NFe</b>\n\n"
            "Use o comando:\n"
            "<code>/buscar [chave_de_acesso]</code>\n\n"
            "Exemplo:\n"
            "<code>/buscar 12345678901234567890123456789012345678901234</code>",
            parse_mode=ParseMode.HTML
        )
    
    # Relatórios
    elif callback_data == "relatorio_impostos":
        await process_relatorio_impostos(query, user)
    
    elif callback_data == "relatorio_itens":
        await process_relatorio_itens(query, user)
    
    elif callback_data == "relatorio_mes":
        await process_relatorio_mes(query, user)
    
    elif callback_data == "relatorio_resumo":
        await process_relatorio_resumo(query, user)
    
    elif callback_data == "pdf_consolidado":
        await generate_pdf_consolidado(query, user)
    
    elif callback_data == "voltar_relatorios":
        # Voltar ao menu de relatórios
        relatorio_message = """
📊 <b>Relatórios de NFe</b>

Escolha o tipo de relatório que deseja visualizar:

💰 <b>Total de Impostos</b>
   Veja o total de impostos por tipo (ICMS, IPI, PIS, COFINS, etc)

📦 <b>Total de Itens</b>
   Estatísticas dos itens/produtos das NFes e ranking dos mais comprados

📅 <b>Notas por Mês</b>
   Visualize a quantidade e valor total de notas por mês/ano

📈 <b>Resumo Geral</b>
   Visão geral de todas as suas NFes
"""
        keyboard = [
            [InlineKeyboardButton("💰 Total de Impostos", callback_data="relatorio_impostos")],
            [InlineKeyboardButton("📦 Total de Itens", callback_data="relatorio_itens")],
            [InlineKeyboardButton("📅 Notas por Mês", callback_data="relatorio_mes")],
            [InlineKeyboardButton("📈 Resumo Geral", callback_data="relatorio_resumo")],
            [InlineKeyboardButton("📄 Gerar PDF Consolidado", callback_data="pdf_consolidado")],
            [InlineKeyboardButton("« Voltar ao Menu", callback_data="start")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            relatorio_message,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup
        )


async def process_relatorio_impostos(query, user):
    """Processa relatório de total de impostos"""
    await query.edit_message_text("⏳ Gerando relatório de impostos...")
    
    try:
        async with AsyncSessionLocal() as db:
            relatorio_service = RelatorioService(db)
            resultado = await relatorio_service.total_impostos(user.id)
        
        if not resultado['impostos']:
            message = """
💰 <b>Total de Impostos</b>

Nenhum imposto encontrado nas suas NFes.
Envie arquivos XML de NFe para começar!
"""
        else:
            message = "💰 <b>Total de Impostos</b>\n\n"
            
            for imp in resultado['impostos']:
                message += f"<b>{imp['tipo']}</b>\n"
                message += f"  • Total: R$ {imp['total']:,.2f}\n"
                message += f"  • Quantidade: {imp['quantidade']}\n\n"
            
            message 
            [InlineKeyboardButton("📄 Gerar PDF", callback_data="pdf_consolidado")],
            [InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]
        
            message += f"<b>TOTAL GERAL:</b> R$ {resultado['total_geral']:,.2f}"
        
        keyboard = [[InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Erro ao gerar relatório de impostos: {e}")
        await query.edit_message_text(
            "❌ Erro ao gerar relatório.\nTente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def process_relatorio_itens(query, user):
    """Processa relatório de total de itens"""
    await query.edit_message_text("⏳ Gerando relatório de itens...")
    
    try:
        async with AsyncSessionLocal() as db:
            relatorio_service = RelatorioService(db)
            resultado = await relatorio_service.total_itens(user.id)
        
        if resultado['total_itens'] == 0:
            message = """
📦 <b>Total de Itens</b>

Nenhum item encontrado nas suas NFes.
Envie arquivos XML de NFe para começar!
"""
        else:
            message = f"""
📦 <b>Total de Itens</b>

<b>Estatísticas Gerais:</b>
• Total de itens: {resultado['total_itens']}
• Quantidade total: {resultado['quantidade_total']:,.2f}
• Valor total: R$ {resultado['valor_total']:,.2f}

"""
            if resultado['top_produtos']:
                message += "<b>🏆 Top 5 Produtos:</b>\n\n"
                for idx, prod in enumerate(resultado['top_produtos'], 1):
                    message += f"{idx}. <b>{prod['descricao']}</b>\n"
                    message += f"   • Qtd: {prod['quantidade']:,.2f}\n"
                    message += f"   • Valor: R$ {prod['valor']:,.2f}\n\n"
        
        keyboard = [
            [InlineKeyboardButton("📄 Gerar PDF", callback_data="pdf_consolidado")],
            [InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Erro ao gerar relatório de itens: {e}")
        await query.edit_message_text(
            "❌ Erro ao gerar relatório.\nTente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def process_relatorio_mes(query, user):
    """Processa relatório de notas por mês"""
    await query.edit_message_text("⏳ Gerando relatório mensal...")
    
    try:
        async with AsyncSessionLocal() as db:
            relatorio_service = RelatorioService(db)
            resultado = await relatorio_service.notas_por_mes(user.id)
        
        if not resultado['notas_por_mes']:
            message = """
📅 <b>Notas por Mês</b>

Nenhuma nota encontrada.
Envie arquivos XML de NFe para começar!
"""
        else:
            message = "📅 <b>Notas por Mês</b>\n\n"
            
            for nota in resultado['notas_por_mes']:
                message += f"<b>{nota['mes_nome']}/{nota['ano']}</b>\n"
                message += f"  • Notas: {nota['quantidade']}\n"
                message += f"  • Valor: R$ {nota['valor_total']:,.2f}\n\n"
            
            message += f"━━━━━━━━━━━━━━━━━━━━\n"
            message 
            [InlineKeyboardButton("📄 Gerar PDF", callback_data="pdf_consolidado")],
            [InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]
        
            message += f"<b>Valor Total:</b> R$ {resultado['total_valor']:,.2f}"
        
        keyboard = [[InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Erro ao gerar relatório mensal: {e}")
        await query.edit_message_text(
            "❌ Erro ao gerar relatório.\nTente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def process_relatorio_resumo(query, user):
    """Processa relatório de resumo geral"""
    await query.edit_message_text("⏳ Gerando resumo geral...")
    
    try:
        async with AsyncSessionLocal() as db:
            relatorio_service = RelatorioService(db)
            resultado = await relatorio_service.resumo_geral(user.id)
        
        if resultado['total_notas'] == 0:
            message = """
📈 <b>Resumo Geral</b>

Nenhuma nota encontrada.
Envie arquivos XML de NFe para começar!
"""
        else:
            primeira = resultado['primeira_nota'].strftime('%d/%m/%Y') if resultado['primeira_nota'] else '-'
            ultima = resultado['ultima_nota'].strftime('%d/%m/%Y') if resultado['ultima_nota'] else '-'
            
            message = f"""
📈 <b>Resumo Geral</b>

<b>📊 Estatísticas:</b>
• Total de NFes: {resultado['total_notas']}
• Valor Total: R$ {resultado['valor_total']:,.2f}
• Valor Médio: R$ {resultado['valor_medio']:,.2f}

<b>📅 Período:</b>
• Primeira NFe: {primeira}
• Última NFe: {ultima}
"""
        
        keyboard = [[InlineKeyboardButton("« Voltar aos Relatórios", callback_data="voltar_relatorios")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        
    except Exception as e:
        logger.error(f"Erro ao gerar resumo geral: {e}")
        await query.edit_message_text(
            "❌ Erro ao gerar relatório.\nTente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def document_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para documentos enviados ao bot - FUNÇÃO PRINCIPAL DO BOT
    
    Esta é a função mais crítica do sistema, responsável por processar
    arquivos XML de NFe enviados pelos usuários.
    
    Implementa 5 níveis de validação sequencial:
    1. Tipo de arquivo (deve ser .xml)
    2. Tamanho do arquivo (máximo 20MB)
    3. Download e decodificação (UTF-8)
    4. Conteúdo mínimo (> 100 caracteres)
    5. Parse e salvamento no banco de dados
    
    Args:
        update: Objeto Update do Telegram contendo o documento
        context: Contexto da aplicação com acesso ao bot
        
    Comportamento:
        - Valida arquivo antes de processar
        - Exibe mensagens de progresso
        - Faz parse do XML extraindo dados estruturados
        - Salva NFe, itens e impostos no banco
        - Retorna mensagem de sucesso com resumo
        
    Validações específicas:
        - Extensão .xml obrigatória
        - Tamanho máximo 20MB
        - Codificação UTF-8
        - Conteúdo mínimo 100 caracteres
        - Estrutura XML válida
        - Campos obrigatórios presentes
        
    Tratamento de erros:
        - InvalidFileError: Arquivo não é XML ou está vazio
        - InvalidXMLError: XML malformado ou não é NFe
        - ValidationError: Dados da NFe inválidos
        - DatabaseError: Erro ao salvar (ex: NFe duplicada)
        - ProcessingError: Erro geral de processamento
        
    Retorno ao usuário:
        - Mensagem de sucesso com dados da NFe (número, emitente, valor)
        - Ou mensagem de erro específica com instruções
        - Todas as mensagens formatadas em HTML
    """
    user = update.effective_user
    document = update.message.document
    
    logger.info(f"📄 Documento recebido de {user.username} ({user.id}): {document.file_name}")
    
    # Validação 1: Tipo de arquivo
    if not document.file_name.lower().endswith('.xml'):
        logger.warning(f"Arquivo inválido enviado por {user.username}: {document.file_name}")
        await update.message.reply_text(
            "❌ <b>Arquivo inválido!</b>\n\n"
            "Por favor, envie apenas arquivos <b>XML</b> de Nota Fiscal Eletrônica (NFe).\n\n"
            "📝 <b>Extensões aceitas:</b> .xml\n"
            "📦 <b>Tipo esperado:</b> NFe XML\n\n"
            "💡 <b>Dica:</b> Certifique-se de que está enviando o arquivo XML da NFe, "
            "não um PDF ou outro formato.",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Validação 2: Tamanho do arquivo
    max_size = 20 * 1024 * 1024  # 20MB
    if document.file_size > max_size:
        logger.warning(f"Arquivo muito grande enviado por {user.username}: {document.file_size} bytes")
        await update.message.reply_text(
            "❌ <b>Arquivo muito grande!</b>\n\n"
            f"📏 <b>Tamanho do arquivo:</b> {document.file_size / 1024 / 1024:.2f}MB\n"
            f"📏 <b>Tamanho máximo:</b> {max_size / 1024 / 1024:.0f}MB\n\n"
            "Por favor, envie um arquivo menor.",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Enviar mensagem de processamento
    processing_msg = await update.message.reply_text(
        "⏳ <b>Processando NFe...</b>\n\n"
        "📝 Validando XML...\n"
        "💾 Preparando para salvar...\n\n"
        "Por favor, aguarde.",
        parse_mode=ParseMode.HTML
    )
    
    xml_content = None
    
    try:
        # Validação 3: Download do arquivo
        try:
            logger.info(f"Baixando arquivo {document.file_name}...")
            file = await context.bot.get_file(document.file_id)
            xml_bytes = await file.download_as_bytearray()
            xml_content = xml_bytes.decode('utf-8')
            logger.info(f"Arquivo baixado: {len(xml_content)} caracteres")
        except UnicodeDecodeError as e:
            logger.error(f"Erro de codificação ao ler XML: {e}")
            raise InvalidFileError(
                f"Erro de codificação: {e}",
                "❌ <b>Erro de codificação do arquivo!</b>\n\n"
                "O arquivo não está em formato UTF-8 válido.\n"
                "Certifique-se de que é um XML válido."
            )
        except Exception as e:
            logger.error(f"Erro ao baixar arquivo: {e}", exc_info=True)
            raise InvalidFileError(
                f"Erro ao baixar arquivo: {e}",
                "❌ <b>Erro ao baixar o arquivo!</b>\n\n"
                "Não foi possível baixar o arquivo do Telegram.\n"
                "Tente enviar novamente."
            )
        
        # Validação 4: Conteúdo não vazio
        if not xml_content or len(xml_content.strip()) < 100:
            logger.error(f"XML muito pequeno ou vazio: {len(xml_content) if xml_content else 0} chars")
            raise InvalidXMLError(
                "XML vazio ou muito pequeno",
                "❌ <b>Arquivo inválido!</b>\n\n"
                "O arquivo XML está vazio ou muito pequeno.\n"
                "Envie um arquivo XML de NFe válido."
            )
        
        # Atualizar mensagem
        await processing_msg.edit_text(
            "⏳ <b>Processando NFe...</b>\n\n"
            "✅ Arquivo baixado\n"
            "📝 Lendo estrutura XML...\n"
            "💾 Aguardando salvamento...\n\n"
            "Por favor, aguarde.",
            parse_mode=ParseMode.HTML
        )
        
        # Validação 5: Processar XML e salvar no banco
        async with AsyncSessionLocal() as db:
            processor = NFeProcessorService(db)
            
            try:
                result = await processor.process_xml(xml_content, user.id)
                logger.info(f"✅ NFe processada com sucesso: ID {result['id']}")
            except (InvalidXMLError, ValidationError) as e:
                # Erros de validação com mensagens amigáveis
                logger.warning(f"Erro de validação: {e.message}")
                raise
            except DatabaseError as e:
                # Erros de banco de dados
                logger.error(f"Erro de banco: {e.message}")
                raise
            except Exception as e:
                # Outros erros
                logger.error(f"Erro ao processar XML: {e}", exc_info=True)
                raise ProcessingError(
                    f"Erro ao processar: {e}",
                    "❌ <b>Erro ao processar NFe!</b>\n\n"
                    "Ocorreu um erro inesperado ao processar o arquivo.\n"
                    "Tente novamente ou contate o suporte."
                )
        
        # Sucesso!
        success_message = f"""
✅ <b>NFe Processada com Sucesso!</b>

📋 <b>Informações da NFe:</b>
• <b>Número:</b> {result['numero']}/{result['serie']}
• <b>Emitente:</b> {result['emitente']}
• <b>Valor:</b> R$ {result['valor_total']:,.2f}
• <b>Data:</b> {result['data_emissao'].strftime('%d/%m/%Y')}

📦 <b>Itens:</b> {result['total_itens']}
💰 <b>Impostos:</b> {result['total_impostos']}

Use /relatorio para ver estatísticas!
"""
        
        await processing_msg.edit_text(success_message, parse_mode=ParseMode.HTML)
        logger.info(f"✅ Processamento concluído para {user.username}")
        
    except InvalidFileError as e:
        logger.warning(f"Arquivo inválido: {e.user_message}")
        await processing_msg.edit_text(e.user_message, parse_mode=ParseMode.HTML)
        
    except InvalidXMLError as e:
        logger.warning(f"XML inválido: {e.user_message}")
        await processing_msg.edit_text(e.user_message, parse_mode=ParseMode.HTML)
        
    except ValidationError as e:
        logger.warning(f"Erro de validação: {e.user_message}")
        await processing_msg.edit_text(e.user_message, parse_mode=ParseMode.HTML)
        
    except DatabaseError as e:
        logger.error(f"Erro de banco de dados: {e.message}")
        await processing_msg.edit_text(
            f"{e.user_message}\n\n"
            "🔧 <b>Possíveis causas:</b>\n"
            "• Banco de dados indisponível\n"
            "• NFe já cadastrada\n"
            "• Erro de conexão\n\n"
            "Tente novamente em alguns instantes.",
            parse_mode=ParseMode.HTML
        )
        
    except ProcessingError as e:
        logger.error(f"Erro de processamento: {e.message}")
        await processing_msg.edit_text(
            f"{e.user_message}\n\n"
            "📞 Se o problema persistir, contate o suporte.",
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Erro inesperado no handler de documentos: {e}", exc_info=True)
        await processing_msg.edit_text(
            "❌ <b>Erro Inesperado!</b>\n\n"
            "Ocorreu um erro inesperado ao processar seu arquivo.\n\n"
            "🔧 <b>O que fazer:</b>\n"
            "• Verifique se o arquivo é um XML válido\n"
            "• Tente enviar novamente\n"
            "• Se o problema persistir, contate o suporte\n\n"
            f"🆔 <b>Código do erro:</b> <code>{type(e).__name__}</code>",
            parse_mode=ParseMode.HTML
        )
        # Download do arquivo
        logger.info(f"Baixando arquivo: {document.file_name}")
        file = await document.get_file()
        xml_bytes = await file.download_as_bytearray()
        xml_content = xml_bytes.decode('utf-8')
        
        # Validar se é uma NFe
        parser = NFeXMLParser()
        if not parser.validate(xml_content):
            await processing_msg.edit_text(
                "❌ <b>XML Inválido!</b>\n\n"
                "O arquivo enviado não é uma Nota Fiscal Eletrônica válida.\n\n"
                "Certifique-se de enviar o XML correto da NFe.",
                parse_mode=ParseMode.HTML
            )
            return
        
        # Processar NFe
        logger.info("Processando NFe com parser")
        async with AsyncSessionLocal() as db:
            processor = NFeProcessorService(db)
            nfe_result = await processor.process_xml(xml_content, user.id)
        
        # Formatar mensagem de sucesso
        success_message = f"""
✅ <b>NFe Processada com Sucesso!</b>

📄 <b>Dados da Nota:</b>
• <b>Número:</b> {nfe_result['numero']} / Série: {nfe_result['serie']}
• <b>Emitente:</b> {nfe_result['emitente']}
• <b>Data:</b> {nfe_result['data_emissao'].strftime('%d/%m/%Y')}
• <b>Valor Total:</b> R$ {nfe_result['valor_total']:,.2f}

📦 <b>Detalhes:</b>
• {nfe_result['total_itens']} item(ns)
• {nfe_result['total_impostos']} imposto(s)

🔑 <b>Chave de Acesso:</b>
<code>{nfe_result['chave_acesso']}</code>

A NFe foi salva no banco de dados e pode ser consultada a qualquer momento.
"""
        
        # Criar teclado com opções
        keyboard = [
            [
                InlineKeyboardButton("📄 Ver Detalhes", callback_data=f"view_nfe_{nfe_result['id']}"),
                InlineKeyboardButton("📋 Listar Todas", callback_data="list_nfes"),
            ],
            [
                InlineKeyboardButton("« Menu Principal", callback_data="start"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await processing_msg.edit_text(
            success_message,
            parse_mode=ParseMode.HTML,
            reply_markup=reply_markup
        )
        
        logger.info(f"NFe {nfe_result['numero']} processada com sucesso para {user.username}")
        
    except ValueError as e:
        # Erro de validação
        logger.error(f"Erro de validação: {e}")
        await processing_msg.edit_text(
            f"❌ <b>Erro ao processar NFe</b>\n\n"
            f"<b>Detalhes:</b> {str(e)}\n\n"
            f"Verifique se o arquivo XML está correto e tente novamente.",
            parse_mode=ParseMode.HTML
        )
    
    except Exception as e:
        # Erro genérico
        logger.error(f"Erro ao processar documento: {e}", exc_info=True)
        await processing_msg.edit_text(
            "❌ <b>Erro ao processar arquivo</b>\n\n"
            "Ocorreu um erro inesperado ao processar o arquivo XML.\n"
            "Por favor, tente novamente ou entre em contato com o suporte.",
            parse_mode=ParseMode.HTML
        )


async def buscar_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para o comando /buscar
    
    Busca uma NFe pela chave de acesso
    
    Uso: /buscar <chave_de_acesso>
    Exemplo: /buscar 35251202948278000110550010002975101031592890
    """
    user = update.effective_user
    
    # Verificar se foi fornecida a chave de acesso
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "🔍 <b>Buscar NFe por Chave de Acesso</b>\n\n"
            "<b>Como usar:</b>\n"
            "<code>/buscar [chave_de_acesso]</code>\n\n"
            "<b>Exemplo:</b>\n"
            "<code>/buscar 35251202948278000110550010002975101031592890</code>\n\n"
            "💡 <b>Dica:</b> A chave de acesso tem 44 dígitos e está no XML da NFe.",
            parse_mode=ParseMode.HTML
        )
        return
    
    chave_acesso = context.args[0].strip()
    
    # Validar tamanho da chave
    if len(chave_acesso) != 44:
        await update.message.reply_text(
            "❌ <b>Chave de acesso inválida!</b>\n\n"
            f"A chave fornecida tem {len(chave_acesso)} dígitos.\n"
            "A chave de acesso deve ter exatamente <b>44 dígitos</b>.\n\n"
            "<b>Formato correto:</b>\n"
            "<code>35251202948278000110550010002975101031592890</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Validar se são apenas números
    if not chave_acesso.isdigit():
        await update.message.reply_text(
            "❌ <b>Chave de acesso inválida!</b>\n\n"
            "A chave de acesso deve conter apenas <b>números</b>.\n\n"
            "<b>Formato correto:</b>\n"
            "<code>35251202948278000110550010002975101031592890</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Buscar no banco
    searching_msg = await update.message.reply_text(
        "🔍 <b>Buscando NFe...</b>\n\n"
        f"Chave: <code>{chave_acesso}</code>\n\n"
        "Aguarde...",
        parse_mode=ParseMode.HTML
    )
    
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(NotaFiscal)
                .where(NotaFiscal.chave_acesso == chave_acesso)
                .where(NotaFiscal.telegram_user_id == user.id)
            )
            nota = result.scalar_one_or_none()
            
            if not nota:
                await searching_msg.edit_text(
                    "❌ <b>NFe não encontrada!</b>\n\n"
                    f"Chave: <code>{chave_acesso}</code>\n\n"
                    "<b>Possíveis motivos:</b>\n"
                    "• NFe não foi cadastrada ainda\n"
                    "• Chave de acesso incorreta\n"
                    "• NFe pertence a outro usuário\n\n"
                    "💡 Envie o XML da NFe para cadastrá-la!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Buscar itens e impostos
            result_itens = await db.execute(
                select(ItemNota)
                .where(ItemNota.nota_fiscal_id == nota.id)
            )
            itens = result_itens.scalars().all()
            
            result_impostos = await db.execute(
                select(ImpostoNota)
                .where(ImpostoNota.nota_fiscal_id == nota.id)
            )
            impostos = result_impostos.scalars().all()
            
            # Calcular totais
            total_impostos = sum(float(imp.valor) for imp in impostos)
            total_itens = len(itens)
            
            # Montar mensagem
            message = f"""
✅ <b>NFe Encontrada!</b>

📋 <b>Informações Gerais:</b>
• <b>Número:</b> {nota.numero}/{nota.serie}
• <b>Data:</b> {nota.data_emissao.strftime('%d/%m/%Y')}
• <b>Status:</b> {nota.status.value}

👤 <b>Emitente:</b>
• <b>Nome:</b> {nota.nome_emitente}
• <b>CNPJ:</b> {nota.cnpj_emitente}

💰 <b>Valores:</b>
• <b>Valor Total:</b> R$ {nota.valor_total:,.2f}
• <b>Total Impostos:</b> R$ {total_impostos:,.2f}
• <b>Total Itens:</b> {total_itens}

🔑 <b>Chave de Acesso:</b>
<code>{nota.chave_acesso}</code>
"""
            
            # Botão para ver relatórios
            keyboard = [[InlineKeyboardButton("📊 Ver Relatórios", callback_data="voltar_relatorios")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await searching_msg.edit_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
            logger.info(f"✅ NFe encontrada para {user.username}: {chave_acesso}")
            
    except Exception as e:
        logger.error(f"Erro ao buscar NFe: {e}", exc_info=True)
        await searching_msg.edit_text(
            "❌ <b>Erro ao buscar NFe!</b>\n\n"
            "Ocorreu um erro ao buscar a NFe no banco de dados.\n"
            "Tente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def listar_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para o comando /listar
    
    Lista todas as NFes do usuário
    """
    user = update.effective_user
    
    loading_msg = await update.message.reply_text(
        "📄 <b>Carregando suas NFes...</b>\n\n"
        "Aguarde...",
        parse_mode=ParseMode.HTML
    )
    
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(NotaFiscal)
                .where(NotaFiscal.telegram_user_id == user.id)
                .order_by(NotaFiscal.data_emissao.desc())
                .limit(10)  # Limitar a 10 mais recentes
            )
            notas = result.scalars().all()
            
            if not notas:
                await loading_msg.edit_text(
                    "📄 <b>Lista de NFes</b>\n\n"
                    "❌ Você ainda não tem NFes cadastradas.\n\n"
                    "📤 <b>Para começar:</b>\n"
                    "1. Envie um arquivo XML de NFe para o bot\n"
                    "2. Aguarde o processamento\n"
                    "3. A NFe será adicionada à sua lista\n\n"
                    "💡 Envie um XML agora!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Montar lista
            message = f"📄 <b>Suas NFes ({len(notas)} mais recentes)</b>\n\n"
            
            for idx, nota in enumerate(notas, 1):
                message += f"{idx}. <b>NFe {nota.numero}/{nota.serie}</b>\n"
                message += f"   • <b>Emitente:</b> {nota.nome_emitente}\n"
                message += f"   • <b>Data:</b> {nota.data_emissao.strftime('%d/%m/%Y')}\n"
                message += f"   • <b>Valor:</b> R$ {nota.valor_total:,.2f}\n"
                message += f"   • <b>Chave:</b> <code>{nota.chave_acesso[:20]}...</code>\n"
                message += "\n"
            
            message += f"\n💡 Use <code>/buscar [chave]</code> para ver detalhes completos"
            
            # Botão para relatórios
            keyboard = [[InlineKeyboardButton("📊 Ver Relatórios", callback_data="voltar_relatorios")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await loading_msg.edit_text(message, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
            logger.info(f"✅ Listagem enviada para {user.username}: {len(notas)} NFes")
            
    except Exception as e:
        logger.error(f"Erro ao listar NFes: {e}", exc_info=True)
        await loading_msg.edit_text(
            "❌ <b>Erro ao listar NFes!</b>\n\n"
            "Ocorreu um erro ao buscar suas NFes.\n"
            "Tente novamente mais tarde.",
            parse_mode=ParseMode.HTML
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler global de erros
    
    Captura e loga todos os erros não tratados
    """
    logger.error(f"Erro ao processar update: {context.error}", exc_info=context.error)
    
    # Tentar notificar o usuário
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Ocorreu um erro ao processar sua solicitação.\n"
                "Por favor, tente novamente mais tarde."
            )
    except Exception as e:
        logger.error(f"Erro ao enviar mensagem de erro: {e}")

