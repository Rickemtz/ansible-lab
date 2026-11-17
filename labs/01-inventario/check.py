import json

IPS = {"node1": "172.30.0.11", "node2": "172.30.0.12", "node3": "172.30.0.13"}


def check(c):
    c.require("Existe inventory.ini", c.exists("inventory.ini"))
    rc, out = c.run(["ansible-inventory", "--list"])
    c.require("El inventario es válido", rc == 0, out[-800:])
    inv = json.loads(out[out.index("{"):])
    hosts = lambda g: set(inv.get(g, {}).get("hosts", []))
    c.check("El grupo web tiene node1 y node2", hosts("web") == {"node1", "node2"}, f"tiene: {sorted(hosts('web'))}")
    c.check("El grupo db tiene node3", hosts("db") == {"node3"}, f"tiene: {sorted(hosts('db'))}")
    ch = set(inv.get("produccion", {}).get("children", []))
    c.check("produccion contiene los grupos web y db", {"web", "db"} <= ch, f"children: {sorted(ch)}")
    hv = inv.get("_meta", {}).get("hostvars", {})
    bad = [h for h, ip in IPS.items() if hv.get(h, {}).get("ansible_host") != ip]
    c.check("Cada host tiene su ansible_host correcto", not bad, f"revisa: {', '.join(bad)}")
    rc, out = c.run(["ansible", "all", "-m", "ping"])
    c.check("ansible all -m ping responde pong en los 3 nodos", rc == 0 and out.count("SUCCESS") == 3, out[-800:])
