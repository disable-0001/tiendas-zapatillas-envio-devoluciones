"""Makes docs/ (the web page) from delivery_returns_spain.json: python build_site.py"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE, REPO = "https://disable-0001.github.io/tiendas-zapatillas-envio-devoluciones/", "https://github.com/disable-0001/tiendas-zapatillas-envio-devoluciones"
SHOPS = json.loads((ROOT / "delivery_returns_spain.json").read_text(encoding="utf8"))
NOTES = {
    "Balearic Islands free from 250 EUR": "Baleares: gratis desde 250 €", "9.99 EUR below 30 EUR": "9,99 € en pedidos de menos de 30 €",
    "5.99 EUR from 140 EUR": "5,99 € desde 140 €", "The Canary Islands have their own Bershka shop": "Canarias tiene su propia tienda de Bershka",
    "Canary Islands: contact the shop before you order. 2.95 EUR from 40 EUR": "Canarias: contacta con la tienda antes de pedir. 2,95 € desde 40 €",
    "Balearic Islands 9 EUR": "Baleares: 9 €", "Free with an account": "Gratis con cuenta", "0.99 EUR from 40 EUR, from 3.99 EUR below": "0,99 € desde 40 €; por debajo, desde 3,99 €",
    "Canary Islands 10 to 15 working days (Tenerife, Gran Canaria)": "Canarias: de 10 a 15 días laborables (Tenerife, Gran Canaria)",
    "3.99 EUR above 39 EUR; free above 39 EUR for items without a discount": "3,99 € por encima de 39 €; gratis por encima de 39 € en artículos sin descuento",
    "Minimum order 39 EUR": "Pedido mínimo: 39 €", "Free for full-price items, 3.99 EUR if the order holds only sale items": "Gratis en artículos sin rebaja; 3,99 € si todo el pedido está rebajado",
    "Free returns in JD shops": "Devolución gratis en las tiendas JD", "Return cost for Spain not stated": "No indica el coste de la devolución desde España",
    "Balearic Islands 5.99 EUR. Free pickup point from 29 EUR": "Baleares: 5,99 €. Punto de recogida gratis desde 29 €", "Canary Islands: cost shown at checkout": "Canarias: el coste se ve al pagar",
    "Balearic Islands 4 EUR": "Baleares: 4 €", "Free from 50 EUR for members": "Gratis desde 50 € para miembros", "Free delivery from 80 EUR is for Germany only": "El envío gratis desde 80 € es solo para Alemania",
    "Cost shown at checkout": "El coste se ve al pagar", "Free from 30 EUR with an account": "Gratis desde 30 € con cuenta",
    "Items sold by Spartoo; partner sellers set their own terms. 3.99 EUR from 39.99 EUR": "Artículos vendidos por Spartoo; los vendedores asociados tienen sus condiciones. 3,99 € desde 39,99 €",
    "Days not stated as working days": "No indica si los días son laborables", "Items sold by Sprinter; marketplace sellers set their own terms": "Artículos vendidos por Sprinter; los otros vendedores tienen sus condiciones",
    "Free for full-price items, 3.99 EUR for sale items": "Gratis en artículos sin rebaja; 3,99 € en los rebajados", "8 to 10 EUR below 200 EUR": "De 8 a 10 € en pedidos de menos de 200 €",
    "Free to a pickup point from 85 EUR": "Gratis a un punto de recogida desde 85 €",
}
esc = html.escape
PAGES = {"es": {"": "Gastos de envío", "canarias/": "Envío a Canarias", "baleares/": "Envío a Baleares"},
         "en": {"en/": "Delivery costs", "en/canary-islands/": "Canary Islands", "en/balearic-islands/": "Balearic Islands"}}
FOOT_ES = 'Hecho por <a href="https://hypeibiza.com/">HYPEIBIZA</a>, un comparador de precios de zapatillas. Puede recibir una comisión de algunas tiendas. Leímos las condiciones de cada tienda entre septiembre y diciembre de 2026. Las tarifas cambian: comprueba el total en la cesta antes de pagar. Datos: <a href="@R">CSV y JSON en GitHub</a> (CC BY 4.0). Estudio: <a href="https://hypeibiza.com/es/datos/envios-por-pais">envíos a las islas</a>.'.replace('@R', REPO)
FOOT_EN = 'Made by <a href="https://hypeibiza.com/">HYPEIBIZA</a>, a price comparison for sneakers. It can receive a commission from some shops. We read the terms of each shop between September and December 2026. Costs change: check the total in the cart before you pay. Data: <a href="@R">CSV and JSON on GitHub</a> (CC BY 4.0). Study: <a href="https://hypeibiza.com/data/delivery">delivery to the islands</a>.'.replace('@R', REPO)
l, es = "es", True  # the language of the page that we build
t = lambda spanish, english: spanish if es else english
eur = lambda v: "" if v == "" else t("gratis", "free") if v == 0 else t(f"{v:.2f}".replace(".", ",").replace(",00", "") + " €", "€" + f"{v:.2f}".replace(".00", ""))
note = lambda s: (NOTES[s["note"]] if es else re.sub(r"([\d.]+) EUR", r"€\1", s["note"]).replace("8 to €10", "€8 to €10")) if s["note"] else ""
link = lambda s: f'<a href="{s["hypeibiza_page"] if es else s["hypeibiza_page"].replace("/es/", "/")}">{esc(s["shop"])}</a>'
names = lambda rows, cost=False: ", ".join(esc(s["shop"]) + (f' ({eur(s["canary_islands_eur"])})' if cost and s["canary_islands_eur"] != "" else "") for s in rows)
pick = lambda key, *values: [s for s in SHOPS if s[key] in values]
WORD = lambda: {"yes": "sí", "no": "no", "not excluded": "no excluidas", "on request": "a consultar", "": "no lo dice"} if es else {"yes": "yes", "no": "no", "not excluded": "not excluded", "on request": "on request", "": "not stated"}
can_yes, can_no, can_none = pick("canary_islands", "yes"), pick("canary_islands", "no"), pick("canary_islands", "")
bal_yes, bal_open, bal_no, bal_none = pick("balearic_islands", "yes"), pick("balearic_islands", "not excluded"), pick("balearic_islands", "no"), pick("balearic_islands", "")


def page(path, title, description, body, script=""):
    up = "../" * path.count("/") or "./"
    nav = " ".join(f"<b>{x}</b>" if p == path else f'<a href="{up}{p}">{x}</a>' for p, x in PAGES[l].items())
    other = dict(zip(PAGES[l], PAGES["en" if es else "es"]))[path]
    nav += f' <a href="{up}{other}" lang="{"en" if es else "es"}" hreflang="{"en" if es else "es"}">{t("English", "Español")}</a>'
    alts = "\n".join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{p}">' for k, p in ((l, path), ("en" if es else "es", other), ("x-default", path if es else other)))
    out = ROOT / "docs" / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"""<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE}{path}">
{alts}
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<nav>{nav}</nav>
<main>
<h1>{esc(title)}</h1>
{body}
</main>
<footer><p>{t(FOOT_ES, FOOT_EN)}</p></footer>
{script}</body>
</html>
""", encoding="utf8", newline="\n")


def table(rows, head, cells):
    lines = "".join(f"<tr>{''.join(cells(s))}</tr>" for s in rows)
    return f'<div class="scroll"><table><thead><tr>{"".join(f"<th>{h}</th>" for h in head)}</tr></thead><tbody>{lines}</tbody></table></div>'


terms = lambda s: f'<a href="{esc(s["terms_url"])}" rel="nofollow">{t("condiciones", "terms")}</a>'

def canary_es():
    page("canarias/", "Tiendas de zapatillas que envían a Canarias",
     f"{len(can_yes)} tiendas online de zapatillas envían a Canarias y {len(can_no)} no. Lista con el coste publicado de cada tienda.",
     f"""<p><strong>{len(can_yes)} de {len(SHOPS)} tiendas dicen que envían a Canarias:</strong> {names(can_yes, True)}. Entre paréntesis, el coste del envío estándar cuando la tienda lo publica.</p>
