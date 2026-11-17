Comandos (el `secretos.yml` de abajo se muestra **antes** de cifrarlo):

```
echo 'MiClaveVault' > .vault_pass && chmod 600 .vault_pass
ansible-vault encrypt secretos.yml --vault-password-file .vault_pass
ansible-playbook app.yml --vault-password-file .vault_pass
```
