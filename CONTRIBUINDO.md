# Contribuindo para OLIVETE

Obrigado por considerar contribuir! Este documento explica como ajudar.

## 🐛 Reportar Bugs

Abra uma [Issue](https://github.com/seu-usuario/organizador-teologico/issues) com:

- Descrição clara do problema
- Passos para reproduzir
- Resultado esperado vs. obtido
- Seu ambiente (OS, Python, versão)

**Exemplo:**
```
Título: Erro ao processar PDF grande

Descrição:
Ao tentar organizar um PDF de 500MB, a aplicação travou.

Passos:
1. Upload de arquivo > 300MB
2. Clique em "Organizar"
3. Aguarde...

Erro: MemoryError na linha 123 de app_olivete.py
```

---

## 🎨 Sugerir Melhorias

Abra uma [Discussion](https://github.com/seu-usuario/organizador-teologico/discussions):

- Descreva a melhoria desejada
- Explique o benefício
- Sugira implementação (opcional)

---

## 📝 Pull Requests

### Setup Inicial

```bash
# Fork no GitHub
git clone https://github.com/seu-usuario/organizador-teologico.git
cd organizador-teologico

# Crie uma branch
git checkout -b feature/minha-feature
```

### Código

**Padrões:**
- Python 3.11+
- PEP 8 (style guide)
- Docstrings em português
- Nomes em português (variáveis, funções)

**Exemplo:**
```python
def organizar_biblioteca(caminho_pasta: str, modo_seco: bool = True) -> dict:
    """
    Organiza uma biblioteca de livros teológicos.
    
    Args:
        caminho_pasta: Caminho raiz da biblioteca
        modo_seco: Se True, não altera arquivos
        
    Returns:
        Dicionário com estatísticas da operação
    """
    # Sua implementação aqui
    pass
```

### Testes

Adicione testes para novas features:

```bash
pytest tests/
```

### Commits

Use mensagens claras:

```bash
git commit -m "Adiciona detecção de duplicatas por hash"
git commit -m "Corrige erro ao processar EPUB"
git commit -m "Documenta API do organizador"
```

### Push e PR

```bash
git push origin feature/minha-feature
```

Abra um PR no GitHub com:
- Título descritivo
- Descrição do que mudou
- Link para Issue relacionada (se houver)

---

## 📋 Checklist para PR

- [ ] Código segue PEP 8
- [ ] Docstrings atualizadas
- [ ] Testes inclusos e passando
- [ ] README atualizado (se necessário)
- [ ] Sem arquivos desnecessários commitados

---

## 🏗️ Estrutura de Pastas

```
organizador-teologico/
├── app_olivete.py                 # Aplicação principal
├── organizador_teologia.py        # Engine de organização
├── deduplicar_teologia.py         # Lógica de duplicatas
├── gerar_catalogo_xlsx.py         # Geração Excel
├── app_config.py                  # Configurações
│
├── tests/                         # Testes automatizados
│   ├── test_organizador.py
│   ├── test_deduplicador.py
│   └── test_catalogo.py
│
├── docs/                          # Documentação
│   ├── API.md
│   ├── ARQUITETURA.md
│   └── ...
│
└── assets/                        # Recursos (logos, etc)
    └── logos/
```

---

## 📦 Dependências

Ao adicionar dependências:

1. Atualize `requirements.txt` e `pyproject.toml`
2. Documente por que foi adicionada
3. Verifique a licença (compatível com MIT)

**Exemplo:**
```bash
pip install nova-dependencia
pip freeze | grep nova-dependencia >> requirements.txt
```

---

## 💻 Desenvolvimento Local

```bash
# Ativar venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Instalar modo desenvolvimento
pip install -e ".[dev]"

# Executar com debug
streamlit run app_olivete.py --logger.level=debug

# Rodar testes
pytest -v
```

---

## 🎯 Áreas Abertas para Contribuição

- [ ] Suporte a novos formatos de arquivo
- [ ] Melhorias de performance para bibliotecas grandes
- [ ] Tradução para outros idiomas
- [ ] Interface de desktop (Electron/PyQt)
- [ ] Testes automatizados mais completos
- [ ] Documentação em vídeo

---

## ❓ Dúvidas?

- Abra uma [Discussion](https://github.com/seu-usuario/organizador-teologico/discussions)
- Envie email: seu-email@exemplo.com

---

**Obrigado por melhorar OLIVETE!** 🙏