<p><strong>{len(can_no)} tiendas no envían a Canarias:</strong> {names(can_no)}.</p>
<p>Bikila pide que contactes con la tienda antes de hacer el pedido. Las otras {len(can_none)} tiendas no nombran Canarias en las páginas que leímos.</p>
<h2>Coste del envío a Canarias</h2>
{table(sorted(can_yes, key=lambda s: (s["canary_islands_eur"] == "", s["canary_islands_eur"] or 0, s["shop"].lower())), ["Tienda", "Envío a Canarias", "Condiciones"],
       lambda s: [f"<td>{link(s)}{'<small>' + esc(note(s)) + '</small>' if 'Canar' in note(s) else ''}</td>", f'<td class="n">{eur(s["canary_islands_eur"]) or "no publicado"}</td>', f"<td>{terms(s)}</td>"])}
<h2>Antes de pagar</h2>
<p>Canarias está fuera del territorio del IVA. Pregunta a la tienda si el precio incluye el IGIC y el despacho de aduana, y quién paga la devolución.</p>""")


def canary_en():
    page("en/canary-islands/", "Sneaker shops that deliver to the Canary Islands",
     f"{len(can_yes)} online sneaker shops deliver to Tenerife, Gran Canaria and the other Canary Islands, and {len(can_no)} do not. With the published cost of each shop.",
     f"""<p><strong>{len(can_yes)} of {len(SHOPS)} shops say that they deliver to the Canary Islands:</strong> {names(can_yes, True)}. The cost of standard delivery is in brackets when the shop publishes it.</p>
