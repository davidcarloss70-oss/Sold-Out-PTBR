# Sold Out • PS1 em português brasileiro

**Prévia 0.9.3 para a edição japonesa SLPS-00597.** Tradução parcial de fãs de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com tradução, adaptação, programação e testes assistidos pelo ChatGPT/Codex.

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
| Prévia 0.9.3 | `bd5510d8a1b11b52cb8f76e1907c9e33411655082842ab8306c555ae16768b38` |

## Conteúdo e limites

A prévia traduz a abertura do menu, parte das fichas dos artistas, o teclado, as instruções iniciais, os comandos do escritório, o balanço e partes da cidade, do ranking e das opções. Inclui falas em lojas e no bar, propostas de contrato, custos de shows, avisos e saídas de integrantes. Há adaptações e abreviações devido ao limite das caixas. A fonte de diálogo recebeu ã, á, é, í, ó, ú, ç, ê, ô, â, à e õ.

O catálogo tem 67 entradas de interface, 12 páginas introdutórias, 50 avaliações de músicas e 1.712 trechos adicionais. Algumas falas se repetem em mais de um cenário. A contagem não indica porcentagem de conclusão. A varredura dos arquivos de roteiro não encontra mais frases em japonês, fora as abas de hiragana e katakana do teclado, uma tela de depuração e fragmentos internos. A varredura lê só texto: imagens e vídeos podem conter japonês, há elementos gráficos em inglês e a revisão dentro do jogo é parcial.

No PCSX ReARMed foram conferidos o início sem cartão, a escolha de vocalista, a digitação, as dicas, a cidade, compras, o ranking, o menu de opções e a passagem de semana. Na segunda semana foi possível contratar Flash no bar, conferir a lista da agência e falar com ele. M e S representam mês e semana, e k indica milhares de ienes. Ainda faltam partidas completas, salvar e carregar em cartão, testar os demais contratos, conseguir um contrato sem simulação, testar outras casas de show e verificar os finais. Use cópias dos seus saves. Para relatar erros, informe o local, o artista, a semana e a ação anterior. Uma captura ajuda.

## Editor de tradução para Windows

Extraia o projeto inteiro e abra **SoldOutTradutor.exe** na raiz. Mantenha as pastas Textos e Ferramentas ao lado do programa. Também é possível executar `python Ferramentas/editor.py` com Python 3.11 e Tkinter.

1. Escolha uma seção ou use Ctrl+F. A busca ignora acentos.
2. Edite o trecho. Enter cria uma linha. Preserve espaços e marcadores. Ctrl+Z desfaz a digitação.
3. Salve com Ctrl+S. Cada alteração salva uma cópia do arquivo anterior em Backups. Para restaurar, feche o programa e copie o JSON desejado de volta para Textos.
4. Coloque sua imagem original em `ROM/Sold Out (Japan).bin`. Feche o disco no emulador e clique em **Gerar e verificar BIN, CUE e PPF**. Isso substitui as saídas anteriores. Consulte `Edicoes/compilacao.txt` para ver o resultado.
5. Abra `Edicoes/Sold-Out-PTBR.cue` desde o início para conferir as mudanças. Estados salvos podem conservar textos antigos.

O editor cobre os 1.841 trechos em JSON. Os limites indicam espaço de armazenamento. Quebras, nomes variáveis e largura visual precisam de revisão no jogo. Gráficos e textos embutidos no código continuam em Ferramentas/compilar.py.

## Falas restantes • 0.9.3

Traduzimos as falas que ainda estavam em japonês: opiniões dos músicos no ensaio, demissões, bar, café, lojas, donos das casas de show, promotores, produtores, ensaio no estúdio, ajuda da mesa de som e nomes. Parte delas estava em cópias dos roteiros que o compilador não alcançava. As caixas são curtas, por isso há frases condensadas e nomes abreviados.

No PCSX ReARMed foram vistas a introdução e as conversas no estúdio, café, loja de CDs, loja de instrumentos, decoração e galeria. A maior parte das falas novas depende de eventos da campanha e ainda não foi vista no jogo.

## Tutorial de shows • 0.9.2

As cinco seções de Opções → Tutorial foram adaptadas no compilador. A seção Show foi conferida no PCSX ReARMed.

![Tutorial de shows](Testes/tutfinal.png)

## Cartão de memória • 0.9.1

Traduzimos as colunas da lista de arquivos e as linhas de blocos livres, lotados ou com erro. Y 10k indica valores em dezenas de milhares de ienes. Os campos dinâmicos foram mantidos. A apresentação com cartão ainda precisa de confirmação no console.

## Revisão gráfica da prévia 0.9

Ajustamos os cabeçalhos da interface e o bilhete de reunião. Conferimos a gestão e o aviso de encerramento no PCSX ReARMed, com dados de teste em memória para formar a banda. A verificação automática compara o PPF com o BIN gerado e confere 1.253 falas no disco.

![Quadro de reunião](Testes/terminar9.png)

## Testes da prévia 0.8

![Escolha de integrante](Testes/gr8.png) ![Loja de CDs](Testes/shop82.png)

![Confirmação](Testes/stop8.png) ![Separação](Testes/end8.png)

O verificador de falas comparou o catálogo com 610 conversas em TALK e 643 falas nos 20 arquivos TW da imagem compilada. A busca usa o marcador de início de fala do jogo japonês. Não cobre outros formatos, imagens ou todos os caminhos da campanha. O espaço disponível exigiu abreviações em nomes, títulos, termos musicais e falas.

