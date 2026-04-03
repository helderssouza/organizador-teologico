# Arquitetura de OLIVETE

Este documento descreve a estrutura interna do OLIVETE.

## 🏗️ Visão Geral

```
┌─────────────────────────────────────┐
│   app_olivete.py                    │
│   (Interface Streamlit)             │
└──────────────┬──────────────────────┘
               │
        ┌──────┴──────────┬──────────────┬──────────────┐
        │                 │              │              │
    ┌───▼────┐      ┌────▼───┐   ┌─────▼────┐   ┌────▼──────┐
    │Organizador│   │Deduplicador│  │Catalogo  │   │AppConfig  │
    │         │   │        │   │Excel    │   │          │
    └────────┘    └────────┘   └────────┘   └──────────┘
```

## 📄 Arquivos Principais

### `app_olivete.py` (Interface)

**Responsabilidade**: Interface web com Streamlit

**Componentes**:
- `inject_custom_css()` - Estilos personalizados
- `render_header()` - Cabeçalho com logo
- `render_sidebar()` - Menu lateral
- `render_*_tab()` - Abas de funcionalidade
- `main()` - Função principal

**Fluxo**:
1. Carrega configurações
2. Renderiza layout Streamlit
3. Processa inputs do usuário
4. Chama engines apropriados
5. Exibe resultados

### `organizador_teologico.py` (Engine)

**Responsabilidade**: Classificar e organizar livros

**Classes principais**:
```python
class OrganizadorTeologico:
    def organizar_biblioteca(self, caminho: str, modo_seco: bool)
    def detectar_sistema_existente(self, caminho: str)
    def classificar_arquivo(self, arquivo: str) -> str
    def processar_em_lote(self, arquivos: list) -> dict
```

**Fluxo**:
1. Escaneia pasta recursivamente
2. Classifica cada arquivo
3. Cria estrutura de pastas
4. Move ou copia arquivos
5. Retorna relatório

**Categorias de Classificação**:
- Antigo Testamento
- Novo Testamento
- Teologia Sistemática
- Prática Pastoral
- Comentários Bíblicos
- etc.

### `deduplicar_teologia.py` (Engine)

**Responsabilidade**: Detectar e gerenciar duplicatas

**Classes principais**:
```python
class DeduplicadorTeologia:
    def encontrar_duplicatas(self, caminho: str) -> list
    def processar_duplicatas(self, caminho: str) -> dict
    def mover_para_quarentena(self, arquivo: str, destino: str)
    def gerar_relatorio_csv(self, duplicatas: list, arquivo_saida: str)
```

**Métodos de Detecção**:
1. **Hash Binário**: SHA256 do arquivo completo
   - Detecta cópias exatas (mesmo conteúdo)
   
2. **Nome + Extensão**:
   - Encontra "exemplo.pdf" e "exemplo.epub"
   - Mesmo livro em formatos diferentes

**Fluxo**:
1. Escaneia todos os arquivos
2. Calcula hash de cada um
3. Agrupa por hash/nome
4. Identifica duplicatas
5. Escolhe versão preferida
6. Move duplicatas para quarentena
7. Gera relatório

### `gerar_catalogo_xlsx.py` (Engine)

**Responsabilidade**: Gerar catálogo Excel

**Classes principais**:
```python
class CatalogoXLSX:
    def gerar_catalogo(self, caminho: str) -> str
    def adicionar_abas_resumo(self, workbook) -> None
    def adicionar_filtros(self, worksheet) -> None
    def normalizar_busca(self, titulo: str) -> str
```

**Estrutura do XLSX**:
- **Aba 1: Catálogo Completo**
  - Colunas: Nome, Caminho, Tamanho, Data, Formato, etc.
  - Filtros automáticos
  - Coluna de busca normalizada

- **Aba 2: Por Área**
  - Resumo por categorias principais

- **Aba 3: Por Idioma**
  - Separação entre português, inglês, etc.

- **Aba 4: Quarentena**
  - Duplicatas para review

### `app_config.py` (Configurações)

**Responsabilidade**: Centralizar todas as configurações

**Conteúdo**:
```python
# Caminhos
DEFAULT_LIBRARY_ROOT = Path("Teologia")

# Cores (OLIVETE Palette)
COLORS = {
    'verde_profundo': '#003322',
    'areia_clara': '#F4F1EA',
    'ouro_suave': '#C4A76D',
    # ...
}

# Classificações
CATEGORIAS_TEOLOGICAS = {
    '01-Antigo-Testamento': [...],
    '02-Novo-Testamento': [...],
    # ...
}

# Formatos suportados
EXTENSOES_SUPORTADAS = ['.pdf', '.epub', '.mobi', '.txt', '.docx', '.doc']
```

