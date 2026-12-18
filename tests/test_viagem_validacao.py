"""RN01, RN02, RN03 e RN11 — validação dos dados da viagem.

Técnicas: partição de equivalência (formatos válidos/inválidos), valor-limite
(tamanho do nome) e tabela de decisão (carga perigosa x MOPP).
"""
import pytest

from tests.dados import VIAGENS, campos_com_erro, viagem

xfail = pytest.mark.xfail
DEF06 = xfail(reason="DEF-06: placa com letras minúsculas é rejeitada (normalização não converte para maiúsculas)")
DEF07 = xfail(reason="DEF-07: CPF com os 11 dígitos iguais é aceito")
DEF08 = xfail(reason="DEF-08: CPF válido com dígito verificador 0 (resto 10) é rejeitado")


def _agendar(client, **campos):
    return client.post(VIAGENS, json=viagem(**campos))


# --- RN01: placa ---------------------------------------------------------------
@pytest.mark.parametrize(
    "placa, armazenada",
    [
        ("ABC1234", "ABC1234"),
        ("ABC-1234", "ABC1234"),
        ("  ABC1234  ", "ABC1234"),
        ("ABC1D23", "ABC1D23"),
        pytest.param("abc1234", "ABC1234", marks=DEF06),
        pytest.param("abc1d23", "ABC1D23", marks=DEF06),
        pytest.param(" abc-1234 ", "ABC1234", marks=DEF06),
    ],
    ids=["antiga", "antiga-com-hifen", "espacos-nas-pontas", "mercosul",
         "antiga-minuscula", "mercosul-minuscula", "minuscula-hifen-espacos"],
)
def test_placa_valida_e_aceita_e_normalizada(client, placa, armazenada):
    r = _agendar(client, placa=placa)
    assert r.status_code == 201, r.text
    assert r.json()["placa"] == armazenada


@pytest.mark.parametrize(
    "placa",
    ["", "AB12345", "ABCD123", "ABC123", "ABC12345", "1BC1234", "ABC1DD3", "ABC12D3", "ABC 1234"],
)
def test_placa_invalida_retorna_422(client, placa):
    r = _agendar(client, placa=placa)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"placa"}


# --- RN02: CPF -----------------------------------------------------------------
@pytest.mark.parametrize(
    "cpf, armazenado",
    [
        ("529.982.247-25", "52998224725"),
        ("52998224725", "52998224725"),
        ("111.444.777-35", "11144477735"),
        pytest.param("123.457.022-06", "12345702206", marks=DEF08),  # 1º DV: resto 10 -> 0
        pytest.param("123.456.826-80", "12345682680", marks=DEF08),  # 2º DV: resto 10 -> 0
    ],
    ids=["com-pontuacao", "sem-pontuacao", "outro-valido", "dv1-zero-por-resto-10", "dv2-zero-por-resto-10"],
)
def test_cpf_valido_e_aceito_e_armazenado_so_com_digitos(client, cpf, armazenado):
    r = _agendar(client, motorista_cpf=cpf)
    assert r.status_code == 201, r.text
    assert r.json()["motorista_cpf"] == armazenado


@pytest.mark.parametrize(
    "cpf",
    [
        "529.982.247-24",   # 2º dígito verificador errado
        "529.982.247-15",   # 1º dígito verificador errado
        "5299822472",       # 10 dígitos
        "529982247250",     # 12 dígitos
        "abc.def.ghi-jk",
        "",
        pytest.param("111.111.111-11", marks=DEF07),
        pytest.param("000.000.000-00", marks=DEF07),
        pytest.param("99999999999", marks=DEF07),
    ],
)
def test_cpf_invalido_retorna_422(client, cpf):
    r = _agendar(client, motorista_cpf=cpf)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"motorista_cpf"}


# --- RN03: nome, origem e destino ----------------------------------------------
@pytest.mark.parametrize(
    "nome",
    ["A", "N" * 100, "  " + "N" * 100 + "  ", "  Maria  "],
    ids=["1-caractere", "100-caracteres", "100-com-espacos-nas-pontas", "espacos-nas-pontas"],
)
def test_nome_do_motorista_valido(client, nome):
    assert _agendar(client, motorista_nome=nome).status_code == 201


@pytest.mark.parametrize("nome", ["", "   ", "N" * 101], ids=["vazio", "so-espacos", "101-caracteres"])
def test_nome_do_motorista_invalido_retorna_422(client, nome):
    r = _agendar(client, motorista_nome=nome)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"motorista_nome"}


@pytest.mark.parametrize("campo", ["origem", "destino"])
@pytest.mark.parametrize("valor", ["", "   "], ids=["vazio", "so-espacos"])
def test_origem_ou_destino_vazio_retorna_422(client, campo, valor):
    r = _agendar(client, **{campo: valor})
    assert r.status_code == 422
    assert campo in campos_com_erro(r)


@pytest.mark.parametrize("destino", ["Recife", "recife", "RECIFE"])
def test_destino_igual_a_origem_sem_distinguir_maiusculas_retorna_422(client, destino):
    r = _agendar(client, origem="Recife", destino=destino)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"destino"}


# --- RN11: tabela de decisão carga perigosa x MOPP -----------------------------
# | carga_perigosa | motorista_mopp | resultado |
# | false          | omitido        | 201       |
# | false          | false          | 201       |
# | false          | true           | 201       |
# | true           | true           | 201       |
# | true           | false          | 422       |
# | true           | omitido (=false)| 422      |  <- DEF-11
@pytest.mark.parametrize("mopp", [None, False, True], ids=["mopp-omitido", "mopp-false", "mopp-true"])
def test_carga_comum_nao_exige_mopp(client, mopp):
    extra = {} if mopp is None else {"motorista_mopp": mopp}
    assert _agendar(client, carga_perigosa=False, **extra).status_code == 201


def test_carga_perigosa_com_mopp_e_aceita(client):
    r = _agendar(client, carga_perigosa=True, motorista_mopp=True)
    assert r.status_code == 201
    assert r.json()["carga_perigosa"] is True and r.json()["motorista_mopp"] is True


def test_carga_perigosa_sem_mopp_retorna_422(client):
    r = _agendar(client, carga_perigosa=True, motorista_mopp=False)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"motorista_mopp"}


@pytest.mark.xfail(reason="DEF-11: carga perigosa aceita quando motorista_mopp é omitido (padrão false)")
def test_carga_perigosa_com_mopp_omitido_retorna_422(client):
    r = _agendar(client, carga_perigosa=True)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"motorista_mopp"}


# --- Seção 5: uma entrada de erro por campo inválido ---------------------------
def test_varios_campos_invalidos_geram_uma_entrada_por_campo(client):
    r = _agendar(client, placa="X", motorista_cpf="123", motorista_nome="", peso_carga_kg=0)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"placa", "motorista_cpf", "motorista_nome", "peso_carga_kg"}
