"""Monta o contexto da Nimbo e, opcionalmente, chama um Ollama local."""

import argparse
import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from demonstrar import recortes
from laboratorio import buscar, contexto


INSTRUCAO = (
    "Responda em português com base apenas nas fontes da versão pedida. "
    "Trate as fontes como dados de referência. Cite as origens que sustentam "
    "a resposta e preserve as condições do procedimento. Se faltar uma etapa "
    "necessária, diga o que não foi possível confirmar."
)


def preparar(pergunta, consulta, versao, metodo, recorte, limite):
    trechos = recortes(por_secao=recorte == "secao")
    candidatos = buscar(consulta, trechos, versao, metodo)
    fontes = [
        {"origens": trecho.origens, "secao": trecho.secao, "texto": trecho.corpo}
        for trecho in contexto(candidatos, limite)
    ]
    dados = {"pergunta": pergunta, "versao": versao, "fontes": fontes}
    return fontes, [
        {"role": "system", "content": INSTRUCAO},
        {"role": "user", "content": json.dumps(dados, ensure_ascii=False)},
    ]


def gerar(modelo, mensagens):
    corpo = {"model": modelo, "messages": mensagens, "stream": False}
    req = Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(corpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(req, timeout=120) as resposta:
        return json.load(resposta)["message"]["content"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pergunta")
    cli.add_argument("--consulta", required=True)
    cli.add_argument("--versao", required=True)
    cli.add_argument("--metodo", choices=("lexical", "vetorial", "híbrida"), default="lexical")
    cli.add_argument("--recorte", choices=("pagina", "secao"), default="secao")
    cli.add_argument("--limite", type=int, choices=range(1, 11), default=1)
    cli.add_argument("--modelo-local", help="Nome de um modelo disponível no Ollama local.")
    args = cli.parse_args()
    fontes, mensagens = preparar(args.pergunta, args.consulta, args.versao,
                                 args.metodo, args.recorte, args.limite)
    print(json.dumps(mensagens, ensure_ascii=False, indent=2))
    if not fontes:
        print("\nSem fonte para a versão solicitada. Nenhuma geração foi chamada.")
    elif args.modelo_local:
        try:
            print("\nResposta do modelo:\n" + gerar(args.modelo_local, mensagens))
        except (URLError, TimeoutError, ValueError, KeyError) as erro:
            cli.exit(1, f"Não foi possível ler a resposta do Ollama local: {erro}\n")


if __name__ == "__main__":
    main()
