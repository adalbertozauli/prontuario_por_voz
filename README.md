# Prontuário por Voz

Aplicativo desktop simples para Windows, feito em Python e PySide6, para gravar áudio de consulta ou ditado médico, transcrever o conteúdo e organizar o texto em uma evolução clínica objetiva para prontuário eletrônico.

Este aplicativo é uma ferramenta de documentação. O médico deve revisar todo texto antes de copiar para o prontuário.

## Sobre

Este aplicativo foi criado por um médico de PSF para uso próprio na rotina da atenção primária.

Não foi feito por uma empresa de software nem por um programador profissional. Foi desenvolvido com ajuda de IA, em estilo "vibecoding", a partir de uma necessidade bem prática: diminuir o tempo gasto digitando evoluções e organizar melhor os textos do prontuário.

O app não toma decisões clínicas, não substitui o médico e não é um dispositivo médico validado. Todo texto gerado deve ser revisado antes de ser copiado para o prontuário.

## O que o app faz

- Grava áudio pelo microfone.
- Salva a gravação temporariamente em `.wav`.
- Envia o áudio para transcrição pela OpenAI API.
- Exibe a transcrição bruta para revisão e edição.
- Gera uma evolução médica técnica a partir da transcrição.
- Permite copiar o texto final para colar no prontuário.
- Permite limpar os campos e iniciar outro atendimento.

## Regras clínicas

O app foi orientado para:

- Não inventar informações ausentes.
- Não criar exame físico se não foi ditado.
- Não criar sinais vitais se não foram informados.
- Não afirmar negativas que não foram mencionadas.
- Não transformar hipótese em diagnóstico fechado.
- Não sugerir condutas não ditadas pelo médico.
- Registrar trecho confuso como `[trecho não compreendido]`.
- Manter fidelidade ao conteúdo original.

## Estrutura

```text
prontuario_por_voz/
├── main.py
├── requirements.txt
├── .env.example
├── ui/
│   ├── main_window.py
│   └── styles.py
├── services/
│   ├── audio_recorder.py
│   ├── transcription_service.py
│   ├── clinical_rewriter.py
│   └── clipboard_service.py
├── utils/
│   ├── file_utils.py
│   └── validators.py
├── temp/
└── README.md
```

## Instalação

Entre na pasta do projeto:

```powershell
cd prontuario_por_voz
```

Crie um ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação, use os comandos com o Python do ambiente virtual diretamente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Instale as dependências:

```powershell
pip install -r requirements.txt
```

Crie o arquivo `.env` a partir do exemplo:

```powershell
copy .env.example .env
```

Abra o arquivo `.env` e informe sua chave:

```text
OPENAI_API_KEY=sua_chave_aqui
OPENAI_TRANSCRIPTION_MODEL=whisper-1
OPENAI_REWRITE_MODEL=gpt-4o-mini
```

## Execução

Com o ambiente virtual ativado:

```powershell
python main.py
```

Ou, no Windows, dê dois cliques em `iniciar_app.bat`.

## Uso

1. Clique em **Iniciar gravação**.
2. Dite ou grave a consulta.
3. Clique em **Parar gravação**.
4. Revise a transcrição bruta.
5. Clique em **Gerar evolução médica**.
6. Revise a evolução final.
7. Clique em **Copiar para prontuário**.
8. Cole o texto no prontuário eletrônico.

## Observações

- O app não possui login, banco de dados ou integração com prontuário eletrônico.
- O áudio é salvo temporariamente na pasta `temp`.
- Ao limpar a tela ou fechar o app, o arquivo temporário da gravação atual é removido.
- É necessário ter microfone funcionando e permissão de uso no Windows.
- É necessário ter internet para transcrever e gerar a evolução.
