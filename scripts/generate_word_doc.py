# -*- coding: utf-8 -*-
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import html


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "Documentacao_Gasolina_IA.docx"


SECTIONS = [
    ("Documentação do Sistema Gasolina IA", "title"),
    (
        "Este documento explica como o projeto foi organizado, como o código funciona e como cada framework ou biblioteca foi utilizado no MVP universitário de previsão de tendências no preço da gasolina.",
        "p",
    ),
    ("1. Objetivo do Projeto", "h1"),
    (
        "O sistema tem como objetivo coletar dados externos relacionados ao preço da gasolina, notícias internacionais e indicadores econômicos, processar esses dados e gerar uma previsão de tendência usando inteligência artificial.",
        "p",
    ),
    (
        "A previsão classifica o cenário em três possibilidades: alta, queda ou estabilidade. Além disso, o sistema mostra uma probabilidade de confiança e registra todo o histórico em banco de dados SQLite.",
        "p",
    ),
    ("2. Visão Geral da Arquitetura", "h1"),
    (
        "A arquitetura foi separada em módulos para deixar o projeto mais profissional e fácil de manter. A pasta app concentra a regra de negócio, coleta de dados, tratamento, IA, banco, API e agendamento. O arquivo dashboard.py contém a interface web em Streamlit.",
        "p",
    ),
    (
        "Fluxo principal: coleta de dados externos, limpeza e tratamento, transformação das notícias em variáveis numéricas, execução do modelo de Machine Learning, gravação da previsão no SQLite e exibição pela API e pelo dashboard.",
        "p",
    ),
    ("3. Estrutura de Pastas", "h1"),
    ("main.py: executa manualmente o pipeline completo de coleta e previsão.", "bullet"),
    ("run_api.py: inicia o servidor FastAPI.", "bullet"),
    ("dashboard.py: interface visual feita com Streamlit.", "bullet"),
    ("app/api.py: endpoints HTTP da aplicação.", "bullet"),
    ("app/collectors.py: coleta dólar, petróleo, notícias e preço da gasolina.", "bullet"),
    ("app/anp_client.py: baixa e interpreta o CSV público da ANP.", "bullet"),
    ("app/processing.py: trata os dados com Pandas e NumPy.", "bullet"),
    ("app/nlp.py: transforma textos de notícias em scores simples.", "bullet"),
    ("app/ml_model.py: treina e executa o modelo Scikit-Learn.", "bullet"),
    ("app/database.py: cria tabelas e executa consultas SQLite.", "bullet"),
    ("app/scheduler.py: agenda execuções automáticas com APScheduler.", "bullet"),
    ("app/reports.py: exporta relatórios XLSX.", "bullet"),
    ("app/config.py: centraliza variáveis de ambiente e configurações.", "bullet"),
    ("4. Funcionamento do Pipeline", "h1"),
    (
        "O pipeline é coordenado por app/pipeline.py. A função run_pipeline inicializa o banco, executa a coleta dos dados externos e chama a função de previsão. O resultado é um dicionário com informações da coleta e da previsão gerada.",
        "p",
    ),
    (
        "Na prática, quando o usuário executa python main.py ou chama o endpoint POST /api/coletar, o sistema passa pelo mesmo fluxo centralizado. Isso evita duplicação de lógica entre execução manual, API e agendamento automático.",
        "p",
    ),
    ("5. Coleta de Dados", "h1"),
    (
        "A coleta está em app/collectors.py. O sistema consulta a ANP para obter o preço médio da gasolina no Brasil, a AwesomeAPI para a cotação do dólar, o Yahoo Finance Chart API para Brent e WTI, e o Google News RSS para notícias internacionais.",
        "p",
    ),
    (
        "O código possui tratamento de erros. Se uma fonte externa falhar, o sistema registra o problema nos logs, preserva os dados existentes e usa valores de fallback quando necessário. Isso deixa o MVP mais estável para apresentação.",
        "p",
    ),
    ("6. Uso do Pandas e NumPy", "h1"),
    (
        "Pandas é usado em app/processing.py para organizar os dados em DataFrames, converter colunas para valores numéricos, calcular médias e preparar o conjunto de atributos que será enviado ao modelo de IA.",
        "p",
    ),
    (
        "NumPy é usado para cálculos numéricos, especialmente médias e tratamento de valores ausentes. Juntas, essas bibliotecas fazem a etapa de limpeza e engenharia de atributos do projeto.",
        "p",
    ),
    ("7. NLP Simples nas Notícias", "h1"),
    (
        "O módulo app/nlp.py aplica uma abordagem simples de Processamento de Linguagem Natural. Ele normaliza o texto das manchetes, remove acentos e procura palavras-chave associadas a risco ou alívio no mercado de petróleo.",
        "p",
    ),
    (
        "Exemplos de palavras de risco são guerra, sanção, OPEP, corte, ataque e crise. Exemplos de palavras de alívio são queda, acordo, paz e aumento de oferta. A partir disso, o sistema gera risk_score e sentiment_score.",
        "p",
    ),
    ("8. Uso do Scikit-Learn", "h1"),
    (
        "O Scikit-Learn é utilizado em app/ml_model.py. O MVP usa um Pipeline com StandardScaler e LogisticRegression. O StandardScaler padroniza as variáveis numéricas e a LogisticRegression classifica a tendência em alta, queda ou estabilidade.",
        "p",
    ),
    (
        "Como o projeto ainda não possui uma base histórica real rotulada, foi criada uma base sintética inicial baseada em regras econômicas simples. Essa escolha é adequada para um MVP acadêmico, pois demonstra o funcionamento completo da arquitetura de IA.",
        "p",
    ),
    (
        "As variáveis usadas pelo modelo incluem cotação do dólar, Brent, WTI, preço médio da gasolina, risco médio das notícias, sentimento médio das notícias, quantidade de notícias e variação recente da gasolina.",
        "p",
    ),
    ("9. Banco de Dados SQLite", "h1"),
    (
        "O SQLite é usado por simplicidade e por permitir deploy local sem servidor externo. O arquivo do banco fica em data/gasolina.sqlite3. As tabelas armazenam preços de combustíveis, execuções de importação, indicadores econômicos, notícias e previsões.",
        "p",
    ),
    (
        "O módulo app/database.py concentra a criação do schema e as funções de inserção e consulta. Essa separação evita que SQL fique espalhado pelo restante do sistema.",
        "p",
    ),
    ("10. Backend com FastAPI", "h1"),
    (
        "FastAPI foi escolhido para o backend por ser moderno, rápido e gerar documentação automática. O arquivo app/api.py cria a aplicação e define os endpoints do sistema.",
        "p",
    ),
    ("GET /health: verifica se a API está ativa.", "bullet"),
    ("GET /api/dashboard: retorna os dados consolidados para o dashboard.", "bullet"),
    ("POST /api/coletar: executa coleta, tratamento, previsão e grava no histórico.", "bullet"),
    ("GET /api/previsao: retorna a previsão mais recente.", "bullet"),
    ("GET /api/historico: retorna previsões, indicadores e notícias.", "bullet"),
    ("GET /api/fontes: mostra as fontes consultadas.", "bullet"),
    ("POST /api/relatorio: gera relatório XLSX.", "bullet"),
    (
        "A documentação automática fica disponível em http://127.0.0.1:8000/docs quando a API está rodando.",
        "p",
    ),
    ("11. Interface Web com Streamlit", "h1"),
    (
        "Streamlit foi usado para criar o dashboard visual em dashboard.py. Ele permite construir telas de análise de dados rapidamente usando apenas Python.",
        "p",
    ),
    (
        "A interface mostra tendência prevista, confiança, indicadores econômicos, gráficos, histórico de previsões, notícias coletadas com scores de NLP, preço médio por estado e fontes consultadas.",
        "p",
    ),
    (
        "O dashboard consome os dados da API FastAPI. Dessa forma, a interface fica separada da lógica de negócio e pode ser evoluída sem alterar o núcleo do sistema.",
        "p",
    ),
    ("12. APScheduler", "h1"),
    (
        "APScheduler é usado em app/scheduler.py para executar o pipeline automaticamente pela manhã e à noite. Os horários são configuráveis por variáveis de ambiente: SCHEDULE_MORNING e SCHEDULE_NIGHT.",
        "p",
    ),
    (
        "Quando a API FastAPI sobe, o agendador é iniciado no evento de startup. Assim o sistema continua coletando dados periodicamente mesmo sem ação manual do usuário.",
        "p",
    ),
    ("13. Logs, Cache e Tratamento de Erros", "h1"),
    (
        "O sistema possui logs configurados em app/logging_config.py. Os arquivos são gravados na pasta logs e ajudam a auditar falhas de coleta, execução do pipeline e comportamento do agendador.",
        "p",
    ),
    (
        "O cache simples em app/cache.py evita chamadas repetidas às mesmas fontes externas em curto intervalo. Isso melhora a performance e reduz risco de bloqueio por excesso de requisições.",
        "p",
    ),
    (
        "O tratamento de erros está presente principalmente na coleta externa. Se uma API estiver indisponível, o sistema continua funcionando com dados já existentes ou valores padrão configuráveis.",
        "p",
    ),
    ("14. Docker e Deploy Local", "h1"),
    (
        "O Dockerfile permite empacotar o projeto em um container. O docker-compose.yml sobe dois serviços: api, com FastAPI, e dashboard, com Streamlit.",
        "p",
    ),
    (
        "Esse recurso facilita a apresentação em outro computador, pois reduz problemas de ambiente e dependências.",
        "p",
    ),
    ("15. Como Executar", "h1"),
    ("Instalar dependências: pip install -r requirements.txt", "bullet"),
    ("Executar pipeline manual: python main.py", "bullet"),
    ("Subir API: python run_api.py", "bullet"),
    ("Abrir documentação da API: http://127.0.0.1:8000/docs", "bullet"),
    ("Subir dashboard: streamlit run dashboard.py", "bullet"),
    ("Abrir dashboard: http://localhost:8501", "bullet"),
    ("Executar com Docker: docker compose up --build", "bullet"),
    ("16. Considerações Finais", "h1"),
    (
        "O projeto apresenta uma arquitetura modular e profissional para um MVP universitário. Ele integra coleta de dados, banco de dados, análise com Pandas e NumPy, NLP simples, Machine Learning com Scikit-Learn, API com FastAPI e dashboard com Streamlit.",
        "p",
    ),
    (
        "A principal melhoria futura seria substituir a base sintética inicial do modelo por uma base histórica real rotulada, permitindo treinar uma IA mais precisa e validada estatisticamente.",
        "p",
    ),
]


