"""Reproduz a busca e a seleção de evidência nos capítulos 1 a 3."""

from dataclasses import dataclass
from pathlib import Path
import re


ACERVO = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Trecho:
    versao: str
    secao: str
    corpo: str
    origens: tuple[str, ...]


def recortes(por_secao: bool) -> list[Trecho]:
    trechos = []
    for arquivo in sorted(ACERVO.glob("guia-*.md")):
        versao = arquivo.stem.removeprefix("guia-")
        guia = arquivo.read_text(encoding="utf-8-sig")
        secoes = re.split(r"^## (.+?) \{#[\w-]+\}\s*$", guia, flags=re.MULTILINE)
        for secao, conteudo in zip(secoes[1::2], secoes[2::2]):
            paginas = re.split(
                r"^### Página \d+ \{#([\w-]+)\}\s*$", conteudo, flags=re.MULTILINE
            )
            partes = [
                (f"{arquivo.name}#{ancora}", texto.strip().replace("**", ""))
                for ancora, texto in zip(paginas[1::2], paginas[2::2])
            ]
            if por_secao:
                corpo = " ".join(texto for _, texto in partes)
                origens = tuple(origem for origem, _ in partes)
                trechos.append(Trecho(versao, secao, corpo, origens))
            else:
                trechos.extend(
                    Trecho(versao, secao, texto, (origem,)) for origem, texto in partes
                )
    return trechos


def termos(texto: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", texto.casefold()))


def buscar(consulta: str, versao: str | None, trechos: list[Trecho]) -> list[tuple[int, Trecho]]:
    pedidos = termos(consulta)
    resultados = []
    for trecho in trechos:
        if versao is None or trecho.versao == versao:
            pontos = len(pedidos & termos(f"{trecho.secao} {trecho.corpo}"))
            if pontos:
                resultados.append((pontos, trecho))
    return sorted(resultados, key=lambda resultado: resultado[0], reverse=True)


def mostrar(
    titulo: str,
    pergunta: str,
    consulta: str,
    versao: str | None,
    trechos: list[Trecho],
) -> None:
    print(f"\n{titulo}\nPergunta: {pergunta}\nConsulta: {consulta}")
    print(f"Filtro de versão: {versao or 'nenhum'}")
    resultados = buscar(consulta, versao, trechos)
    for posicao, (pontos, trecho) in enumerate(resultados, start=1):
        origens = " e ".join(trecho.origens)
        print(f"{posicao}. Guia {trecho.versao}, {trecho.secao} ({origens}; {pontos} termos)")
    contexto = resultados[0][1].corpo if resultados else ""
    print(f"Contexto enviado (limite de um trecho): {contexto or 'nenhum'}")


def main() -> None:
    consulta = "renovar chave API"
    pergunta = "Como renovo a chave de API na versão 3.2?"
    secoes = [t for t in recortes(por_secao=True) if t.versao in {"2.8", "3.2"}]
    paginas = [t for t in recortes(por_secao=False) if t.versao in {"2.8", "3.2"}]

    mostrar("1. Consulta que perdeu a versão", pergunta, consulta, None, secoes)
    mostrar("2. Versão explícita, recorte por página", pergunta, consulta, "3.2", paginas)

    print("\nTurno anterior confirmado: Acabamos de atualizar a Nimbo para a 3.2.")
    mostrar(
        "3. Versão recuperada da conversa",
        "E como fica a troca da chave?",
        consulta,
        "3.2",
        paginas,
    )
    print("\n4. Versão desconhecida\nPergunta: Como renovo a chave de API?")
    print("Ação: perguntar a versão antes de indicar um procedimento único.")
    print("Consulta enviada: nenhuma.")

    mostrar("5. Mesmo filtro, recorte por seção", pergunta, consulta, "3.2", secoes)


if __name__ == "__main__":
    main()
