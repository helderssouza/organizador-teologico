# 📚 TEOliv - Guia de Uso e Troubleshooting

## Visão Geral
TEOliv é um organizador inteligente de bibliotecas teológicas que:
- ✓ Classifica livros automaticamente
- ✓ Identifica e separa duplicados
- ✓ Gera catálogos em Excel
- ✓ Funciona em modo local ou web

---

## 🚀 Como Executar

### Opção 1: Usando o Executável (Recomendado)
Se você tem um `.exe` do TEOliv:
1. Duplo clique em `TEOliv.exe` ou `installador_teoliv.exe`
2. Aguarde abrir o navegador automaticamente
3. Pronto! O aplicativo está rodando

### Opção 2: Rodando Diretamente (Desenvolvimento)
```bash
# No prompt de comando do Windows:
cd C:\organizador_teologico
run_app.bat
```

### Opção 3: Linha de Comando
```bash
cd C:\organizador_teologico
streamlit run app.py
```

---

## ⚠️ Problemas Comuns e Soluções

### ❌ "Hum... Não consigo chegar a esta página" (ERR_CONNECTION_REFUSED)

**Causa:** O servidor Streamlit não está iniciando corretamente.

**Soluções:**

1. **Verifique se outra instância está rodando:**
   - Abra o Gerenciador de Tarefas (Ctrl+Shift+Esc)
   - Procure por `python.exe`, `streamlit`, ou `TEOliv.exe`
   - Se encontrar, clique direito > Encerrar tarefa
   - Tente novamente

2. **Verifique se a porta 8501 está disponível:**
   - Abra Prompt de Comando e execute:
   ```bash
   netstat -ano | findstr 8501
   ```
   - Se retornar algo, outra aplicação está usando a porta

3. **Tente uma porta diferente:**
   ```bash
   streamlit run app.py --server.port 8502
   ```

4. **Verifique os arquivos necessários:**
   - Confirme que estes arquivos existem:
     - ✓ `app.py`
     - ✓ `app_config.py`
     - ✓ `streamlit_app.py`
     - ✓ `organizador_teologico.py`
     - ✓ `deduplicar_teologia.py`
     - ✓ `gerar_catalogo_xlsx.py`
     - ✓ `.streamlit/config.toml`

5. **Reinstale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

### ❌ "ModuleNotFoundError: No module named 'streamlit'"

**Solução:** Instale as dependências
```bash
cd C:\organizador_teologico
pip install -r requirements.txt
```

### ❌ O aplicativo inicia mas não abre o navegador

**Solução:** Abra manualmente no navegador:
- Vá para: `http://localhost:8501`

### ❌ Página em branco ou erros de JavaScript

**Solução 1:** Faça refresh da página (F5 ou Ctrl+R)

**Solução 2:** Limpe o cache do navegador:
- Chrome: Ctrl+Shift+Del
- Firefox: Ctrl+Shift+Del
- Edge: Ctrl+Shift+Del

**Solução 3:** Tente outro navegador (Chrome, Firefox, Edge)

### ❌ Erro ao processar arquivos ZIP

**Causa:** Arquivo muito grande ou caminho com caracteres especiais

**Soluções:**
- Verifique o tamanho (máximo 200MB)
- Renomeie pastas/arquivos para ASCII (sem acentos)
- Tente um ZIP menor primeiro

### ❌ "Permission denied" ou erro de acesso aos arquivos

**Causa:** Permissões insuficientes na pasta

**Solução:**
1. Clique direito na pasta `.../Teologia`
2. Propriedades > Segurança > Editar
3. Selecione seu usuário e marque "Controle Total"
4. Aplicar > OK

---

## 📋 Requisitos Mínimos

- **Windows:** 7 SP1 ou posterior
- **Python:** 3.9+ (se rodar de source)
- **RAM:** 2GB
- **Espaço disco:** 500MB
- **Navegador:** Chrome, Firefox, Edge (qualquer versão recente)

---

## 🔧 Configuração Avançada

### Alterar porta padrão
Edite `.streamlit/config.toml`:
```toml
[server]
port = 8502
```

### Aumentar limite de upload
Edite `.streamlit/config.toml`:
```toml
[server]
maxUploadSize = 500  # Em MB
```

### Habilitar mais logs
Edite `.streamlit/config.toml`:
```toml
[logger]
level = "debug"
```

---

## 📊 Fluxo de Funcionamento

```
1. INICIA
   ↓
2. ORGANIZAR (Classifica livros por categoria teológica)
   ↓
3. DEDUPLICAR (Encontra e separa duplicados)
   ↓
4. CATALOGAR (Gera Excel com filtros)
   ↓
5. RESULTADO (Downloads disponíveis)
```

### Modo Local vs Web
- **Local:** Trabalha com pastas do seu PC (C:\...\Teologia)
- **Web:** Upload de ZIP, processa, retorna ZIP

---

## 💾 Backup Importante

Antes de processar uma biblioteca grande:
```bash
# Faça uma cópia de segurança
xcopy "C:\seu\caminho\Teologia" "C:\Backup_Teologia" /E
```

---

## 🐛 Se Nada Funcionar

1. **Colete as informações:**
   - Screenshot do erro exacto
   - Saída do terminal/console
   - Lista de arquivos na pasta onde roda

2. **Rode em modo verboso:**
   ```bash
   streamlit run app.py --logger.level=debug
   ```

3. **Reinicie tudo:**
   - Feche o navegador
   - Encerre Python/Streamlit
   - Reinicie o PC
   - Tente novamente

4. **Verifique atualizações:**
   ```bash
   pip install --upgrade streamlit
   ```

---

## ✅ Verificação Rápida

Para garantir que tudo está configurado corretamente:

```bash
# 1. Verifique Python
python --version

# 2. Verifique Streamlit
streamlit --version

# 3. Verifique os módulos
python -c "import streamlit, pandas, openpyxl; print('✓ Todos os módulos OK')"

# 4. Teste iniciando a app
streamlit run app.py
```

---

## 📧 Log de Versão

- **v1.0**: Lançamento inicial com Python/Streamlit

---

Última atualização: Abril 2026