No PCSX ReARMed foram testados a contratação de Flash desde o início, a abordagem de Bobby, a seleção de integrantes, os preços do ensaio e os dois caminhos da confirmação de separação. As telas de separação têm legendas e manchete adaptadas. A cena de menor repercussão foi conferida no jogo. O vídeo de créditos permanece original. Restam testes de contexto, eventos e campanha completa.

## Testes da prévia 0.7

![Quadro](Testes/mural7.png) ![Ensaio](Testes/rehearse7.png)

![Escolha](Testes/jmenu.png) ![Resposta](Testes/jn.png)

Os bilhetes do quadro foram traduzidos nas cinco variações do escritório. As dicas agora usam FITAS, ENSAIO e TROCAR. FIM DA BANDA abre a opção de dissolver o grupo. O teste conferiu o quadro ao voltar da cidade e as duas respostas ao escolher jazz com Stewart. A pergunta de jazz voltava ao início antes da correção. Também foi testada a conversa sobre reggae.

Há traduções para as 55 falas identificadas no arquivo do estúdio TW/B06 e 230 das 610 em TALK. Essas contagens medem entradas identificadas, sem garantir que todas as cenas foram vistas. Faltam outras conversas, eventos e gráficos. Para testar, inicie pelo CUE atualizado. Estados antigos podem conservar imagens e textos da versão anterior.

## Testes da prévia 0.6

![Publicidade de shows](Testes/showpub.png) ![Publicidade de CDs](Testes/cdpub.png)

![Venda antecipada](Testes/ev6.png) ![Derrota](Testes/derrota.png)

As quatro listas de publicidade mantêm os valores e as opções bloqueadas. No emulador, a venda antecipada descontou 20 mil ienes e a crítica em revista descontou 300 mil. Foram adaptadas as legendas de 19 ações de divulgação. A venda antecipada foi conferida na tela de eventos. Há novas conversas sobre a formação da banda, o trabalho e a relação entre integrantes.

O compilador usa Ferramentas/porta.py para editar a placa e a mensagem de derrota no vídeo STR v3. Os quadros foram decodificados diretamente da imagem traduzida. A derrota ainda precisa de teste durante a campanha. O vídeo de encerramento com a apresentação e os créditos permanece original. Restam conversas, eventos e elementos gráficos sem tradução.

## Testes da prévia 0.5

![Repertório](Testes/opina.png) ![Contrato](Testes/freshdeal.png)

![Divulgação](Testes/cdad.png) ![Aviso](Testes/cdnotice.png)

![Resultado](Testes/venda.png) ![Ranking](Testes/rankcd.png)

Após dois shows no Lift, a Sharira ainda recusava a banda. Simulei um histórico de shows maior apenas na memória do emulador. A imagem compilada mantém as condições do jogo. Com a proposta aceita e a divulgação opcional recusada, o lançamento ocorreu após 12 semanas. Não houve uma etapa separada de gravação manual nesse percurso.

No último teste com Holding On, o jogo registrou 4.238 cópias e 1.280.000 ienes no balanço. No ranking, 128 representa a receita em dezenas de milhares de ienes. Os resultados variam entre partidas. A pergunta de divulgação agora permite prosseguir. Os títulos longos têm abreviações. Ainda há textos e gráficos por traduzir, inclusive em conversas, publicidade e eventos.

## Testes da prévia 0.4

![Formação](Testes/team4.png) ![Licença](Testes/fee.png)

![Salas](Testes/rooms.png) ![Divulgação](Testes/publicity.png)

![Show no Lift](Testes/stage.png) ![Balanço](Testes/rs.png)

Para testar a formação, três instrumentistas foram liberados temporariamente na memória do emulador. A imagem publicada como patch mantém as regras normais. Em VER BANDA, selecione uma vaga, escolha o vocal e use a direita para passar aos outros instrumentos. Confirme o nome e o logo. No café, a licença de Holding On custou 500 mil ienes. A escolha da fita em SONG LIST liberou ensaio, show e CD.

No ensaio foi possível acessar a mesa de som. Na reserva do Lift, a primeira linha indica o aluguel e a segunda mostra lotação x preço do ingresso. O show na quarta semana teve 45 pessoas e rendeu 90 mil ienes. As três gravadoras recusaram a banda após o primeiro show. O teste posterior usou uma simulação. Permanecem textos japoneses na seleção de música, na divulgação, nos resultados e em outras cenas.

A compilação preserva o fim dos diálogos que antecedem escolhas para evitar menus sem resposta. O teste verificou a compra da música e a reserva da casa. A ficha dos músicos recebeu rótulos menores e o á mudou de posição na fonte.

## Recompilar

Com Python 3.11 ou posterior, coloque o original em `ROM/Sold Out (Japan).bin` e execute na raiz do projeto.

```powershell
python Ferramentas/compilar.py
python Ferramentas/verificar.py
python Ferramentas/conferir_falas.py
```

A compilação gera o BIN e o CUE em Edicoes e o PPF em Patches. A verificação aplica os registros do patch em memória e compara o resultado com o disco compilado. O repositório não distribui a imagem do jogo.

Edite os JSON em Textos usando UTF-8. A barra vertical separa linhas. Preserve os marcadores de nomes e os códigos entre chaves, inclusive sua ordem. As chaves de dialogos.json indicam o recurso e o deslocamento hexadecimal. O compilador também monta os rótulos gráficos e recalcula os dados de correção dos setores alterados.
