# Odoo 19: modulu bat sortzea (`akademia`)

Enpresa kudeaketa sistemak. 5.1 ariketa: Odoo 19rako `akademia` modulua hutsetik sortzea, pausoz pauso (P1-P17; P18-P20 aukerakoak).

## Edukia

```
odoo-compose/
├── docker-compose.yml     Odoo 19 eta PostgreSQL 15 (0. blokea)
└── addons/
    └── egiaztatu.py       Pausoak egiaztatzeko script-a (1. blokea)
docs/
├── Odoo19_moduluak_teoria.md   Teoria eta praktika, blokeka
├── Odoo19_tutore_prompt.md     AA tutore gisa erabiltzeko prompta
└── img/
```

`akademia` modulua `odoo-compose/addons/akademia/` karpetan sortuko da, P1 pausoan.

## Nola hasi

1. Biltegia klonatu: `git clone <biltegiaren URLa>`
2. VS Code-n, `odoo-compose` karpeta ireki.
3. `docs/Odoo19_moduluak_teoria.md` irakurri, 0. blokean hasita.

## Eguneraketak

Irakasleak materialak eguneratzen baditu: `git pull`.

## Soluzioa

Irakasleak `soluzioa` adarrean argitaratzen du, pausoz pauso, saioen arabera. Pauso bakoitza commit bat da.

- Kontsultatzeko: biltegiaren web orrian, `soluzioa` adarra, edo `git fetch` eta `git log --oneline origin/soluzioa`.
- Bi pausoren arteko aldea: `git diff P8 P9` (etiketak argitaratu badira) edo commit-en bidez.
- Blokeatuta egonez gero, eta irakasleak hala esaten badu, modulua soluzioarekin ordezkatu daiteke (**norberaren aldaketak galtzen dira**):
  `git fetch` eta gero `git checkout origin/soluzioa -- odoo-compose/addons/akademia`
=======
# ODOOMODULO