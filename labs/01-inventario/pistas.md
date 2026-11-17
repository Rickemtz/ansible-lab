Los grupos van entre corchetes y debajo cada host en su propia línea:

```
[web]
node1 ansible_host=...
```
---
Para el grupo de grupos usa el sufijo `:children` y lista los **grupos** (no los hosts):

```
[produccion:children]
web
db
```
---
Revisa tu trabajo con `ansible-inventory --graph`. Deberías ver `@produccion` con `@web` y `@db` dentro.
