# Entendendo RAG · Laboratório da Nimbo

**Reproduza o erro que abre o livro e descubra em que ponto a evidência se perde.**

Você pergunta como renovar uma chave na Nimbo 3.2. O assistente consulta o guia da 2.8 e indica um menu que já mudou. Quando corrigimos o filtro, a busca encontra a versão certa, mas ainda pode entregar só metade do procedimento. Neste laboratório, você acompanha a consulta, os resultados, o contexto e a fonte de cada trecho.

Material de apoio ao livro *Entendendo RAG*, de **Marco Aurélio Freitas**. Os guias descrevem um produto fictício.

[Baixar o laboratório em ZIP](https://github.com/marcofreitasdev/entendendo-rag-laboratorio/archive/refs/tags/v1.0.0.zip) · [Versão usada no livro](https://github.com/marcofreitasdev/entendendo-rag-laboratorio/releases/tag/v1.0.0)

## Primeira execução

Você só precisa de **Python 3.10 ou mais recente**. Os exercícios principais usam a biblioteca padrão e rodam offline depois do download. Se o comando `python` não estiver disponível, tente `python3` no macOS ou Linux, ou `py -3` no Windows.

Baixe o ZIP e abra a pasta extraída. Se preferir usar Git:

```sh
git clone --depth 1 --branch v1.0.0 https://github.com/marcofreitasdev/entendendo-rag-laboratorio.git
cd entendendo-rag-laboratorio
```

Rode o primeiro caso:

```sh
python demonstrar.py
```

Acompanhe estas três tentativas.

| O que muda | O que chega ao contexto |
| --- | --- |
| A consulta perde a versão | A instrução da **2.8**, que começa em **Integrações**. |
| A busca filtra pela 3.2 e recupera por página | A **página 7**, que termina em **Criar substituta**. |
| A mesma busca recupera por seção | As **páginas 7 e 8**, incluindo a confirmação do funcionamento antes da revogação. |

A lista de resultados e a linha **Contexto enviado** mostram coisas diferentes. No segundo caso, a página 8 está na lista, mas fica fora do contexto. Esse é o primeiro diagnóstico que o livro propõe fazer.

## Compare a recuperação e a seleção

```sh
python laboratorio.py
```

O programa compara **BM25**, **cosseno com vetores de conceitos** e **fusão de rankings**. Mostra o efeito de reutilizar um trecho duplicado, mede a cobertura da evidência e simula a publicação do guia 3.3. Os vetores usam seis conceitos declarados no código, para que você possa inspecionar as coordenadas e repetir as contas.

Na avaliação das cinco perguntas com evidência, a execução da edição `v1.0.0` produz:

| Recorte | Recall@1 médio | Recall@2 médio |
| --- | ---: | ---: |
| Página | 0,90 | 0,90 |
| Seção | 0,80 | 1,00 |

Abra o resultado de **Troca sem interrupção** para entender a diferença. Com recorte por seção, a evidência completa aparece em segundo lugar. Com uma só vaga, ela fica fora. Com duas, entram as duas páginas necessárias. A pergunta sobre a versão 4.0 é verificada à parte, pois o acervo não contém evidência dessa versão.

## Inspecione a entrada do assistente

```sh
python responder.py "Como renovo a chave?" --consulta "renovar chave API" --versao 3.2
```

O comando imprime as mensagens que iriam para o gerador, com texto e origem dos trechos. Experimente uma alteração de cada vez:

- Acrescente `--recorte pagina` e procure a condição de revogação no contexto.
- Troque `--versao 3.2` por `--versao 4.0` e confira o aviso de ausência de fonte.
- Use `--metodo "híbrida" --limite 2` para examinar o contexto com outra busca e duas vagas.

Para gerar uma resposta, use um modelo que **já esteja disponível no Ollama da sua máquina**. Confira o nome com `ollama list` e acrescente `--modelo-local NOME` ao comando. O script usa a interface local em `127.0.0.1:11434`. A geração é opcional. As métricas publicadas no livro são da recuperação, e a redação pode variar conforme o modelo.

## Leia o código junto com as fontes

| Arquivo | Papel no laboratório |
| --- | --- |
| [`demonstrar.py`](demonstrar.py) | Lê os guias e reproduz a perda da versão e o recorte parcial. |
| [`laboratorio.py`](laboratorio.py) | Compara os métodos, monta contextos, mede recuperação e simula a atualização do índice. |
| [`responder.py`](responder.py) | Monta a entrada do assistente e oferece geração opcional com um modelo local. |
| [Guia 2.8](guia-2.8.md) · [Guia 3.2](guia-3.2.md) · [Guia 3.3](guia-3.3.md) | Fontes usadas pelos scripts e citadas no livro. |

**Exercício:** acrescente uma pergunta sobre o prazo de retenção em outra versão. Antes de executar, anote qual fonte precisaria existir para sustentar a resposta. Depois compare a lista de resultados com o contexto enviado. Se abrir uma issue, inclua o comando, a versão do Python e a diferença entre o que esperava e o que observou.
