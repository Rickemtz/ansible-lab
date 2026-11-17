INFO = {"node1": "Ubuntu 24", "node2": "Ubuntu 24", "node3": "Rocky 9"}
LEGACY = {"node2"}


def prepare(c):
    for n in LEGACY:
        c.node_setup(n, "echo 'version=1' > /etc/app_legacy.conf")


def check(c):
    c.require("Existe condicionales.yml", c.exists("condicionales.yml"))
    txt = c.yaml_text("condicionales.yml")
    c.check("Usas when en el playbook", "when" in txt)
    c.check("Usas register en el playbook", "register" in txt)
    c.check("node1: vim instalado (apt)", c.node_ok("node1", "dpkg -s vim"))
    c.check("node2: vim instalado (apt)", c.node_ok("node2", "dpkg -s vim"))
    c.check("node3: vim-enhanced instalado (dnf)", c.node_ok("node3", "rpm -q vim-enhanced"))
    for n, exp in INFO.items():
        got = c.node_out(n, "cat /etc/info_sistema 2>/dev/null").strip()
        c.check(f"{n}: /etc/info_sistema = '{exp}'", got == exp, f"actual: {got!r}")
    for n in INFO:
        has = c.node_ok(n, "grep -qx pendiente /etc/migracion.txt")
        if n in LEGACY:
            c.check(f"{n}: tiene /etc/migracion.txt (tenía legacy)", has)
        else:
            c.check(f"{n}: NO tiene /etc/migracion.txt (no tenía legacy)",
                    not c.node_ok(n, "test -e /etc/migracion.txt"))
    c.idempotent("condicionales.yml")
