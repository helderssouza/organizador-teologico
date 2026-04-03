# ⚡ OLIVETE - GUIA RÁPIDO (Quick Reference)

## 🚀 COMEÇAR AGORA (2 segundos)

```bash
# Clique em:
c:\organizador_teologico\run_olivete.bat

# Ou no terminal:
cd c:\organizador_teologico
streamlit run app_olivete.py
```

Pronto! Browser abre automaticamente com a interface OLIVETE.

---

## 📋 4 Abas Principais

### 1️⃣ Classificação Automática

**Para quê:** Organizar seus PDFs em pastas
**Como:**
1. Clique em 📂 "Pasta com livros" → escolha a pasta
2. Clique em 🎯 "Destino" → escolha onde guardar
3. Selecione modo: 🔍 **Teste** (ver antes) ou ⚡ **Executar**
4. Clique em ▶️ "Classificar"

**Resultado:** Livros organizados em pastas por tema/autor

---

### 2️⃣ Detecção de Duplicados

**Para quê:** Encontrar e remover cópias duplicadas
**Como:**
1. Clique em 📂 "Pasta raiz" → escolha onde estão os livros
2. Selecione modo:
   - 🔍 **Teste** = só mostra duplicados
   - 📦 **Mover** = copia para pasta `99_DUP`
   - 💀 **Deletar** = apaga (cuidado!)
3. Clique em ▶️ "Detectar"

**Resultado:** Relatório de duplicados removidos

---

### 3️⃣ Exportar para Excel

**Para quê:** Criar catálogo em .xlsx
**Como:**
1. Clique em 📂 "Pasta raiz" → escolha a biblioteca
2. Clique em ▶️ "Gerar Excel"
3. Arquivo `.xlsx` é criado automaticamente

**Resultado:** `catalogo_xxx.xlsx` com todos os livros listados

---

### 4️⃣ ℹ️ Sobre OLIVETE

**Info:** Versão, cores, créditos

---

## 🎨 Paleta de Cores

```
Verde Profundo    #003322    (backgrounds, títulos)
Areia Clara       #F4F1EA    (fundo principal)
Ouro Suave        #C4A76D    (botões, destaques)
Grafite           #333333    (texto secundário)
```

---

## 📁 Estrutura de Pastas

```
c:\organizador_teologico\
├── app_olivete.py              ← App premium (USAR ESTE!)
├── app_clean.py                ← App simples (alternativa)
├── run_olivete.bat             ← Duplo clique para rodar
├── organizador_teologico.py    ← Lógica de classificação
├── deduplicar_teologia.py      ← Lógica de duplicados
├── gerar_catalogo_xlsx.py      ← Lógica de Excel
├── app_config.py               ← Configurações
├── OLIVETE_PRONTO.md           ← Este arquivo (setup)
├── IMPLEMENTACAO_DESIGN_PREMIUM.md ← Design detalhado
├── TROUBLESHOOTING_OLIVETE.md  ← Erros e soluções
├── assets/
│   └── logos/
│       └── logo_olivete.png    ← Sua logo (opcional)
└── .venv/                      ← Ambiente Python
```

---

## 🎯 Atalhos Úteis

| Ação | Comando |
|------|---------|
| Rodar app | `run_olivete.bat` |
| Terminal | `streamlit run app_olivete.py` |
| Parar app | `Ctrl+C` no terminal |
| Limpar cache | `streamlit cache clear` |
| Matar Python | `taskkill /F /IM python.exe /T` |
| Porta diferente | `streamlit run app_olivete.py --server.port 9999` |

---

## 🔑 Botões Principais

### Na Interface

| Botão | O que faz | Resultado |
|-------|-----------|-----------|
| 📂 Pasta | Abre diálogo de seleção | PowerShell folder picker |
| ▶️ Classificar | Inicia classificação | Organiza livros em pastas |
| ▶️ Detectar | Inicia busca de duplicados | Remove/move cópias |
| ▶️ Gerar Excel | Cria catálogo | Salva .xlsx |
| 🔍 Teste | Modo seco (não muda nada) | Prévia do que vai acontecer |
| ⚡ Executar | Modo real (muda arquivos) | Realmente executa a ação |

---

## ⚙️ Configurações Rápidas

