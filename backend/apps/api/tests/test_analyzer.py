from app.services.analyzer import analyze, merge


def test_banco_codigo_es_alto():
    r = analyze("Soy del banco, pasame el código")
    assert r["risk"] == "alto"
    assert r["title"] == "Posible suplantación bancaria"
    assert r["action"] == "bloquear_y_denunciar"
    assert "Solicita un código de verificación" in r["signals"]


def test_mensaje_normal_es_bajo():
    r = analyze("Nos vemos mañana a las 5 en la plaza")
    assert r["risk"] == "bajo" and r["signals"] == []


def test_ia_no_baja_el_riesgo():
    base = analyze("Soy del banco, pasame el código")
    m = merge(base, {"risk": "bajo", "title": "x", "signals": [], "advice": "x"})
    assert m["risk"] == "alto"