<p><strong>{len(can_no)} shops do not deliver to the Canary Islands:</strong> {names(can_no)}.</p>
<p>Bikila asks you to contact the shop before you order. The other {len(can_none)} shops do not name the Canary Islands on the pages that we read.</p>
<h2>Cost of delivery to the Canary Islands</h2>
{table(sorted(can_yes, key=lambda s: (s["canary_islands_eur"] == "", s["canary_islands_eur"] or 0, s["shop"].lower())), ["Shop", "Delivery to the Canary Islands", "Terms"],
       lambda s: [f"<td>{link(s)}{'<small>' + esc(note(s)) + '</small>' if 'Canar' in note(s) else ''}</td>", f'<td class="n">{eur(s["canary_islands_eur"]) or "not published"}</td>', f"<td>{terms(s)}</td>"])}
<h2>Before you pay</h2>
<p>The Canary Islands are outside the VAT area of the EU. Ask the shop if the price includes the local tax (IGIC) and the customs fee, and who pays for a return.</p>""")


def balearic_es():
    page("baleares/", "Tiendas de zapatillas que envían a Baleares",
     f"{len(bal_yes)} tiendas online de zapatillas nombran Baleares como destino. {len(bal_no)} no envían a las islas. Lista con costes y condiciones.",
     f"""<p><strong>{len(bal_yes)} de {len(SHOPS)} tiendas nombran Baleares como destino:</strong> {names(bal_yes)}.</p>
<p><strong>{len(bal_open)} tiendas envían a España y solo excluyen Canarias, Ceuta o Melilla:</strong> {names(bal_open)}.</p>
<p><strong>{len(bal_no)} tiendas no envían a Baleares:</strong> {names(bal_no)}. Sus condiciones limitan el envío a la península. Las otras {len(bal_none)} tiendas no nombran Baleares en las páginas que leímos.</p>
<h2>Coste y condiciones</h2>
<p>El coste es el envío estándar a España. Algunas tiendas cobran más a Baleares: lo dice la nota.</p>
{table(sorted(bal_yes, key=lambda s: s["shop"].lower()), ["Tienda", "Envío", "Gratis desde", "Condiciones"],
       lambda s: [f"<td>{link(s)}{'<small>' + esc(note(s)) + '</small>' if note(s) else ''}</td>", f'<td class="n">{eur(s["delivery_eur"]) or "no publicado"}</td>', f'<td class="n">{eur(s["free_from_eur"])}</td>', f"<td>{terms(s)}</td>"])}""")


def balearic_en():
    page("en/balearic-islands/", "Sneaker shops that deliver to Mallorca, Ibiza and Menorca",
     f"{len(bal_yes)} online sneaker shops name the Balearic Islands as a destination. {len(bal_no)} do not deliver to the islands. With costs and terms.",
     f"""<p><strong>{len(bal_yes)} of {len(SHOPS)} shops name the Balearic Islands as a destination:</strong> {names(bal_yes)}.</p>
