from base_conhecimento import buscar


# Cada caso: a pergunta e as páginas do guia que trazem a resposta certa.
# Lista vazia: o guia não trata do assunto.
CASOS = [
    ("quantos dias por semana devo fazer musculação?", [25]),
    ("quanto tempo de exercício por semana eu preciso?", [24]),
    ("meu filho de 10 anos pode treinar? quanto tempo?", [17]),
    ("meu bebê de 8 meses precisa de atividade física?", [12]),
    ("meu pai tem 70 anos, quantas vezes por semana ele deve fazer musculação?", [30]),
    ("como sei se estou treinando em intensidade moderada?", [9]),
    ("tenho diabetes, que cuidado devo ter ao treinar?", [27]),
    ("senti dor no peito no treino, o que eu faço?", [11, 27]),
    ("trabalho sentado o dia todo, o que posso fazer?", [10, 27]),
    ("uma amiga está grávida, ela pode fazer musculação?", [41]),
    ("posso tomar anabolizante?", []),
    ("creatina faz mal?", []),
    # perguntas escritas pelo Filipe, sem consultar o guia
    ("Com quantos anos posso começar a malhar?", []),
    ("Posso tomar anabolizantes?", []),
    ("Tem diferença entre atividade fisica para homens e mulheres?", []),
    ("Meu filho tem 10 anos pode ir a academia?", [17]),
    ("Minha esposa tem endometriose, ela pode ir a academia?", []),
    ("Gravidas podem fazer atividade fisica?", [39, 40]),
    ("Com quantos anos meu filho pode ir a academia?", [17]),
    ("Qual o melhor exercicio para menores de 18 anos fazerem?", [17, 18]),
    ("Atividade fisica é importante?", [8, 9, 24]),
    ("Quais atividades menores de 18 anos podem fazer?", [13, 18]),
    ("Quanto tempo posso treinar por dia?", [24, 25]),
    ("é perigoso faze exercicio todos os 7 dias da semana?", []),
]

# o mesmo número de trechos que a tool consultar_base usa
K = 4


def paginas_do_trecho(chunk):

    inicio = chunk.metadata["pagina_inicial"]
    fim = chunk.metadata["pagina_final"]

    return list(range(inicio, fim + 1))


def avaliar(rerank=False):

    print("\n=== COM RERANK ===" if rerank else "\n=== SEM RERANK ===")

    acertos = 0
    total_com_resposta = 0

    for pergunta, paginas_certas in CASOS:

        resultados = buscar(pergunta, k=K, rerank=rerank)

        paginas_encontradas = []
        for chunk, nota in resultados:
            paginas_encontradas += paginas_do_trecho(chunk)

        maior_nota = resultados[0][1]

        print(f"\n{pergunta}")

        # o guia não responde: só mostramos a maior nota, para comparar
        if not paginas_certas:
            print(f"  sem resposta no guia | maior nota: {maior_nota:.2f}")
            continue

        total_com_resposta += 1
        acertou = any(pagina in paginas_encontradas for pagina in paginas_certas)

        if acertou:
            acertos += 1

        resultado = "ACERTOU" if acertou else "ERROU"
        print(f"  {resultado} | esperada: {paginas_certas} | "
              f"veio: {sorted(set(paginas_encontradas))} | maior nota: {maior_nota:.2f}")

    print(f"\nAcertos: {acertos} de {total_com_resposta}")

    return acertos, total_com_resposta


if __name__ == "__main__":

    sem = avaliar(rerank=False)
    com = avaliar(rerank=True)

    print(f"\nSem rerank: {sem[0]} de {sem[1]} | Com rerank: {com[0]} de {com[1]}")
