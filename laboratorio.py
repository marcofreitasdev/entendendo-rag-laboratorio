"""Busca, seleção, avaliação e atualização no acervo fictício da Nimbo."""

from collections import Counter
from dataclasses import dataclass
from math import log, sqrt
import re

from demonstrar import Trecho, recortes, termos


CONCEITOS = {
    "troca": {"troca", "troco", "renovar", "renovo", "substituir", "substituta", "rotação"},
    "credencial": {"credencial", "credenciais", "chave"},
    "continuidade": {"parar", "interromper", "funciona", "operacional"},
    "auditoria": {"auditoria", "eventos", "registros"},
    "retenção": {"retenção", "prazo", "mantém"},
    "exportação": {"exportar", "exportação", "csv"},
}


@dataclass(frozen=True)
class Pergunta:
    nome: str
    consulta: str
    paginas: frozenset[str]
    versao: str = "3.2"


PERGUNTAS = (
    Pergunta("Comando do menu", "Criar substituta", frozenset({"guia-32-p7"})),
    Pergunta("Troca sem interrupção", "como troco a credencial sem parar a integração",
             frozenset({"guia-32-p7", "guia-32-p8"})),
    Pergunta("Momento da revogação", "revogar anterior", frozenset({"guia-32-p8"})),
    Pergunta("Retenção", "prazo retenção eventos", frozenset({"guia-32-p13"})),
    Pergunta("Exportação", "Exportar CSV", frozenset({"guia-32-p14"})),
    Pergunta("Versão sem fonte", "renovar chave API", frozenset(), "4.0"),
)


def ordenar(pares):
    return sorted(((trecho, nota) for trecho, nota in pares if nota > 0),
                  key=lambda item: item[1], reverse=True)


def bm25(consulta, candidatos):
    contagens = [Counter(re.findall(r"[^\W_]+", f"{t.secao} {t.corpo}".casefold()))
                 for t in candidatos]
    if not contagens:
        return []
    media = sum(c.total() for c in contagens) / len(contagens)
    frequencia = Counter(termo for c in contagens for termo in c)
    k1, b = 1.2, 0.75
    pedidos = termos(consulta)

    def pontuar(c):
        ajuste = k1 * (1 - b + b * c.total() / media)
        return sum(
            log(1 + (len(contagens) - frequencia[t] + 0.5) / (frequencia[t] + 0.5))
            * c[t] * (k1 + 1) / (c[t] + ajuste)
            for t in pedidos if c[t]
        )

    return ordenar((trecho, pontuar(c)) for trecho, c in zip(candidatos, contagens))


def vetor(texto):
    palavras = termos(texto)
    return tuple(int(bool(palavras & variantes)) for variantes in CONCEITOS.values())


def cosseno(a, b):
    produto = sum(x * y for x, y in zip(a, b))
    norma = sqrt(sum(x * x for x in a) * sum(y * y for y in b))
    return produto / norma if norma else 0.0


def vetorial(consulta, candidatos):
    q = vetor(consulta)
    return ordenar((d, cosseno(q, vetor(f"{d.secao} {d.corpo}"))) for d in candidatos)


def fundir(*listas):
    pontos = Counter()
    for lista in listas:
        for posicao, (trecho, _) in enumerate(lista, start=1):
            pontos[trecho] += 1 / (60 + posicao)
    return ordenar(pontos.items())


def buscar(consulta, trechos, versao, metodo):
    elegiveis = [trecho for trecho in trechos if trecho.versao == versao]
    if metodo == "lexical":
        return bm25(consulta, elegiveis)
    if metodo == "vetorial":
        return vetorial(consulta, elegiveis)
    return fundir(bm25(consulta, elegiveis), vetorial(consulta, elegiveis))


def origens(trecho):
    return frozenset(origem.split("#", maxsplit=1)[1] for origem in trecho.origens)


def paginas_obtidas(lista, limite):
    return frozenset(pagina for trecho, _ in lista[:limite] for pagina in origens(trecho))