### Mudar cor do app
Abra `app_olivete.py`, procure por:
```python
COLORS = {
    "green_dark": "#003322",      # ← Mude aqui
    "sand": "#F4F1EA",            # ← Ou aqui
    "gold": "#C4A76D",            # ← Ou aqui
}
```

### Adicionar logo
1. Salve sua imagem como: `assets/logos/logo_olivete.png`
2. Reinicie o app
3. Pronto! Logo aparece no header

### Mudar nome do app
Abra `app_config.py`:
```python
APP_NAME = "OLIVETE"              # Mude para seu nome
APP_TAGLINE = "..."               # Mude a descrição
```

---

## 📊 Status Rápido

- ✅ Design: Premium + pronto
- ✅ Função 1 (Classificar): Funcionando
- ✅ Função 2 (Duplicados): Funcionando  
- ✅ Função 3 (Excel): Funcionando
- ✅ Interface: Responsiva + bonita
- ✅ Documentação: Completa

---

## 🆘 Problemas Mais Comuns

| Problema | Solução |
|----------|---------|
| App não abre | Verifique `.venv\Scripts\streamlit.exe` |
| Porta ocupada | Use `--server.port 9999` |
| Logo não aparece | Coloque em `assets/logos/logo_olivete.png` |
| Pasta dialog não aparece | Use input manual (tipo direto no campo) |
| Módulos não encontrados | Execute `pip install -r requirements.txt` |

Veja **TROUBLESHOOTING_OLIVETE.md** para mais detalhes.

---

## 💡 Workflow Recomendado

1. **Teste primeiro:**
   - Use modo 🔍 **Teste** em todas as operações
   - Veja os logs no terminal
   - Valide o resultado

2. **Depois execute:**
   - Modo ⚡ **Executar** quando confiante
   - Comece com poucos arquivos
   - Tenha backup!

3. **Revise o resultado:**
   - Verifique se os arquivos foram organizados
   - Confirme que duplicados foram removidos
   - Abra o Excel gerado

4. **Faça ajustes:**
   - Mude a logo (opcional)
   - Customize as cores (opcional)
   - Compartilhe com GitHub (opcional)

---

## 📈 Próximos Passos (Opcional)

- [ ] Adicione sua logo em `assets/logos/`
- [ ] Customize as cores em `COLORS = {...}`
- [ ] Teste com seus verdadeiros PDFs
- [ ] Suba para GitHub (`git push`)
- [ ] Compartilhe com a comunidade

---

## 🎬 Screenshots Esperados

### Header (topo)
```
┌─────────────────────────────────────┐
│  📚 OLIVETE    [data/hora]          │
│  Organizador de Biblioteca Teológica│
└─────────────────────────────────────┘
```

### Sidebar (esquerda)
```
┌──────────────┐
│ 📚 OLIVETE   │
├──────────────┤
│ 🏠 Início    │
│ 📂 Pasta     │
│ 🔄 Processar │
│ 📊 Relatório │
│ ℹ️ Sobre     │
├──────────────┤
│ 💡 Como usar │
│ 🌐 GitHub    │
└──────────────┘
```

### Abas (meio)
```
[Classificação] [Duplicados] [Excel] [Sobre]
```

### Cards (status)
```
┌──────────────┬──────────────┬──────────────┐
│ 📚 1,247     │ 📑 35 Cats   │ 🔄 24 Dup    │
│ Livros Total │ Categorias   │ Encontrados  │
└──────────────┴──────────────┴──────────────┘
```

---

## ✨ Easter Eggs

1. Mudou a cor? O app inteiro muda automaticamente
2. Adicionou logo? Ela aparece em 3 lugares
3. Modo teste não muda nada (seguro!)
4. Sidebar scrollável (muito conteúdo)
5. Cards responsivos (mobile-friendly)

---

## 📞 Ajuda Rápida

**Tudo funcionando?**
→ Clique em `run_olivete.bat` e comece a organizar!

**Algo não funciona?**
→ Veja `TROUBLESHOOTING_OLIVETE.md`

**Quer customizar?**
→ Veja `IMPLEMENTACAO_DESIGN_PREMIUM.md`

**Quer subir no GitHub?**
→ Veja `OLIVETE_PRONTO.md` seção "Próximos Passos"

---

**Esse é o seu OLIVETE. Use, customize, compartilhe. O code tá seu!** 🚀📚

Última atualização: 2024
Versão: 2.0 - Premium Edition
Status: ✅ Pronto para usar
