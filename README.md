```markdown
# Bot de vendas — deep linking por produto

Como funciona:
- No post do seu canal, adicione um botão URL com link:
  `https://t.me/<SeuBotUsername>?start=<product_id>`
- Quando o usuário clicar, o bot receberá `/start <product_id>` automaticamente.
- O bot procura o product_id no arquivo `products.json` e envia a mensagem personalizada.
- Depois da mensagem, o bot não envia mais mensagens automáticas, deixando o usuário tomar o controle do chat.

Observações:
- Use IDs curtos (ex: `p123`, `prod-5`) no start payload (evite caracteres especiais; se precisar, encode em base64/URL-safe).
- Se quiser editar/expandir mensagens por produto, atualize `products.json`.
- Para produção, rode com webhook ou rode em polling com Docker/host.

Como rodar (dev):
1. Crie o bot no BotFather e obtenha TELEGRAM_TOKEN.
2. Exporte TELEGRAM_TOKEN:
   - Linux/macOS: `export TELEGRAM_TOKEN="123456:ABC..."`
3. Instale dependências:
   `python -m pip install -r requirements.txt`
4. Rode:
   `python bot.py`

Bot permissions:
- O bot não precisa estar no canal para que o link funcione — o link abre o bot em PM do usuário.
- Se você quer que o próprio bot publique no canal (ex: posts automáticos com botão), adicione o bot como administrador do canal.

Segurança:
- Valide/escapar o payload.
- Não confie em payloads extensos ou com conteúdo arbitrário (limite de tamanho, whitelist de IDs).
```