def contexto(lista, limite):
    vistos = set()
    selecionados = []
    for trecho, _ in lista:
        identidade = (trecho.versao, trecho.corpo)
        if identidade not in vistos:
            selecionados.append(trecho)
            vistos.add(identidade)
        if len(selecionados) == limite:
            break
    return selecionados


def mostrar_lista(nome, lista, limite=3):
    print(nome)
    for posicao, (trecho, pontos) in enumerate(lista[:limite], start=1):
        fontes = ", ".join(sorted(origens(trecho)))
        print(f"  {posicao}. {trecho.secao} ({fontes}) — {pontos:.4f}")
    if not lista:
        print("  Nenhum resultado.")


def mostrar_busca(secoes):
    for pergunta in PERGUNTAS[:2]:
        print(f"\n{pergunta.nome}: {pergunta.consulta}")
        listas = {}
        for metodo in ("lexical", "vetorial", "híbrida"):
            listas[metodo] = buscar(pergunta.consulta, secoes, pergunta.versao, metodo)
            mostrar_lista(metodo, listas[metodo])
        exata = pergunta.consulta.casefold()
        reordenada = sorted(listas["híbrida"][:3],
                           key=lambda item: exata in item[0].corpo.casefold(),
                           reverse=True)
        mostrar_lista("Reordenação por expressão literal entre os 3 candidatos", reordenada)


def mostrar_contexto(paginas):
    p7 = next(t for t in paginas if "guia-32-p7" in origens(t))
    p8 = next(t for t in paginas if "guia-32-p8" in origens(t))
    antiga = next(t for t in paginas if "guia-28-p4" in origens(t))
    espelho = Trecho("3.2", p7.secao, p7.corpo, ("espelho#guia-32-p7",))
    candidatos = [(antiga, 4.0), (p7, 3.0), (espelho, 2.0), (p8, 1.0)]
    filtrados = [(t, n) for t, n in candidatos if t.versao == "3.2"]
    for titulo, entrada in (
        ("Lista bruta, duas vagas", [t for t, _ in candidatos[:2]]),
        ("Filtro 3.2, duas vagas, sem deduplicação", [t for t, _ in filtrados[:2]]),
        ("Filtro 3.2 e deduplicação, duas vagas", contexto(filtrados, 2)),
    ):
        print(f"\n{titulo}")
        for trecho in entrada:
            print(f"  {trecho.versao} {', '.join(trecho.origens)}: {trecho.corpo}")


def avaliar(rotulo, trechos):
    print(f"\n{rotulo}")
    total = {1: [], 2: []}
    for pergunta in PERGUNTAS:
        lista = buscar(pergunta.consulta, trechos, pergunta.versao, "híbrida")
        if not pergunta.paginas:
            print(f"  {pergunta.nome}: {'resultado indevido' if lista else 'sem candidatos'}")
            continue
        valores = []
        for limite in total:
            obtidas = paginas_obtidas(lista, limite)
            revocacao = len(pergunta.paginas & obtidas) / len(pergunta.paginas)
            total[limite].append(revocacao)
            valores.append(f"R@{limite}={revocacao:.2f}")
        print(f"  {pergunta.nome}: {', '.join(valores)}")
    for limite, valores in total.items():
        print(f"  Média R@{limite}: {sum(valores) / len(valores):.2f}")


def simular_publicacao(secoes):
    for rotulo, indice in (
        ("Antes da publicação do novo índice", [t for t in secoes if t.versao != "3.3"]),
        ("Depois da publicação do novo índice", secoes),
    ):
        mostrar_lista(rotulo, buscar("renovar chave API", indice, "3.3", "híbrida"), 1)


def main():
    secoes = recortes(por_secao=True)
    paginas = recortes(por_secao=False)
    mostrar_busca(secoes)
    mostrar_contexto(paginas)
    avaliar("Recorte por página", paginas)
    avaliar("Recorte por seção", secoes)
    print("\nPublicação da versão 3.3")
    simular_publicacao(secoes)


if __name__ == "__main__":
    main()
