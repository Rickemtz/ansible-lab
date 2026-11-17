import json

NODES = ["node1", "node2", "node3"]
ROL = {"node1": "web", "node2": "web", "node3": "base_de_datos"}


def check(c):
    c.require("Existe usuarios.yml", c.exists("usuarios.yml"))
    rc, out = c.run(["ansible-inventory", "--host", "node1"])
    hv = json.loads(out[out.index("{"):]) if rc == 0 else {}
    c.check("group_vars/all.yml define usuarios = [ana, luis, marta]",
            hv.get("usuarios") == ["ana", "luis", "marta"], f"valor: {hv.get('usuarios')}")
    c.check("El playbook usa la variable (no los nombres escritos a mano)",
            "marta" not in c.yaml_text("usuarios.yml") and "usuarios" in c.yaml_text("usuarios.yml"))
    c.check("Existe host_vars/node3.yml", c.exists("host_vars/node3.yml") or c.exists("host_vars/node3.yaml"))
    for n in NODES:
        print(f"  {n}")
        for u in ("ana", "luis", "marta"):
            sh = c.node_out(n, f"getent passwd {u} | cut -d: -f7")
            c.check(f"  usuario {u} con /bin/bash", sh == "/bin/bash", f"shell: {sh or 'no existe'}")
        rol = c.node_out(n, "cat /etc/rol_servidor 2>/dev/null").strip()
        c.check(f"  /etc/rol_servidor = {ROL[n]}", rol == ROL[n], f"actual: {rol!r}")
        msg = c.node_out(n, "cat /tmp/mensaje.txt 2>/dev/null").strip()
        c.check("  /tmp/mensaje.txt = aprendiendo-ansible (ganó -e)", msg == "aprendiendo-ansible", f"actual: {msg!r}")
    c.idempotent("usuarios.yml", "-e", "mensaje=aprendiendo-ansible")
