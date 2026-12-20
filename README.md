# Sold Out • PS1 em português brasileiro

**Prévia 0.3 para a edição japonesa SLPS-00597.** Tradução parcial de fãs de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com tradução, adaptação, programação e testes assistidos pelo ChatGPT/Codex.

[Baixar o patch PPF3](https://github.com/davidcarloss70-oss/Sold-Out-PTBR/raw/refs/heads/main/Patches/Sold-Out-PTBR.ppf)

![Abertura](Testes/sotitle.png) ![Vocalista](Testes/fvoc.png)

![Gestão](Testes/gestao.png) ![Balanço semanal](Testes/bal2.png)

![Ranking](Testes/top4.png) ![Bar](Testes/sobar2.png)

![Proposta de contrato](Testes/contrato.png) ![Lista de artistas](Testes/mfala.png)

## Como jogar

1. Confira o SHA-256 do seu BIN japonês original de 553.063.392 bytes. Faça uma cópia.
2. Aplique o patch uma vez à cópia com um aplicador compatível com PPF3. Use o BIN original mesmo se já tiver uma prévia antiga.
3. Copie o CUE e ajuste o nome do BIN na primeira linha para corresponder à cópia traduzida. Preserve a faixa MODE2/2352.
4. Abra o CUE no emulador e inicie sem carregar um estado antigo. Procure “APERTE START”.

O teclado abre no alfabeto latino. Use Tipo para trocar de alfabeto e OK para confirmar. Sobrescreva ou apague todas as letras do nome sugerido. No fim das dicas da Jennifer, escolha Não para prosseguir.

| Imagem | SHA-256 |
|---|---|
| Original | `867acdf6fbc1db8ac2b1612802d0af74889ab9ce7a19879f16af1fc802d490a1` |
| Prévia 0.3 | `c0f86bad005fc62d373540001663e6fc0875e39e1abf6da8447c99e49dcb11a8` |

## Conteúdo e limites

A prévia traduz a abertura do menu, parte das fichas dos artistas, o teclado, as instruções iniciais, os comandos do escritório, o balanço e partes da cidade, do ranking e das opções. Inclui falas em lojas e no bar, propostas de contrato, custos de shows, avisos e saídas de integrantes. Há adaptações e abreviações devido ao limite das caixas. A fonte de diálogo recebeu ã, á, é, í, ó, ú, ç, ê, ô, â, à e õ.

O catálogo tem 67 entradas de interface, 12 páginas introdutórias e 360 trechos adicionais. Algumas falas se repetem em mais de um cenário. A contagem não indica porcentagem de conclusão. Ainda há japonês em eventos, encontros, conversas entre músicos e mensagens de gestão, além de elementos gráficos em inglês. A leitura de alguns ideogramas e a revisão de contexto ainda são parciais.

No PCSX ReARMed foram conferidos o início sem cartão, a escolha de vocalista, a digitação, as dicas, a cidade, compras, o ranking, o menu de opções e a passagem de semana. Na segunda semana foi possível contratar Flash no bar, conferir a lista da agência e falar com ele. M e S representam mês e semana, e k indica milhares de ienes. Ainda faltam partidas completas, salvar e carregar em cartão, testar os demais contratos, organizar shows e verificar os finais. Use cópias dos seus saves. Para relatar erros, informe o local, o artista, a semana e a ação anterior. Uma captura ajuda.

## Recompilar

Com Python 3.11 ou posterior, coloque o original em `ROM/Sold Out (Japan).bin` e execute na raiz do projeto.

```powershell
python Ferramentas/compilar.py
python Ferramentas/verificar.py
```

A compilação gera o BIN e o CUE em Edicoes e o PPF em Patches. A verificação aplica os registros do patch em memória e compara o resultado com o disco compilado. O repositório não distribui a imagem do jogo.

Edite os JSON em Textos usando UTF-8. A barra vertical separa linhas. Preserve os marcadores de nomes e os códigos entre chaves, inclusive sua ordem. As chaves de dialogos.json indicam o recurso e o deslocamento hexadecimal. O compilador também monta os rótulos gráficos e recalcula os dados de correção dos setores alterados.
