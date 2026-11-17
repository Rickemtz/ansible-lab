La forma más fácil: escribe `secretos.yml` en texto plano y luego cífralo:

```
ansible-vault encrypt secretos.yml --vault-password-file .vault_pass
```
---
El contenido del archivo se puede generar con `copy` y `content` multilínea:

```
      ansible.builtin.copy:
        content: |
          usuario=app
          password={{ db_password }}
          token={{ api_token }}
        dest: /etc/miapp/db.conf
        owner: root
        mode: "0600"
      no_log: true
```
---
`no_log: true` va al nivel de la task (alineado con `name:`), no dentro del módulo.
