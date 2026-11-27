import subprocess

from run_pipeline import Etapa, rodar_pipeline


def falha(comando):
    raise subprocess.CalledProcessError(1, comando)


def test_sucesso_nao_alerta():
    alertas = []
    registros = rodar_pipeline(
        [Etapa("a", "fonte_a", ["x"]), Etapa("b", "fonte_b", ["y"])],
        executar=lambda c: None,
        dormir=lambda s: None,
        alertar=alertas.append,
    )
    assert [r.status for r in registros] == ["sucesso", "sucesso"]
    assert all(r.fim is not None for r in registros)
    assert alertas == []


def test_retentativa_recupera_falha_temporaria():
    chamadas = {"n": 0}

    def instavel(comando):
        chamadas["n"] += 1
        if chamadas["n"] < 3:
            raise subprocess.CalledProcessError(1, comando)

    esperas = []
    registros = rodar_pipeline(
        [Etapa("a", "fonte_a", ["x"], tentativas=3, espera_segundos=10)],
        executar=instavel,
        dormir=esperas.append,
        alertar=lambda m: True,
    )
    assert registros[0].status == "sucesso"
    assert registros[0].tentativas == 3
    assert esperas == [10, 20]


def test_falha_obrigatoria_interrompe_e_alerta_uma_vez():
    alertas = []
    registros = rodar_pipeline(
        [Etapa("a", "fonte_a", ["x"], tentativas=2), Etapa("b", "fonte_b", ["y"])],
        executar=falha,
        dormir=lambda s: None,
        alertar=alertas.append,
    )
    assert len(registros) == 1
    assert registros[0].status == "falha"
    assert registros[0].erro == "CalledProcessError"
    assert len(alertas) == 1 and "a (CalledProcessError, 2 tentativa(s))" in alertas[0]


def test_linha_do_log_tem_campos_do_painel():
    registros = rodar_pipeline(
        [Etapa("a", "fonte_a", ["x"])],
        executar=lambda c: None,
        dormir=lambda s: None,
        alertar=lambda m: True,
    )
    linha = registros[0].como_linha()
    for campo in (
        "id_execucao",
        "etapa",
        "fonte",
        "inicio",
        "fim",
        "status",
        "linhas",
        "tentativas",
        "erro",
        "duracao_segundos",
    ):
        assert campo in linha
