"""
Script de teste para geração de PDF
"""
from app.services.pdf_generator_service import PDFGeneratorService
from datetime import datetime

# Dados de exemplo
notas_exemplo = [
    {
        'data_emissao': '15/01/2026',
        'numero': '123/1',
        'emitente': 'Empresa Exemplo LTDA',
        'valor_total': 1500.00,
        'total_impostos': 270.00
    },
    {
        'data_emissao': '20/01/2026',
        'numero': '124/1',
        'emitente': 'Fornecedor ABC LTDA',
        'valor_total': 3200.50,
        'total_impostos': 576.09
    },
    {
        'data_emissao': '25/01/2026',
        'numero': '125/1',
        'emitente': 'Distribuidora XYZ S.A.',
        'valor_total': 850.75,
        'total_impostos': 153.14
    }
]

totalizadores = {
    'total_valor': 5551.25,
    'total_impostos': 999.23,
    'valor_medio': 1850.42,
    'total_itens': 15
}

# Gerar PDF
pdf_service = PDFGeneratorService()
pdf_path = pdf_service.generate_relatorio_consolidado(
    notas_exemplo,
    totalizadores,
    "Usuário Teste"
)

print(f"✅ PDF gerado com sucesso: {pdf_path}")
print(f"📄 Abra o arquivo para visualizar o relatório")
