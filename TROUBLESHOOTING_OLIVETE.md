# 🆘 OLIVETE - TROUBLESHOOTING & PERGUNTAS

## ✅ Se TUDO funcionou...

Parabéns! 🎉 Seu OLIVETE está pronto!

1. Clique em `run_olivete.bat` (duplo clique)
2. Veja a interface premium
3. Teste as 3 funções (Classificação, Duplicados, Excel)
4. (Opcional) Adicione sua logo em `assets/logos/logo_olivete.png`

---

## ❌ Se não funcionou...

### Erro 1: "ModuleNotFoundError: No module named 'streamlit'"

**Causa:** Ambiente virtual não ativado
**Solução:**
```bash
cd c:\organizador_teologico
.venv\Scripts\activate
pip install -r requirements.txt
```

### Erro 2: "Port 8501 already in use"

**Causa:** Outra instância rodando
**Solução:**
```bash
taskkill /F /IM python.exe /T
taskkill /F /IM streamlit.exe /T
```

Ou rode em porta diferente:
```bash
streamlit run app_olivete.py --server.port 8502
```

### Erro 3: "Cannot find organizador_teologico module"

**Causa:** Arquivo não está no mesmo diretório
**Solução:**
1. Verifique se `organizador_teologico.py` está em `c:\organizador_teologico\`
2. Verifique se `deduplicar_teologia.py` está lá
3. Verifique se `gerar_catalogo_xlsx.py` está lá
4. Reinicie a aplicação

### Erro 4: "Logo not loading"

**Causa:** Arquivo não está no lugar certo
**Solução:**
1. Crie a pasta: `c:\organizador_teologico\assets\logos\`
2. Salve sua logo como: `logo_olivete.png`
3. Reinicie a aplicação (ctrl+C no terminal, rode novamente)

### Erro 5: "Folder dialog doesn't appear"

**Causa:** PowerShell problem
**Solução:**
1. Verifique se PowerShell está instalado
2. Teste manualmente:
```bash
powershell -Command "[System.Reflection.Assembly]::LoadWithPartialName('System.windows.forms') | Out-Null; $f=New-Object System.Windows.Forms.FolderBrowserDialog; $f.ShowDialog()"
```
3. Se não funcionar, use path manualmente nos inputs

### Erro 6: "ImportError: cannot import name 'process_files'"

**Causa:** Versão antiga do `organizador_teologico.py`
**Solução:**
1. Verificar se a função `process_files()` existe no arquivo
2. Se não existir, use `app_clean.py` que funciona
3. Ou reescreva a função se necessário

---

## 🎨 Frequently Asked Questions

### P: Por que aparece dois apps? (app_clean.py vs app_olivete.py)

**R:** Ambos funcionam!
- `app_clean.py`: Original, interface simples
- `app_olivete.py`: Novo, interface premium

Use o que preferir. Ambos têm a mesma funcionalidade.

---

### P: Como mudo as cores?

**R:** Em `app_olivete.py`, procure por:

```python
COLORS = {
    "green_dark": "#003322",      # Verde Profundo
    "sand": "#F4F1EA",            # Areia Clara
    "gold": "#C4A76D",            # Ouro Suave
    "graphite": "#333333",        # Grafite
}
```

Mude os valores hex para as cores que quiser.

---

### P: Como adiciono minha logo?

**R:**
1. Crie/exporte sua logo como PNG (transparência recomendada)
2. Resolução: 1000x1000px ideal
3. Salve em: `c:\organizador_teologico\assets\logos\logo_olivete.png`
4. Reinicie a aplicação
5. Logo aparecerá no header e sidebar automaticamente

---

### P: Posso modificar o layout?

**R:** Sim! Aqui estão os pontos-chave:

**Sidebar:**
```python
def render_sidebar():  # ~linha 398
```

**Hero Section:**
```python
def render_hero():  # ~linha 480
```

**Status Cards:**
```python
def render_status_cards():  # ~linha 530
```

**Operações (Abas):**
```python
def organizer_section():  # Classificação
def duplicates_section():  # Duplicados
def catalog_section():  # Excel
```

---

### P: Como adiciono novos botões/funções?

**R:** Edite a seção de operações. Exemplo:

```python
def nova_funcao():
    st.markdown("## 📋 Minha Nova Função")
    st.write("Descrição da função")
    
    if st.button("▶️ Executar", use_container_width=True, type="primary"):
        st.info("Função executada!")

