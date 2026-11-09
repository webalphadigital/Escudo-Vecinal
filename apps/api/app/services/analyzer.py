import re
from typing import Optional

RULES = [
    ("codigo", 3, re.compile(r"(c[oó]digo|token|clave|\bpin\b|contrase[nñ]a|\bdni\b)", re.I), "Solicita un código de verificación"),
    ("urgencia", 2, re.compile(r"(urgente|ahora|en \d+ ?(hora|min)|se bloquear|bloque|suspend|sospechos|cancelar|inmediat|[uú]ltim[oa] aviso)", re.I), "Genera urgencia"),
    ("link", 2, re.compile(r"(https?://|www\.|bit\.ly|tinyurl|\.(net|xyz|top|click)\b)", re.I), "Incluye un enlace sospechoso o acortado"),
    ("banco", 2, re.compile(r"(banco|mercado ?pago|afip|arca|anses|correo argentino|brubank|ual[aá]|naranja)", re.I), "Suplanta identidad de un banco o entidad"),
    ("premio", 2, re.compile(r"(premio|ganaste|ganador|gratis|\d+ ?gb|sorteo)", re.I), "Ofrece un premio o beneficio inesperado"),
    ("dinero", 2, re.compile(r"(transfer|dep[oó]sito|\bcbu\b|alias|se[nñ]a\b|prest[aá]me|plata)", re.I), "Pide dinero o una transferencia"),
    ("familiar", 2, re.compile(r"(n[uú]mero nuevo|cambi[eé] de (celular|n[uú]mero|tel[eé]fono)|hola (mam[aá]|pap[aá]|hijo|hija))", re.I), "Se hace pasar por un familiar"),
    ("compras", 1, re.compile(r"(marketplace|vendedor|comprador|env[ií]o|mercado ?libre)", re.I), "Habla de una compra o venta online"),
]

# clave -> (título, categoría para estadísticas, recomendación)
KINDS = {
    "banco": ("Posible suplantación bancaria", "Falso banco / token",
              "No compartas el código. Los bancos nunca lo solicitan. Verificá desde la app oficial."),
    "familiar": ("Posible estafa del familiar con número nuevo", "Familiar con número nuevo",
                 "Llamá a tu familiar al número de siempre antes de transferir dinero."),
    "premio": ("Posible premio falso", "Premios falsos",
               "No entres al enlace ni compartas datos. Los premios reales no piden información personal."),
    "compras": ("Posible estafa en una compra online", "Compras online",
                "Concretá la compra en un lugar seguro y no pagues señas por adelantado."),
    "enlace": ("Enlace sospechoso", "Enlaces sospechosos",
               "No abras el enlace. Entrá directamente al sitio o app oficial."),
    "dinero": ("Pedido de dinero sospechoso", "Pedido de dinero",
               "Confirmá por otro canal quién te lo pide antes de transferir."),
    "otro": ("Sin señales claras", "Otro",
             "No detectamos señales claras, pero eso no garantiza que sea seguro. Ante la duda, consultá por el canal oficial."),
}
ACTIONS = {"alto": "bloquear_y_denunciar", "medio": "verificar_canal_oficial", "bajo": "ante_la_duda_verificar"}
RANK = {"bajo": 0, "medio": 1, "alto": 2}


def analyze(text: str) -> dict:
    hits = [(k, w, label) for k, w, rx, label in RULES if rx.search(text)]
    keys = {k for k, _, _ in hits}
    score = sum(w for _, w, _ in hits)
    risk = "alto" if score >= 5 else "medio" if score >= 2 else "bajo"
    if risk == "bajo":
        kind = "otro"
    elif {"codigo", "banco"} <= keys:
        kind = "banco"
    elif "familiar" in keys:
        kind = "familiar"
    elif "premio" in keys:
        kind = "premio"
    elif "compras" in keys:
        kind = "compras"
    elif "link" in keys:
        kind = "enlace"
    elif "dinero" in keys:
        kind = "dinero"
    else:
        kind = "otro"
    title, category, advice = KINDS[kind]
    if risk == "medio" and kind == "otro":
        title = "Mensaje sospechoso"
        advice = "Desconfiá y verificá por un canal oficial antes de responder."
    return {
        "risk": risk,
        "title": title,
        "signals": [label for _, _, label in hits],
        "advice": advice,
        "action": ACTIONS[risk],
        "category": category,
    }


def merge(base: dict, ai: Optional[dict]) -> dict:
    """La IA puede subir el riesgo o sumar señales, nunca bajarlo."""
    if not ai:
        return base
    out = dict(base)
    if RANK[ai["risk"]] >= RANK[base["risk"]]:
        out["risk"] = ai["risk"]
        out["action"] = ACTIONS[ai["risk"]]
        if ai.get("title"):
            out["title"] = ai["title"]
        if ai.get("advice"):
            out["advice"] = ai["advice"]
    seen, sig = set(), []
    for s in base["signals"] + ai.get("signals", []):
        if s.lower() not in seen:
            seen.add(s.lower())
            sig.append(s)
    out["signals"] = sig[:6]
    return out
