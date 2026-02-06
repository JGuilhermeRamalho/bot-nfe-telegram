-- =====================================================
-- Script de criação do banco de dados MySQL 8.x
-- Bot NFe Telegram
-- =====================================================

-- Criar banco de dados
CREATE DATABASE IF NOT EXISTS bot_nfe
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE bot_nfe;

-- =====================================================
-- Tabela: notas_fiscais
-- Descrição: Armazena informações principais das NFe
-- =====================================================
CREATE TABLE IF NOT EXISTS notas_fiscais (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    numero VARCHAR(20) NOT NULL COMMENT 'Número da nota fiscal',
    serie VARCHAR(10) NOT NULL COMMENT 'Série da nota fiscal',
    chave_acesso VARCHAR(44) NOT NULL UNIQUE COMMENT 'Chave de acesso de 44 dígitos',
    
    -- Dados do emitente
    cnpj_emitente VARCHAR(14) NOT NULL COMMENT 'CNPJ do emitente (apenas números)',
    nome_emitente VARCHAR(255) NOT NULL COMMENT 'Razão social do emitente',
    
    -- Dados do destinatário
    cnpj_destinatario VARCHAR(14) NULL COMMENT 'CNPJ do destinatário',
    nome_destinatario VARCHAR(255) NULL COMMENT 'Nome do destinatário',
    
    -- Dados da nota
    data_emissao DATETIME NOT NULL COMMENT 'Data de emissão da NFe',
    valor_total DECIMAL(15, 2) NOT NULL COMMENT 'Valor total da nota fiscal',
    arquivo_xml LONGTEXT NULL COMMENT 'Conteúdo do XML da NFe',
    
    -- Status e controle
    status ENUM('pendente', 'processada', 'cancelada', 'erro') DEFAULT 'pendente' COMMENT 'Status da nota',
    telegram_user_id BIGINT NULL COMMENT 'ID do usuário do Telegram que enviou',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT 'Data de criação do registro',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Data da última atualização',
    
    -- Índices
    INDEX idx_chave_acesso (chave_acesso),
    INDEX idx_cnpj_emitente (cnpj_emitente),
    INDEX idx_data_emissao (data_emissao),
    INDEX idx_status (status),
    INDEX idx_telegram_user (telegram_user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Notas fiscais eletrônicas';

-- =====================================================
-- Tabela: itens_nota
-- Descrição: Itens/produtos de cada nota fiscal
-- =====================================================
CREATE TABLE IF NOT EXISTS itens_nota (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nota_fiscal_id BIGINT UNSIGNED NOT NULL COMMENT 'ID da nota fiscal',
    
    -- Dados do item
    numero_item INT NOT NULL COMMENT 'Número sequencial do item na nota',
    codigo_produto VARCHAR(60) NULL COMMENT 'Código do produto',
    descricao VARCHAR(500) NOT NULL COMMENT 'Descrição do produto/serviço',
    ncm VARCHAR(8) NULL COMMENT 'Nomenclatura Comum do Mercosul',
    cfop VARCHAR(4) NULL COMMENT 'Código Fiscal de Operações',
    unidade VARCHAR(10) NULL COMMENT 'Unidade de medida (UN, KG, etc)',
    
    -- Valores
    quantidade DECIMAL(15, 4) NOT NULL DEFAULT 1.0000 COMMENT 'Quantidade',
    valor_unitario DECIMAL(15, 4) NOT NULL COMMENT 'Valor unitário',
    valor_total DECIMAL(15, 2) NOT NULL COMMENT 'Valor total do item',
    valor_desconto DECIMAL(15, 2) DEFAULT 0.00 COMMENT 'Valor de desconto',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Key
    CONSTRAINT fk_itens_nota_fiscal
        FOREIGN KEY (nota_fiscal_id)
        REFERENCES notas_fiscais(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    
    -- Índices
    INDEX idx_nota_fiscal (nota_fiscal_id),
    INDEX idx_codigo_produto (codigo_produto),
    INDEX idx_descricao (descricao(100))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Itens das notas fiscais';

-- =====================================================
-- Tabela: impostos_nota
-- Descrição: Impostos aplicados em cada nota fiscal
-- =====================================================
CREATE TABLE IF NOT EXISTS impostos_nota (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nota_fiscal_id BIGINT UNSIGNED NOT NULL COMMENT 'ID da nota fiscal',
    item_nota_id BIGINT UNSIGNED NULL COMMENT 'ID do item (NULL se for imposto geral)',
    
    -- Dados do imposto
    tipo_imposto ENUM(
        'ICMS',
        'IPI',
        'PIS',
        'COFINS',
        'ISSQN',
        'II',
        'IOF',
        'CSLL',
        'IRPJ',
        'OUTRO'
    ) NOT NULL COMMENT 'Tipo de imposto',
    
    descricao_imposto VARCHAR(100) NULL COMMENT 'Descrição adicional do imposto',
    
    -- Valores
    base_calculo DECIMAL(15, 2) DEFAULT 0.00 COMMENT 'Base de cálculo',
    aliquota DECIMAL(5, 2) DEFAULT 0.00 COMMENT 'Alíquota em percentual',
    valor DECIMAL(15, 2) NOT NULL COMMENT 'Valor do imposto',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    CONSTRAINT fk_impostos_nota_fiscal
        FOREIGN KEY (nota_fiscal_id)
        REFERENCES notas_fiscais(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    
    CONSTRAINT fk_impostos_item_nota
        FOREIGN KEY (item_nota_id)
        REFERENCES itens_nota(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    
    -- Índices
    INDEX idx_nota_fiscal (nota_fiscal_id),
    INDEX idx_item_nota (item_nota_id),
    INDEX idx_tipo_imposto (tipo_imposto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Impostos das notas fiscais';

-- =====================================================
-- Tabela: usuarios_telegram
-- Descrição: Usuários do bot do Telegram
-- =====================================================
CREATE TABLE IF NOT EXISTS usuarios_telegram (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    telegram_id BIGINT NOT NULL UNIQUE COMMENT 'ID único do usuário no Telegram',
    username VARCHAR(255) NULL COMMENT 'Username do Telegram',
    first_name VARCHAR(255) NOT NULL COMMENT 'Primeiro nome',
    last_name VARCHAR(255) NULL COMMENT 'Sobrenome',
    is_active BOOLEAN DEFAULT TRUE COMMENT 'Se o usuário está ativo',
    is_admin BOOLEAN DEFAULT FALSE COMMENT 'Se o usuário é administrador',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_interaction TIMESTAMP NULL COMMENT 'Última interação com o bot',
    
    -- Índices
    INDEX idx_telegram_id (telegram_id),
    INDEX idx_username (username),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Usuários do bot Telegram';

-- =====================================================
-- Tabela: logs_bot
-- Descrição: Log de ações do bot
-- =====================================================
CREATE TABLE IF NOT EXISTS logs_bot (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    telegram_user_id BIGINT NULL COMMENT 'ID do usuário do Telegram',
    action VARCHAR(100) NOT NULL COMMENT 'Ação realizada',
    details TEXT NULL COMMENT 'Detalhes da ação em JSON',
    status ENUM('success', 'error', 'warning') DEFAULT 'success',
    error_message TEXT NULL COMMENT 'Mensagem de erro se houver',
    
    -- Timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Índices
    INDEX idx_telegram_user (telegram_user_id),
    INDEX idx_action (action),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Logs de ações do bot';

-- =====================================================
-- Views úteis
-- =====================================================

-- View: resumo de notas fiscais
CREATE OR REPLACE VIEW vw_resumo_notas AS
SELECT 
    nf.id,
    nf.numero,
    nf.serie,
    nf.chave_acesso,
    nf.nome_emitente,
    nf.data_emissao,
    nf.valor_total,
    nf.status,
    COUNT(DISTINCT in_tab.id) as total_itens,
    SUM(imp.valor) as total_impostos,
    nf.created_at
FROM notas_fiscais nf
LEFT JOIN itens_nota in_tab ON nf.id = in_tab.nota_fiscal_id
LEFT JOIN impostos_nota imp ON nf.id = imp.nota_fiscal_id
GROUP BY nf.id, nf.numero, nf.serie, nf.chave_acesso, nf.nome_emitente, 
         nf.data_emissao, nf.valor_total, nf.status, nf.created_at;

-- View: estatísticas por emitente
CREATE OR REPLACE VIEW vw_estatisticas_emitente AS
SELECT 
    cnpj_emitente,
    nome_emitente,
    COUNT(*) as total_notas,
    SUM(valor_total) as valor_total,
    AVG(valor_total) as valor_medio,
    MIN(data_emissao) as primeira_nota,
    MAX(data_emissao) as ultima_nota
FROM notas_fiscais
GROUP BY cnpj_emitente, nome_emitente;

-- =====================================================
-- Dados de exemplo (opcional - comentado)
-- =====================================================
/*
INSERT INTO notas_fiscais (numero, serie, chave_acesso, cnpj_emitente, nome_emitente, 
                           data_emissao, valor_total, status)
VALUES ('000001', '001', '12345678901234567890123456789012345678901234', 
        '12345678000190', 'Empresa Exemplo LTDA', 
        NOW(), 1500.00, 'processada');

INSERT INTO itens_nota (nota_fiscal_id, numero_item, descricao, quantidade, 
                        valor_unitario, valor_total)
VALUES (1, 1, 'Produto Exemplo', 10.0000, 150.0000, 1500.00);

INSERT INTO impostos_nota (nota_fiscal_id, tipo_imposto, base_calculo, aliquota, valor)
VALUES (1, 'ICMS', 1500.00, 18.00, 270.00);
*/

-- =====================================================
-- Fim do script
-- =====================================================