<p><strong>{len(bal_open)} shops deliver to Spain and exclude only the Canary Islands, Ceuta or Melilla:</strong> {names(bal_open)}.</p>
<p><strong>{len(bal_no)} shops do not deliver to the Balearic Islands:</strong> {names(bal_no)}. Their terms limit delivery to the mainland. The other {len(bal_none)} shops do not name the islands on the pages that we read.</p>
<h2>Cost and terms</h2>
<p>The cost is standard delivery to Spain. Some shops ask more for the Balearic Islands: the note says so.</p>
{table(sorted(bal_yes, key=lambda s: s["shop"].lower()), ["Shop", "Delivery", "Free from", "Terms"],
       lambda s: [f"<td>{link(s)}{'<small>' + esc(note(s)) + '</small>' if note(s) else ''}</td>", f'<td class="n">{eur(s["delivery_eur"]) or "not published"}</td>', f'<td class="n">{eur(s["free_from_eur"])}</td>', f"<td>{terms(s)}</td>"])}""")


def balearic(s):
    """The cost to the Balearic Islands, if the note of the shop gives one."""
    m = re.search(r"Balearic Islands ([\d.]+) EUR", s["note"])
    return m[1] if m else ""


assert sorted(s["shop"] for s in SHOPS if balearic(s)) == ["CASAS Club", "La Redoute", "Mustang"]


def table_rows():
    rows = []
    for s in sorted(SHOPS, key=lambda s: s["shop"].lower()):
        data = f'data-d="{s["delivery_eur"]}" data-f="{s["free_from_eur"]}" data-c="{s["canary_islands"]}" data-ce="{s["canary_islands_eur"]}" data-b="{s["balearic_islands"]}" data-r="{s["free_returns"]}" data-be="{balearic(s)}" data-bf="{250 if "free from 250" in s["note"] else ""}"'
        small = f"<small>{esc(note(s))}</small>" if note(s) else ""
        rows.append(f'<tr {data}><td>{link(s)}{small}</td><td class="n cost">{eur(s["delivery_eur"]) or t("no publicado", "not published")}</td><td class="n">{eur(s["free_from_eur"])}</td>'
                    f'<td class="n">{str(s["return_days"]) + t(" días", " days") if s["return_days"] else ""}{t(", gratis", ", free") if s["free_returns"] == "yes" else ""}</td><td>{WORD()[s["balearic_islands"]]}</td><td>{WORD()[s["canary_islands"]]}</td></tr>')
    return "".join(rows)


free = sorted((s for s in SHOPS if s["free_from_eur"] != "" and s["free_from_eur"] > 0), key=lambda s: s["free_from_eur"])[:6]
def main_es():
    page("", f"Gastos de envío de {len(SHOPS)} tiendas de zapatillas en España",
     f"Calcula el envío de tu pedido en {len(SHOPS)} tiendas de zapatillas: coste, envío gratis, devoluciones, Baleares y Canarias.",
     f"""<p>El envío gratis más fácil de alcanzar: {", ".join(esc(s["shop"]) + " (" + eur(s["free_from_eur"]) + ")" for s in free)}. {len(pick("free_returns", "yes"))} tiendas dan la devolución gratis. {len(can_yes)} envían a <a href="canarias/">Canarias</a> y {len(bal_yes)} nombran <a href="baleares/">Baleares</a> como destino.</p>
<form id="f" onsubmit="return false">
<label>Importe del pedido (€)<input name="total" inputmode="decimal" placeholder="80"></label>
<label>Destino<select name="to"><option value="">Península</option><option value="b">Baleares</option><option value="c">Canarias</option></select></label>
<label class="wide"><span><input type="checkbox" name="ret" style="width:auto"> Solo tiendas con devolución gratis</span></label>
</form>
<p id="n" role="status" class="note">{len(SHOPS)} tiendas</p>
<div class="scroll"><table><thead><tr><th>Tienda</th><th>Envío</th><th>Gratis desde</th><th>Devolución</th><th>Baleares</th><th>Canarias</th></tr></thead><tbody id="t">{table_rows()}</tbody></table></div>""",
     """<script>
