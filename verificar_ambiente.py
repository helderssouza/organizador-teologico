"""
TEOliv - Diagnóstico de Ambiente

Este script verifica se o ambiente está configurado corretamente para rodar o TEOliv.
Execute: python verificar_ambiente.py
"""

import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Verifica versão do Python."""
    print("🔍 Verificando versão do Python...")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    if version.major == 3 and version.minor >= 9:
        print("   ✓ OK")
        return True
    else:
        print("   ✗ ERRO: Python 3.9+ requerido")
        return False


def check_package(module_name, package_name=None):
    """Verifica se um pacote está instalado."""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"   ✓ {package_name}")
        return True
    except ImportError:
        print(f"   ✗ {package_name} não instalado")
        return False


def check_packages():
    """Verifica pacotes essenciais."""
    print("\n🔍 Verificando pacotes instalados...")
    required = [
        ("streamlit", "Streamlit"),
        ("pandas", "Pandas"),
        ("openpyxl", "OpenPyXL"),
        ("pyarrow", "PyArrow"),
        ("pillow", "Pillow"),
    ]
    
    all_good = True
    for module, name in required:
        if not check_package(module, name):
            all_good = False
    
    return all_good


def check_files():
    """Verifica arquivos essenciais."""
    print("\n🔍 Verificando arquivos essenciais...")
    root = Path(__file__).resolve().parent
    required_files = [
        "app.py",
        "app_config.py",
        "streamlit_app.py",
        "organizador_teologico.py",
        "deduplicar_teologia.py",
        "gerar_catalogo_xlsx.py",
        ".streamlit/config.toml",
    ]
    
    all_good = True
    for file in required_files:
        path = root / file
        if path.exists():
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file} não encontrado")
            all_good = False
    
    return all_good


def check_port():
    """Verifica se a porta 8501 está disponível."""
    import socket
    
    print("\n🔍 Verificando porta 8501...")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            result = sock.connect_ex(('127.0.0.1', 8501))
            if result == 0:
                print("   ⚠ Porta 8501 está em uso (outra instância rodando)")
                return False
            else:
                print("   ✓ Porta 8501 disponível")
                return True
    except Exception as e:
        print(f"   ✗ Erro ao verificar porta: {e}")
        return False


def check_venv():
    """Verifica se há um ambiente virtual."""
    print("\n🔍 Verificando ambiente virtual...")
    venv_path = Path(__file__).resolve().parent / ".venv"
    if venv_path.exists():
        print("   ✓ Ambiente virtual encontrado (.venv)")
        return True
    else:
        print("   ⚠ Ambiente virtual não encontrado")
        print("   Crie um com: python -m venv .venv")
        return False


def main():
    """Executa todos os diagnósticos."""
    print("=" * 60)
    print("📊 TEOliv - Diagnóstico de Ambiente")
    print("=" * 60)
    
    results = []
    
    results.append(("Python Version", check_python_version()))
    results.append(("Arquivos Essenciais", check_files()))
    results.append(("Pacotes Instalados", check_packages()))
    results.append(("Ambiente Virtual", check_venv()))
    results.append(("Porta 8501", check_port()))
    
    print("\n" + "=" * 60)
    print("📋 Resumo")
    print("=" * 60)
    
    for name, status in results:
        symbol = "✓" if status else "✗"
        print(f"{symbol} {name}")
    
    all_ok = all(status for _, status in results)
    
    print("\n" + "=" * 60)
    if all_ok:
        print("✓ Tudo OK! Você pode rodar: streamlit run app.py")
    else:
        print("✗ Há problemas. Corrija-os acima.")
        print("\nDicas:")
        print("  1. Instale pacotes: pip install -r requirements.txt")
        print("  2. Verifique se Python 3.9+ está instalado")
        print("  3. Feche outras instâncias do TEOliv")
    print("=" * 60)
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