# Na função render_operations():
with tab4:
    nova_funcao()
```

---

### P: O que fazer com a pasta assets/logos/?

**R:**
1. É apenas para suas logos
2. Coloque `logo_olivete.png` lá
3. A aplicação carrega automaticamente
4. Se não encontrar, usa ícone padrão (📚)

---

### P: Por que usar Streamlit?

**R:**
- Rápido de desenvolver
- Interface responsiva
- Deployment fácil
- Custom CSS completo
- Muito usado em ciência dados

---

### P: Posso usar em produção?

**R:** Sim, com cuidados:
1. Use `streamlit run app.py --logger.level=error` (sem debug)
2. Considere usar Streamlit Community Cloud ou Docker
3. Adicione autenticação se necessário
4. Configure HTTPS em produção

---

### P: Como faço backup?

**R:**
```bash
# Zip do projeto inteiro
tar -czf olivete_backup_$(date +%Y%m%d).tar.gz c:\organizador_teologico\
```

Ou no Windows:
```bash
# Selecione toda a pasta organizador_teologico
# Clique direito → Enviar para → Pasta compactada
```

---

### P: Posso distribuir pro GitHub?

**R:** Sim! Instruções rápidas:

```bash
cd c:\organizador_teologico

# Iniciar git
git init
git add .
git commit -m "OLIVETE v2.0 - Premium Theological Library Organizer"

# Adicionar remote
git remote add origin https://github.com/SEU_USUARIO/olivete.git

# Push
git push -u origin main
```

Não esqueça do `.gitignore`:
```.gitignore
.venv/
__pycache__/
*.pyc
.streamlit/secrets.toml
.DS_Store
```

---

## 🔧 Modificações Comuns

### Mudar a porta padrão

Edite `run_olivete.bat`:
```batch
.venv\Scripts\streamlit.exe run app_olivete.py --server.port 9999
```

Ou no terminal:
```bash
streamlit run app_olivete.py --server.port 9999
```

---

### Desabilitar o botão de GitHub/Docs

Em `app_olivete.py`, procure por:
```python
def render_sidebar():
    ...
    st.markdown("### 📞 Suporte")
    # Remova ou comente esses botões
    col1, col2 = st.columns(2)
    ...
```

---

### Adicionar nova aba de operação

No final de `render_operations()`:

```python
tab4, tab5 = st.tabs(["...", "Nova Aba"])

with tab5:
    st.markdown("## 📋 Nova Aba")
    # Seu conteúdo aqui
```

---

## 📞 Suporte Rápido

**Não conseguiu resolver?**

1. Verifique se todos os arquivos estão no lugar:
   - `app_olivete.py` ✓
   - `organizador_teologico.py` ✓
   - `deduplicar_teologia.py` ✓
   - `gerar_catalogo_xlsx.py` ✓
   - `.venv/` ✓

2. Teste a versão simples:
   ```bash
   streamlit run app_clean.py
   ```
   Se funcionar, problema é apenas do design.

3. Limpe o cache:
   ```bash
   streamlit cache clear
   ```

4. Reinicie tudo:
   ```bash
   taskkill /F /IM python.exe /T
   taskkill /F /IM streamlit.exe /T
   streamlit run app_olivete.py
   ```

---

## ✨ Dicas Pro

1. **Use modo teste antes de executar:**
   - 🔍 Teste para ver o que vai acontecer
   - ⚡ Executar só quando tiver certeza

2. **Comece com uma pasta pequena:**
   - Não teste com 10.000 arquivos
   - Comece com 10-20 para validar

3. **Faça backup antes:**
   - Sempre faça uma cópia antes de "Executar"
   - Use modo "Mover para 99_DUP" em vez de "Deletar"

4. **Veja o console:**
   - Terminal mostra erros detalhados
   - Útil para debug

5. **Use GitHub para versão:**
   - Guarde histórico das mudanças
   - Fácil voltar se algo der errado

---

**🎉 Você é um OLIVETE Master agora!**

Qualquer dúvida adicional, consulte:
- OLIVETE_PRONTO.md (guia rápido)
- IMPLEMENTACAO_DESIGN_PREMIUM.md (documentação completa)  
- assets/logos/README.md (logos)

Happy organizing! 📚✨