def paragraph_xml(text: str, style: str) -> str:
    escaped = html.escape(text)
    if style == "title":
        return f'<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>{escaped}</w:t></w:r></w:p>'
    if style == "h1":
        return f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>{escaped}</w:t></w:r></w:p>'
    if style == "bullet":
        return (
            '<w:p><w:pPr><w:pStyle w:val="ListBullet"/></w:pPr>'
            f'<w:r><w:t>{escaped}</w:t></w:r></w:p>'
        )
    return f'<w:p><w:r><w:t>{escaped}</w:t></w:r></w:p>'


def build_document_xml() -> str:
    body = "\n".join(paragraph_xml(text, style) for text, style in SECTIONS)
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>'''


CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

DOCUMENT_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr>
    <w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:basedOn w:val="Normal"/>
    <w:rPr><w:b/><w:sz w:val="36"/><w:szCs w:val="36"/><w:color w:val="12372F"/></w:rPr>
    <w:pPr><w:spacing w:after="360"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:rPr><w:b/><w:sz w:val="28"/><w:szCs w:val="28"/><w:color w:val="1F7A5C"/></w:rPr>
    <w:pPr><w:spacing w:before="260" w:after="160"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListBullet">
    <w:name w:val="List Bullet"/>
    <w:basedOn w:val="Normal"/>
    <w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>
  </w:style>
</w:styles>'''


def main() -> None:
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", CONTENT_TYPES)
        docx.writestr("_rels/.rels", RELS)
        docx.writestr("word/_rels/document.xml.rels", DOCUMENT_RELS)
        docx.writestr("word/styles.xml", STYLES)
        docx.writestr("word/document.xml", build_document_xml())
    print(OUTPUT)


if __name__ == "__main__":
    main()
