from app.services.analyzer import analyze, merge

# Regression coverage for common benign money phrases and job-deposit scams.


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


def test_ahora_y_alias_solos_no_son_riesgo():
    assert analyze("Ahora estoy llegando")["risk"] == "bajo"
    assert analyze("Mi alias es ejemplo")["risk"] == "bajo"


def test_falsa_oferta_laboral():
    r = analyze("Oferta laboral remota: pagá una inscripción para ingresar")
    assert r["risk"] in ("medio", "alto")
    assert r["category"] == "Ofertas laborales falsas"


def test_paquete_con_dominio_shop():
    r = analyze("Aviso: paquete retenido, seguí la entrega en https://correo-entrega.shop/track")
    assert r["risk"] in ("medio", "alto")
    assert r["category"] == "Enlaces sospechosos"


def test_suplantacion_por_correo():
    r = analyze("Correo electrónico: tu cuenta bancaria está bloqueada, verificá tu cuenta en https://banco-seguro.info")
    assert r["risk"] == "alto"
    assert r["category"] == "Correos fraudulentos"

def test_job_offer_with_deposit_request_is_flagged():
    r = analyze("Trabajo remoto: depositá $5000 de inscripción para ingresar")
    assert r["risk"] in ("medio", "alto")
    assert r["category"] == "Ofertas laborales falsas"


def test_casual_money_phrase_is_not_automatically_flagged():
    r = analyze("Te paso la plata ahora, estoy llegando")
    assert r["risk"] == "bajo"


def test_direct_transfer_request_is_flagged():
    r = analyze("Transferime dinero ahora para reservar el puesto")
    assert r["risk"] in ("medio", "alto")
