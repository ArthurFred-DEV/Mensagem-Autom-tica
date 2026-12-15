# Mensagem Automática

**Python · PyWhatKit · WhatsApp Web**

Agende uma mensagem de WhatsApp para um horário específico. O script recebe o número do destinatário, o texto e o horário em quatro variáveis e usa o navegador para fazer o envio.

## Exemplo de uso

Para programar um lembrete de reunião, edite as variáveis em [mensagem.py](./mensagem.py). Substitua o número ilustrativo pelo seu e escolha um horário futuro com alguns minutos de antecedência.

```python
phone_number = "+55DDDNÚMERO"
messege = "Lembrete: nossa reunião começa às 15h."
hours = 14
minutes = 45
```

Use o código do país, o DDD e o número sem espaços. O nome `messege` segue a grafia usada no script.

## Executar

Com Python e Git instalados, prepare o projeto no terminal.

```bash
git clone https://github.com/ArthurFred-DEV/Mensagem-Autom-tica.git
cd Mensagem-Autom-tica
python -m pip install pywhatkit
```

1. Abra o [WhatsApp Web](https://web.whatsapp.com/) no navegador padrão e conecte sua conta.
2. Confira o destinatário e o horário em `mensagem.py`. Para o primeiro teste, use seu próprio número.
3. Rode `python mensagem.py` e mantenha o computador ligado, com a sessão desbloqueada e acesso à internet.

## Como o envio funciona

O script chama `pywhatkit.sendwhatmsg()` uma vez por execução. A biblioteca controla a espera e a interação com o navegador. Ao final da chamada, o terminal exibe “Mensagem enviada”. Confira a conversa no WhatsApp para verificar o resultado.

> Evite publicar números reais ou mensagens pessoais ao salvar suas alterações no GitHub.
