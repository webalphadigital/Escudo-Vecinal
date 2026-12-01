import re
from typing import Optional

URL_RE = re.compile(r"(?i)(?:https?://|www\.)[^\s<>()]+")
SUSPICIOUS_TLDS = (".info", ".shop", ".xyz", ".top", ".click", ".icu")


def _suspicious_domains(text: str) -> list[str]:
    found = []
    brands = ("mercado", "banco", "correo", "anses", "arca", "google", "microsoft",
              "whatsapp", "visa", "mastercard", "amazon", "paypal", "andreani", "oca")
    for raw in URL_RE.findall(text):
        host = re.sub(r"(?i)^https?://|^www\.", "", raw).split("/")[0].split("?")[0].lower().rstrip(".")
        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            found.append(host)
        elif "-" in host and any(brand in host for brand in brands):
            found.append(host)
    return found


RULES = [
    ("codigo", 3, re.compile(r"(c[oó]digo|token|clave|\bpin\b|contrase[nñ]a|\bdni\b)", re.I), "Solicita un código de verificación"),
    ("urgencia", 2, re.compile(r"(urgente|en \d+ ?(hora|min)|se bloquear|bloque|suspend|sospechos|cancelar|inmediat|[uú]ltim[oa] aviso)", re.I), "Genera urgencia o amenaza con una suspensión"),
    ("link", 2, re.compile(r"(https?://|www\.|bit\.ly|tinyurl|\.(net|xyz|top|click|info|shop)\b)", re.I), "Incluye un enlace"),
    ("banco", 2, re.compile(r"(banco|mercado ?pago|afip|arca|anses|correo argentino|brubank|ual[aá]|naranja)", re.I), "Menciona una entidad financiera o institución"),
    ("premio", 2, re.compile(r"(premio|ganaste|ganador|gratis|\d+ ?gb|sorteo)", re.I), "Ofrece un premio o beneficio inesperado"),
    ("dinero", 2, re.compile(r"(transfer(?:encia|ime|ir|í)?|dep[oó]sit(?:á|ar|o)|\bcbu\b|se[nñ]a\b|prest[aá]me|enviame (?:dinero|plata)|mandame (?:dinero|plata)|pago por adelantado)", re.I), "Pide dinero o una transferencia"),
    ("familiar", 2, re.compile(r"(n[uú]mero nuevo|cambi[eé] de (celular|n[uú]mero|tel[eé]fono)|hola (mam[aá]|pap[aá]|hijo|hija))", re.I), "Se hace pasar por un familiar"),
    ("compras", 1, re.compile(r"(marketplace|vendedor|comprador|env[ií]o|mercado ?libre)", re.I), "Habla de una compra o venta online"),
    ("laboral", 2, re.compile(r"(oferta laboral|propuesta laboral|vacante|empleo remoto|trabajo remoto|seleccionad[oa] para el puesto|pag(?:ar|á) (?:una )?(?:inscripci[oó]n|capacitaci[oó]n)|dep[oó]sito para (?:postular|ingresar)|(?=.*(?:trabajo|empleo|vacante|puesto|postulaci[oó]n))(?=.*(?:inscripci[oó]n|dep[oó]sit(?:á|ar|o))))", re.I), "Presenta una oferta laboral que requiere verificación"),
    ("paquete", 1, re.compile(r"(paquete|entrega|env[ií]o retenido|aduana|seguimiento de pedido|no se pudo entregar)", re.I), "Menciona una entrega o paquete"),
    ("correo", 2, re.compile(r"(remitente|de:|from:|adjunto|factura vencida|verific[aá] tu cuenta|cuenta bloqueada|correo electr[oó]nico)", re.I), "Puede intentar suplantar una entidad por correo"),
]

KINDS = {
    "banco": ("Posible suplantación bancaria", "Falso banco / token", "No compartas códigos ni claves. Verificá desde la app o el sitio oficial."),
    "familiar": ("Posible estafa del familiar con número nuevo", "Familiar con número nuevo", "Llamá a tu familiar al número de siempre antes de transferir dinero."),
    "premio": ("Posible premio falso", "Premios falsos", "No abras enlaces ni compartas datos para reclamar premios."),
    "compras": ("Posible estafa en una compra online", "Compras online", "Usá los canales oficiales de la plataforma y no pagues señas por adelantado."),
    "enlace": ("Enlace sospechoso", "Enlaces sospechosos", "No abras el enlace. Entrá directamente al sitio o app oficial."),
    "dinero": ("Pedido de dinero sospechoso", "Pedido de dinero", "Confirmá por otro canal quién te lo pide antes de transferir."),
    "laboral": ("Posible oferta laboral falsa", "Ofertas laborales falsas", "Desconfiá de ofertas que exigen pagos o datos sensibles. Verificá la empresa por sus canales oficiales."),
    "paquete": ("Posible aviso falso de entrega", "Enlaces sospechosos", "No pagues cargos desde enlaces recibidos. Consultá el seguimiento en el sitio oficial del correo o comercio."),
    "correo": ("Posible suplantación por correo", "Correos fraudulentos", "No abras adjuntos ni ingreses credenciales desde el enlace. Verificá el remitente y accedé por el sitio oficial."),
    "otro": ("Sin señales claras", "Otro", "No detectamos señales claras, pero eso no garantiza que sea seguro. Ante la duda, consultá por el canal oficial."),
}
ACTIONS = {"alto": "bloquear_y_denunciar", "medio": "verificar_canal_oficial", "bajo": "ante_la_duda_verificar"}
RANK = {"bajo": 0, "medio": 1, "alto": 2}


def analyze(text: str) -> dict:
    hits = [(k, w, label) for k, w, rx, label in RULES if rx.search(text)]
    domains = _suspicious_domains(text)
    if domains and not any(k == "link" for k, _, _ in hits):
        hits.append(("link", 2, "El dominio del enlace presenta características sospechosas"))
    elif domains:
        hits.append(("dominio", 2, "El dominio usa una extensión o patrón asociado a sitios sospechosos"))
    keys = {k for k, _, _ in hits}
    score = sum(w for _, w, _ in hits)
    risk = "alto" if score >= 5 else "medio" if score >= 2 else "bajo"

    if risk == "bajo":
        kind = "otro"
    elif "codigo" in keys and "banco" in keys:
        kind = "banco"
    elif "familiar" in keys:
        kind = "familiar"
    elif "laboral" in keys:
        kind = "laboral"
    elif "correo" in keys:
        kind = "correo"
    elif "paquete" in keys and ({"link", "dominio"} & keys):
        kind = "paquete"
    elif "premio" in keys:
        kind = "premio"
    elif "compras" in keys:
        kind = "compras"
    elif {"link", "dominio"} & keys:
        kind = "enlace"
    elif "dinero" in keys:
        kind = "dinero"
    else:
        kind = "otro"

    title, category, advice = KINDS[kind]
    if risk == "medio" and kind == "otro":
        title = "Mensaje para verificar"
        advice = "Verificá por un canal oficial antes de responder o compartir información."
    return {"risk": risk, "title": title, "signals": [label for _, _, label in hits],
            "advice": advice, "action": ACTIONS[risk], "category": category}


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
