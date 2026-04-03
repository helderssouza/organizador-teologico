# Guia de Instalação - OLIVETE

Complete este guia para instalar e executar o OLIVETE em sua máquina.

## Pré-requisitos

- **Python 3.11+** (recomendado 3.13+)
- **Git** (para clonar o repositório)
- **Acesso a um terminal** (PowerShell, CMD ou equivalente)

## Verificar Python instalado

Abra um terminal e execute:

```bash
python --version
```

Se receber um erro, [instale Python](https://www.python.org/downloads/).

---

## Passo 1: Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/organizador-teologico.git
cd organizador-teologico
```

**Substitua `seu-usuario`** pelo seu usuário do GitHub.

---

## Passo 2: Criar Ambiente Virtual

Um ambiente virtual isola as dependências do projeto.

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Windows (CMD)

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

### Linux/Mac

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Seu terminal deve mostrar `(.venv)` no início da linha.**

---

## Passo 3: Instalar Dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Esta operação pode levar 1-2 minutos na primeira execução.

---

## Passo 4: Executar a Aplicação

```bash
streamlit run app_olivete.py --server.port 8501
```

A aplicação abrirá automaticamente em seu navegador no endereço:

```
http://127.0.0.1:8501
```

---

## Windows: Executar com Arquivo em Lote

Se preferir, execute diretamente:

```bash
.\run.bat
```

Este arquivo ativa o ambiente virtual e inicia a aplicação.

---

## Resolução de Problemas

### Erro: `python: command not found`

Python não está no PATH. Reinstale e marque a opção **"Add Python to PATH"**.

### Erro: `No module named 'streamlit'`

Verifique se o ambiente virtual está ativado (`.venv` deve aparecer em seu terminal).

Execute novamente:

```bash
pip install -r requirements.txt
```

### Porta 8501 já em uso

Execute em uma porta diferente:

```bash
streamlit run app_olivete.py --server.port 8502
```

### No Windows: PowerShell não permite executar scripts

Execute:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Próximas Etapas

1. Acesse [http://127.0.0.1:8501](http://127.0.0.1:8501)
2. Leia o [GUIA_RAPIDO_OLIVETE.md](GUIA_RAPIDO_OLIVETE.md) para aprender a usar
3. Organize sua biblioteca de livros teológicos!

---

## Variáveis de Ambiente (Opcional)

Para usar uma pasta diferente da padrão, configure:

```bash
# Windows
set OLIVETE_LIBRARY_ROOT=C:\minha-biblioteca

# Linux/Mac
export OLIVETE_LIBRARY_ROOT=/home/usuario/minha-biblioteca
```

---

## Perguntas Frequentes

**P: Posso usar em Linux ou Mac?**  
R: Sim! O código é multiplataforma. Apenas ajuste os comandos de ativação do venv.

**P: É seguro usar em produção?**  
R: Sim, o código processa localmente. Com Streamlit Cloud, funciona em sandbox.

**P: Posso modificar o código?**  
R: Sim! O projeto está sob licença MIT. Confira [LICENSE](LICENSE).

