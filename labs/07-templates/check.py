import re

IPS = {"node1": "172.30.0.11", "node2": "172.30.0.12", "node3": "172.30.0.13"}


def check(c):
    c.require("Existe templates/motd.j2", c.exists("templates/motd.j2"))
    c.require("Existe motd.yml", c.exists("motd.yml"))
    tpl = c.read("templates/motd.j2")
    c.check("La plantilla usa un bucle {% for %}", re.search(r"{%-?\s*for\b", tpl))
    c.check("La plantilla usa un condicional {% if %}", re.search(r"{%-?\s*if\b", tpl))
    c.check("Las IPs no están escritas a mano en la plantilla", "172.30" not in tpl)
    c.check("motd.yml usa el módulo template", "template" in c.yaml_text("motd.yml"))
    for n, ip in IPS.items():
        motd = c.node_out(n, "cat /etc/motd 2>/dev/null")
        lines = [l.rstrip() for l in motd.splitlines()]
        distro = r"Ubuntu 24\.04(\.\d+)?" if n != "node3" else r"Rocky 9\.\d+"
        rol = "WEB" if n != "node3" else "DB"
        pattern = [rf"=== Bienvenido a {n} ===", rf"IP: {re.escape(ip)}", rf"Sistema: {distro}",
                   rf"Rol: {rol}", "Servicios:", " - ssh", " - monitoreo", " - backups",
                   r"Contacto: admin@ejemplo\.local"]
        ok = len(lines) == len(pattern) and all(re.fullmatch(p, l) for p, l in zip(pattern, lines))
        c.check(f"{n}: /etc/motd tiene el formato exacto", ok, "contenido actual:\n" + (motd or "(vacío)"))
    c.idempotent("motd.yml")