## 🔄 Fluxos de Trabalho

### Fluxo 1: Organizar Biblioteca (Local)

```
Usuário define pasta
       ↓
Modo "seco" ou "aplicar"?
       ↓ Seco
Simula sem alterar arquivos → Preview
       ↓
Usuário revisa → Aprova?
       ↓ Sim
Altera arquivos de verdade
       ↓
Gera relatório com estatísticas
```

### Fluxo 2: Web (Upload ZIP)

```
Usuário faz upload de ZIP
       ↓
Extrai arquivo
       ↓
Processa (organiza/deduplica)
       ↓
Cria ZIP com resultado
       ↓
Disponibiliza download
```

### Fluxo 3: Detectar Duplicatas

```
Escaneia arquivo por arquivo
       ↓
Calcula SHA256
       ↓
Agrupa por hash
       ↓
Detecta mesma extensão
       ↓
Escolhe preferido (qualidade)
       ↓
Move outros para quarentena
       ↓
Gera CSV detalhado
```

### Fluxo 4: Gerar Catálogo

```
Lê arquivos da pasta
       ↓
Extrai metadados
       ↓
Normaliza busca
       ↓
Cria XLSX com estilos
       ↓
Adiciona abas de resumo
       ↓
Disponibiliza download
```

## 🎨 Sistema de Styling (CSS)

**Arquivo**: `app_olivete.py` - função `inject_custom_css()`

**Hierarquia**:
1. **CSS Variables** (`:root`)
   - Define cores da paleta OLIVETE

2. **Sidebar Styling** (`[data-testid="stSidebar"]`)
   - Verde profundo com gradiente
   - Texto branco

3. **Componentes Específicos**
   - Botões (cor ouro)
   - Inputs (bordas sutis)
   - Tooltips (fundo escuro)

4. **Inline Styling** (para componentes dinâmicos)
   - Títulos de seções (spans com cores)
   - Status cards (st.metric)

## 📊 Estrutura de Dados

### Retorno de Organização

```python
{
    'processados': 145,
    'movidos': 120,
    'ja_existentes': 15,
    'erros': 0,
    'tempo_segundos': 23.5,
    'detalhes': [
        {'arquivo': 'nome.pdf', 'status': 'movido'},
        ...
    ]
}
```

### Retorno de Duplicatas

```python
{
    'duplicatas': [
        {
            'principal': 'livro.pdf',
            'duplicas': ['livro.epub', 'livro.txt'],
            'tamanhos': [3.2, 2.1, 0.8],
            'espaço_economizado': 2.9
        },
        ...
    ],
    'total_duplicatas': 43,
    'espaço_total_mb': 156.7
}
```

## 🔐 Segurança

- **Modo Seco**: Nenhum arquivo é alterado até confirmação explícita
- **Quarentena**: Duplicatas vão para `99_DUPLICADOS`, não são deletadas
- **Backup Implícito**: Cópias feitas antes de deletar
- **Validação**: Checksums verificados após operações

## ⚡ Performance

### Otimizações

1. **rglob() Recursivo**: Mais rápido que walk()
2. **SHA256 em Streaming**: Arquivos grandes
3. **Processamento em Lotes**: Reduz I/O
4. **Cache de Classificações**: Nomes já classificados
5. **Modo Web**: Processa em ZIP (mais rápido que folder)

### Gargalos Conhecidos

- Pastas com 100k+ arquivos (considere ZIP)
- Discos lentos (SSD recomendado)
- Arquivos > 1GB (streaming necessário)

## 🧪 Testes

**Estrutura proposta**:
```
tests/
├── test_organizador.py
├── test_deduplicador.py
├── test_catalogo.py
├── test_app.py
└── fixtures/
    ├── biblioteca_teste/
    └── arquivos_sample/
```

## 📚 Dependências

- **Streamlit 1.44.1**: Interface web
- **openpyxl 3.1.5**: Geração XLSX
- **et-xmlfile 2.0.0**: Suporte XML para Excel
- **pathlib**: Gerenciamento de caminhos (stdlib)
- **collections**: Counter para duplicatas (stdlib)
- **hashlib**: SHA256 para hashing (stdlib)

## 🚀 Extensões Futuras

1. **Banco de Dados**
   - SQLite para metadados
   - Busca mais rápida

2. **OCR**
   - Detecção de idioma
   - Classificação automática melhorada

3. **Sync em Nuvem**
   - Dropbox/Drive integration
   - Sincronização bidirecional

4. **Desktop App**
   - Electron/PyQt5
   - Standalone executable

5. **API REST**
   - FastAPI
   - Integração com outros sistemas

---

**Última atualização**: 2026-04-03