const f = document.getElementById("f"), t = document.getElementById("t"), all = [...t.rows];
const eur = (v) => v === 0 ? "gratis" : v.toFixed(2).replace(".", ",").replace(",00", "") + " €";
function show() {
  const total = parseFloat(f.total.value.replace(",", ".")), to = f.to.value;
  const cost = new Map();
  for (const r of all) {
    const d = r.dataset, ok = (to !== "c" || d.c === "yes") && (to !== "b" || d.b === "yes" || d.b === "not excluded") && (!f.ret.checked || d.r === "yes");
    let c = to === "c" ? d.ce : d.d;
    if (to !== "c" && d.f !== "" && total >= +(to === "b" && d.bf || d.f)) c = "0";
    if (to === "b" && d.be) c = d.be;
    r.hidden = !ok; cost.set(r, c === "" ? Infinity : +c);
    r.querySelector(".cost").textContent = c === "" ? "no publicado" : eur(+c);
  }
  t.append(...[...all].sort((a, b) => (total > 0 || to ? cost.get(a) - cost.get(b) : 0) || all.indexOf(a) - all.indexOf(b)));
  document.getElementById("n").textContent = all.filter((r) => !r.hidden).length + " tiendas" + (to === "b" ? ". Si la tienda no publica un coste para Baleares, ves el de la península." : "");
}
f.addEventListener("input", show);
</script>
""")


def main_en():
    page("en/", f"Delivery costs of {len(SHOPS)} sneaker shops in Spain",
     f"Calculate the delivery cost of your order at {len(SHOPS)} sneaker shops: cost, free delivery, returns, Balearic and Canary Islands.",
     f"""<p>The lowest amounts for free delivery: {", ".join(esc(s["shop"]) + " (" + eur(s["free_from_eur"]) + ")" for s in free)}. {len(pick("free_returns", "yes"))} shops give free returns. {len(can_yes)} deliver to the <a href="canary-islands/">Canary Islands</a>, and {len(bal_yes)} name the <a href="balearic-islands/">Balearic Islands</a> as a destination.</p>
<form id="f" onsubmit="return false">
<label>Order total (€)<input name="total" inputmode="decimal" placeholder="80"></label>
<label>Destination<select name="to"><option value="">Mainland Spain</option><option value="b">Balearic Islands</option><option value="c">Canary Islands</option></select></label>
<label class="wide"><span><input type="checkbox" name="ret" style="width:auto"> Only shops with free returns</span></label>
</form>
<p id="n" role="status" class="note">{len(SHOPS)} shops</p>
<div class="scroll"><table><thead><tr><th>Shop</th><th>Delivery</th><th>Free from</th><th>Returns</th><th>Balearic Islands</th><th>Canary Islands</th></tr></thead><tbody id="t">{table_rows()}</tbody></table></div>""",
     """<script>
const f = document.getElementById("f"), t = document.getElementById("t"), all = [...t.rows];
const eur = (v) => v === 0 ? "free" : "€" + v.toFixed(2).replace(".00", "");
function show() {
  const total = parseFloat(f.total.value.replace(",", ".")), to = f.to.value;
  const cost = new Map();
  for (const r of all) {
    const d = r.dataset, ok = (to !== "c" || d.c === "yes") && (to !== "b" || d.b === "yes" || d.b === "not excluded") && (!f.ret.checked || d.r === "yes");
    let c = to === "c" ? d.ce : d.d;
    if (to !== "c" && d.f !== "" && total >= +(to === "b" && d.bf || d.f)) c = "0";
    if (to === "b" && d.be) c = d.be;
    r.hidden = !ok; cost.set(r, c === "" ? Infinity : +c);
    r.querySelector(".cost").textContent = c === "" ? "not published" : eur(+c);
  }
  t.append(...[...all].sort((a, b) => (total > 0 || to ? cost.get(a) - cost.get(b) : 0) || all.indexOf(a) - all.indexOf(b)));
  document.getElementById("n").textContent = all.filter((r) => !r.hidden).length + " shops" + (to === "b" ? ". If the shop publishes no cost for the Balearic Islands, you see the cost for the mainland." : "");
}
f.addEventListener("input", show);
</script>
""")


canary_es(), balearic_es(), main_es()
l, es = "en", False
canary_en(), balearic_en(), main_en()
(ROOT / "docs/sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc></url>\n" for x in PAGES.values() for p in x) + "</urlset>\n", encoding="utf8", newline="\n")
(ROOT / "docs/.nojekyll").touch()

readme = (ROOT / "README.md").read_text(encoding="utf8")  # the page and the README must give the same lists
for text in (names(can_no), names(bal_yes), names(bal_open), names(bal_no)):
    assert html.unescape(text) in readme, text
assert re.search(r"\*\*Sí, %d tiendas\*\*" % len(can_yes), readme)
print("ok")
