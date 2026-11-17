import os
import re


def _val(text, key):
    m = re.search(rf"^{key}:\s*['\"]?(.*?)['\"]?\s*$", text, re.M)
    return m.group(1) if m else None


def check(c):
    c.require("Existe .vault_pass", c.exists(".vault_pass"))
    mode = oct(os.stat(c.path(".vault_pass")).st_mode & 0o777)
    c.check(".vault_pass tiene permisos 600", mode == "0o600", f"permisos: {mode[2:]}")
    c.require("Existe secretos.yml", c.exists("secretos.yml"))
    c.require("secretos.yml está cifrado con Vault", c.read("secretos.yml").startswith("$ANSIBLE_VAULT"),
              "el archivo está en texto plano: ansible-vault encrypt secretos.yml")
    rc, plain = c.run(["ansible-vault", "view", "secretos.yml", "--vault-password-file", ".vault_pass"])
    c.require("Se puede descifrar con .vault_pass", rc == 0, plain[-400:])
    pw, tok = _val(plain, "db_password"), _val(plain, "api_token")
    c.check("secretos.yml define db_password y api_token", pw and tok)
    c.require("Existe app.yml", c.exists("app.yml"))
    txt = c.yaml_text("app.yml")
    c.check("app.yml usa vars_files", "vars_files" in txt)
    c.check("app.yml usa no_log", re.search(r"no_log:\s*(true|yes|True)", txt))
    c.check("El secreto no está escrito en app.yml", pw and pw not in c.read("app.yml"))
    conf = c.node_out("node3", "cat /etc/miapp/db.conf 2>/dev/null")
    c.check("node3: /etc/miapp/db.conf tiene usuario, password y token correctos",
            conf.splitlines() == ["usuario=app", f"password={pw}", f"token={tok}"],
            "contenido actual:\n" + (conf or "(no existe)"))
    st = c.node_out("node3", "stat -c '%U %a' /etc/miapp/db.conf 2>/dev/null")
    c.check("node3: db.conf es de root con permisos 600", st == "root 600", f"actual: {st}")
    c.check("node1/node2 no tienen el archivo (solo grupo db)",
            not c.node_ok("node1", "test -e /etc/miapp/db.conf"))
    rc, out = c.playbook("app.yml", "--vault-password-file", ".vault_pass", "-v")
    c.check("El secreto no aparece en la salida del playbook", pw and pw not in out)
    c.idempotent("app.yml", "--vault-password-file", ".vault_pass")
