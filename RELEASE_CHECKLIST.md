# TEOliv Release Checklist

## Before publishing

- Review `README.md`
- Review `LICENSE`
- Confirm `.gitignore` is excluding `Teologia/`
- Confirm no personal files were added by mistake
- Confirm the app opens locally with `streamlit run app.py`

## GitHub repository setup

- Repository name: `teoliv`
- Visibility: public
- Description: `Local app for organizing theological libraries, managing duplicates, and generating searchable Excel catalogs.`
- Topics:
  - `theology`
  - `library`
  - `organizer`
  - `streamlit`
  - `python`
  - `catalog`
  - `excel`
  - `books`

## First publish steps

- Create the repository on GitHub
- Add remote origin
- Push branch `main`

## Suggested commands

```bash
git remote add origin https://github.com/YOUR-USER/teoliv.git
git push -u origin main
```

## Optional next steps

- Add screenshots of the interface to the README
- Create a first GitHub Release
- Package the app as `.exe`
- Add a sample demo dataset for testing
