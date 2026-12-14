# Mensagem Automática

A small Python CLI for previewing and scheduling a single WhatsApp message. The original script required editing the recipient, text and time in the source. The CLI accepts those values without changing the file and previews the message offline by default.

**Resumo em português:** ferramenta de terminal para simular ou agendar uma mensagem individual. O padrão é apenas simular; o envio real exige `--send` e confirmação.

## Try it without sending

Use Python 3.11 or newer. The preview and tests need no third-party dependencies.

```sh
git clone https://github.com/ArthurFred-DEV/Mensagem-Autom-tica.git
cd Mensagem-Autom-tica
python mensagem.py --at 18:30 --phone +12025550123 --message "Olá!"
```

```text
DRY RUN: one message to ********0123 at 18:30 (local time)
Message: Olá!
```

The number above is fictitious. The preview does not open a browser, need a WhatsApp account or send a message.

## Send one message

Sending is optional and uses [PyWhatKit 5.4](https://pypi.org/project/pywhatkit/5.4/) on a desktop with internet access and a browser already signed in to WhatsApp Web. Keep the computer awake and the terminal running. Use only with a recipient who has agreed to receive the message.

```sh
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run:

```sh
python -m pip install -r requirements.txt
python mensagem.py --at 18:30 --send
```

Replace `18:30` with a local time **today**, at least 30 seconds ahead. Enter the number including its country code (for example, `+55` for Brazil), followed by the rest of the digits with no spaces. Enter the message, review the preview and type `SEND` if the recipient has opted in. Any other answer cancels.

The script delegates the attempt to the browser; it cannot confirm delivery. Check WhatsApp Web before retrying if the browser loses focus or the attempt errors. This is a local desktop tool, not an official WhatsApp API, persistent scheduler, bot or bulk sender.

PyWhatKit can write phone numbers and messages to `PyWhatKit_DB.txt` locally. The file is ignored by Git. Do not share it or use command-line arguments for information you do not want in your shell history; use the prompts instead.

## Run the tests

```sh
python -m unittest -v
```

The tests use a fixed clock and a mock sender. They cover offline preview, input validation, the confirmation gate, timing and browser error handling; they do not send any messages.
