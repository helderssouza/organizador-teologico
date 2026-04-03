# 📚 OLIVETE - Organizador Teológico

Uma solução profissional para gerenciar bibliotecas de livros eletrônicos com inteligência, elegância e eficiência.

![Status](https://img.shields.io/badge/status-estável-brightgreen)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![Licença](https://img.shields.io/badge/licença-MIT-green)

---

## 🎯 O Que É

**OLIVETE** é uma aplicação Web (Streamlit) que ajuda pastores, seminaristas, professores, estudantes e colecionadores a:

- ✅ Organizar livros eletrônicos em estruturas temáticas
- ✅ Renomear arquivos de forma consistente
- ✅ Detectar duplicatas com segurança
- ✅ Gerar catálogos buscáveis em Excel
- ✅ Processar grandes coleções automaticamente
- ✅ Trabalhar localmente ou via upload de arquivos

Projetado para **pastores, seminaristas, professores, estudantes e colecionadores** que precisam processar grandes coleções de livros com consistência e segurança.

---

## 🚀 Início Rápido

### Requisitos
- Python 3.11 ou superior
- Git (para clonar)

### Instalação em 3 passos

```bash
# 1. Clonar repositório
git clone https://github.com/seu-usuario/organizador-teologico.git
cd organizador-teologico

# 2. Criar ambiente virtual
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# ou: source .venv/bin/activate  # Linux/Mac

# 3. Instalar e executar
pip install -r requirements.txt
streamlit run app_olivete.py
```

Acesse: **http://127.0.0.1:8501**

Para instruções detalhadas, veja [INSTALACAO.md](INSTALACAO.md).

---

## 📖 Funcionalidades Principais

### 1. **Organizador de Biblioteca**
- Classifica livros em áreas teológicas (Antigo Testamento, Novo Testamento, Teologia Sistemática, etc.)
- Suporta múltiplos formatos: PDF, EPUB, MOBI, DOC, DOCX, TXT, RTF
- Cria estrutura de pastas automaticamente
- Modo "seco" (dry-run) para preview antes de aplicar
- Trata títulos em inglês separadamente

**Exemplo de saída:**
```
Biblioteca/
├── 01-Antigo-Testamento/
│   ├── 01-Pentateuco/
│   │   └── Gênesis - John MacArthur.pdf
│   └── 02-Livros-Históricos/
├── 02-Novo-Testamento/
│   ├── 01-Evangelhos/
│   └── 02-Atos-e-Cartas/
└── 03-Teologia-Sistematica/
```

### 2. **Detector de Duplicados**
- Encontra duplicatas exatas (por hash binário)
- Identifica mesmo livro em extensões diferentes
- Move duplicatas para `99_DUPLICADOS` (sem deletar!)
- Gera relatório CSV detalhado
- Mantém formato preferido por padrão

### 3. **Gerador de Catálogo Excel**
- Cria `.xlsx` pesquisável
- Filtros automáticos
- Abas por área, subpasta e idioma
- Busca normalizada
- Quarentena para review de duplicatas

### 4. **Status da Biblioteca**
- Conta dinâmica de livros
- Categorias detectadas
- Duplicatas identificadas

---

## 🎨 Interface

A aplicação oferece uma interface profissional com:

- **Logo personalizado** (Olive verde)
- **Cores OLIVETE**: Verde Profundo, Areia Clara, Ouro Suave
- **Modo local**: processa pasta direta
- **Modo Web**: upload de ZIP (nuvem)
- **Abas**: Organizador, Duplicados, Catálogo Excel, Status

---

## 💻 Modos de Uso

### Modo Local
Processa uma pasta da sua máquina.
- **Ideal para**: Manutenção completa, limpeza de duplicatas, geração de catálogos
- **Vantagem**: Controle total, processamento rápido

### Modo Web (ZIP)
Upload de arquivo comprimido.
- **Ideal para**: Uso remoto, compartilhar ferramenta, acesso em cloud
- **Vantagem**: Sem acesso direto ao servidor, portável

---

## 📁 Estrutura do Projeto

```
organizador-teologico/
├── app_olivete.py              # Interface principal (Streamlit)
├── organizador_teologico.py    # Engine de organização
├── deduplicar_teologia.py      # Engine de duplicatas
├── gerar_catalogo_xlsx.py      # Gerador de Excel
├── app_config.py               # Configurações
├── requirements.txt            # Dependências Python
├── INSTALACAO.md               # Guia de instalação
├── GUIA_RAPIDO_OLIVETE.md      # Guia do usuário
├── pyproject.toml              # Metadados do projeto
├── LICENSE                     # MIT License
│
└── assets/
    ├── logos/
    │   └── logo_olivete.png    # Logo da aplicação
    └── ...
```

---

## 🔧 Configuração

### Variáveis de Ambiente

```bash
# Pasta padrão da biblioteca
export OLIVETE_LIBRARY_ROOT=C:\meus-livros

# Modo debug
export STREAMLIT_LOGGER_LEVEL=debug
```

### Arquivo de Configuração

Edite `app_config.py` para:
- Extensões suportadas
- Estrutura de categorias
- Textos personalizados

---

## 📋 Requisitos de Dependências

```
streamlit==1.44.1       # Framework web
openpyxl==3.1.5        # Geração Excel
et-xmlfile==2.0.0      # Suporte XML
```

Instale todas com:
```bash
pip install -r requirements.txt
```

---

## 🐛 Resolução de Problemas

| Problema | Solução |
|----------|---------|
| `No module named streamlit` | Ative venv: `.venv\Scripts\activate` |
| Porta 8501 em uso | Use `--server.port 8502` |
| Permissão negada (Linux) | Execute: `chmod +x run.bat` ou use `./run.sh` |
| Arquivo grande congela | Use modo Web (ZIP) para upload |

Veja [INSTALACAO.md](INSTALACAO.md) para mais opções.

---

## 📚 Documentação

- **[INSTALACAO.md](INSTALACAO.md)** - Passo a passo de instalação
- **[GUIA_RAPIDO_OLIVETE.md](GUIA_RAPIDO_OLIVETE.md)** - Como usar a aplicação
- **[TROUBLESHOOTING_OLIVETE.md](TROUBLESHOOTING_OLIVETE.md)** - Solução de erros
- **[GUIA_USO.md](GUIA_USO.md)** - Referência completa

---

## 🚀 Deploy na Nuvem

### Streamlit Community Cloud

1. Faça fork deste repositório no GitHub
2. Acesse https://share.streamlit.io
3. Autentique com GitHub
4. Deploy → selecione este repositório

Sua aplicação estará acessível online!

---

## 📝 Licença

Este projeto está sob a licença **MIT** - veja [LICENSE](LICENSE) para detalhes.

Você é livre para:
- ✅ Usar comercialmente
- ✅ Modificar o código
- ✅ Distribuir cópias
- ✅ Usar em projetos privados

---

## 🤝 Contribuições

Encontrou um bug? Quer adicionar uma feature?

1. Faça um **fork** deste repositório
2. Crie uma branch: `git checkout -b minha-feature`
3. Commits: `git commit -m 'Adicione minha feature'`
4. Push: `git push origin minha-feature`
5. Abra um **Pull Request**

---

## 💬 Suporte

- 📧 Abra uma [Issue](https://github.com/seu-usuario/organizador-teologico/issues)
- 💡 Proponha features em [Discussions](https://github.com/seu-usuario/organizador-teologico/discussions)

---

## 🌟 Créditos

Desenvolvido com ❤️ para a comunidade teológica.

inspirado na necessidade de organizar e compartilhar conhecimento teológico de forma eficiente.

---

## 📊 Status do Projeto

- ✅ Funcional e estável
- ✅ Testado em múltiplas plataformas
- ✅ Pronto para uso
- 🚀 Melhorias contínuas

---

**OLIVETE** - Organizando conhecimento teológico, uma biblioteca por vez. 📚✨
