# Build Windows

## Entrada do aplicativo

O arquivo principal é `main.py`.

## Build limpo

No Windows, dentro da pasta `prontuario_por_voz`, execute:

```powershell
.\build_windows.bat
```

O executável será gerado em:

```text
dist\ProntuarioPorVoz\ProntuarioPorVoz.exe
```

## Chave da OpenAI

A chave não é embutida no executável.

Depois do build, copie `dist\ProntuarioPorVoz\.env.example` para:

```text
dist\ProntuarioPorVoz\.env
```

E preencha:

```text
OPENAI_API_KEY=sua_chave_aqui
```

Também é possível usar a variável de ambiente `OPENAI_API_KEY` do Windows.

## Observações

- Não distribua `.build_venv`, `.venv`, `build` ou arquivos fonte.
- Para distribuição simples, compacte apenas a pasta `dist\ProntuarioPorVoz`.
- O build é one-folder para abrir mais rápido e reduzir problemas com DLLs do PySide6.
