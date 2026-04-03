# 📚 Logos do OLIVETE

## Como adicionar suas logos nesta pasta

### Formato esperado:
- **Logo Principal**: `logo_olivete.png` (500x500px mínimo, recomendado 1000x1000px)
- **Logo Sidebar**: `logo_olivete_sidebar.png` (200x200px)
- **Favicon**: `logo_olivete_icon.ico` (qualquer tamanho, será redimensionado para 32x32)

### Localização no código:
As logos serão automaticamente carregadas em:

```python
# No arquivo app_olivete.py
logo_path = "./assets/logos/logo_olivete.png"
logo_sidebar = "./assets/logos/logo_olivete_sidebar.png"
favicon_path = "./assets/logos/logo_olivete_icon.ico"
```

### Passos para integrar sua logo:

1. **Crie/salve sua logo** como `logo_olivete.png` nesta pasta
2. **Execute a aplicação**:
   ```bash
   streamlit run app_olivete.py
   ```
3. A logo será automaticamente exibida no:
   - **Sidebar** (no topo)
   - **Header** (ao lado do título "OLIVETE")
   - **Tab/Aba do navegador** (favicon)

### Dicas de design:
- Use o fundo **verde profundo (#003322)** ou **areia clara (#F4F1EA)**
- Mantenha proporções quadradas para melhor visualização
- A logo deve ter boa legibilidade em ambos os tamanhos

### Formatos aceitos:
- ✅ PNG (recomendado - transparência)
- ✅ JPG
- ✅ SVG (será renderizado como imagem)
- ✅ ICO (para favicon)

---

**Pastele suas logos aqui e elas aparecerão automaticamente no OLIVETE!** 📚✨
