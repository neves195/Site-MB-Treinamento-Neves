# Promo Agent – ofertas de GPU e SSD NVMe 1TB

Busca ofertas, filtra o que é compatível com o PC (B450-A PRO MAX, Ryzen 5 5600 sem vídeo
integrado, fonte 500W, gabinete compacto), descarta golpes e manda o top 5 por WhatsApp.

- **GPU:** até R$2.500, só modelos de baixo consumo (lista e desempenho relativo em `config.yaml`).
- **SSD:** até R$1.000, NVMe 1TB de marcas confiáveis.
- **Anti-golpe:** descarta usados, preço < 55% da mediana do grupo e marcas desconhecidas.
- **Ranking:** desempenho por real (GPU) / preço (SSD), com bônus por queda frente ao histórico de 30 dias.

## Perfil vs. regras
- `profile.yaml`: **o PC e o que você quer comprar** (placa-mãe, CPU, fonte, orçamentos). É o único arquivo que muda de pessoa para pessoa.
- `config.yaml`: **regras gerais** (catálogo de GPUs com consumo e desempenho, marcas confiáveis, lojas, pontuação).
- `agent/profile.py` junta os dois: o perfil vira filtros. Ex.: fonte de 500W qualidade `low` => GPU de até 165W;
  placa-mãe sem slot M.2 => aceita SSD SATA.

## Rodar
```bash
pip install -r requirements.txt
python -m pytest -q
python -m agent.run --fixtures tests/fixtures   # offline, dados de exemplo
python -m agent.run --dry-run                   # busca real, só imprime
python -m agent.run                             # busca real e envia no WhatsApp
```

## Configurar
1. **Mercado Livre:** crie um app em developers.mercadolivre.com.br e exporte `ML_CLIENT_ID` / `ML_CLIENT_SECRET`
   (a busca costuma exigir token).
2. **WhatsApp (CallMeBot, grátis):** siga as instruções em callmebot.com para ativar seu número,
   depois exporte `WHATSAPP_PHONE=55DDDNUMERO` e `CALLMEBOT_APIKEY`.
   Alternativa mais estável: `provider: twilio` no `config.yaml`.
3. **Agendamento diário:** `.github/workflows/promo-agent.yml` roda às 08h (Brasília).
   Cadastre os valores acima em *Settings → Secrets and variables → Actions*.

## Feeds de comunidades de promoção
```bash
python -m agent.run --discover https://<site-da-comunidade>   # lista os feeds RSS anunciados na página
python -m agent.run --check-feeds                             # testa os feeds de config.yaml
```
Coloque as URLs em `sources.rss.feeds` (`- {name: ..., url: ...}`) e ligue `enabled: true`.
Aceita RSS 2.0 e Atom. O preço é lido do título ("R$ 1.899,90") ou da descrição ("de X por Y" vale o Y).
Os links de feed apontam para a discussão da comunidade, não direto para a loja.

## Limitações atuais
- Só Mercado Livre e feeds RSS estão implementados; nenhuma URL de feed está configurada ainda (não achei URLs oficiais confirmadas). KaBuM, Pichau, Terabyte e Amazon bloqueiam bots;
  o caminho é feed RSS de comunidades de promoção (`sources.rss`) ou comparadores.
- A busca real **ainda não foi testada** (o ambiente de desenvolvimento não tinha acesso à rede);
  filtros, ranking e mensagem foram testados com dados de exemplo.
