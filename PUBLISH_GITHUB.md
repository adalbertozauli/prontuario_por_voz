# Publicar no GitHub

Este projeto já está preparado para não versionar arquivos sensíveis ou pesados:

- `.env`
- `.venv/`
- `.build_venv/`
- `dist/`
- `build/`
- `temp/*.wav`
- caches Python

## Opção 1: Git + repositório criado no site

1. Crie um repositório vazio no GitHub, sem README, sem `.gitignore` e sem licença.

2. No PowerShell, dentro da pasta `prontuario_por_voz`, execute:

```powershell
git init -b main
git add .
git status --short
git commit -m "Initial Prontuario por Voz app"
git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git
git push -u origin main
```

Antes do commit, confirme que **não** aparecem:

```text
.env
.venv/
.build_venv/
dist/
build/
```

## Opção 2: GitHub CLI

Instale o GitHub CLI:

```powershell
winget install --id GitHub.cli
```

Faça login:

```powershell
gh auth login
```

Publique:

```powershell
git init -b main
git add .
git commit -m "Initial Prontuario por Voz app"
gh repo create prontuario-por-voz --private --source . --remote origin --push
```

Troque `--private` por `--public` se quiser um repositório público.

## Depois de publicar

Para enviar alterações futuras:

```powershell
git status
git add .
git commit -m "Descreva a alteração"
git push
```
