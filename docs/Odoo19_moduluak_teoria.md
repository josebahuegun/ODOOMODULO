# Odoo 19 moduluak garatzen: teoria eta praktika, blokeka

> **Dokumentu hau Odoo 19.0rako da.**

## Nola erabili dokumentu hau

Dokumentua **bloketan** antolatuta dago. Bloke bakoitzak egitura bera du:

1. **Zer ikasiko da**: blokearen helburua.
2. **Teoria**: kontzeptuak, labur eta adibideekin.
3. **Praktika**: `akademia` moduluaren pausoak, kodearekin. 
4. **Egiaztatu**: Odoo-n zer ikusi behar den pauso bakoitzaren ondoren.
5. **Galderak**: ulertu dena egiaztatzeko galderak.

Bloke batzuek (adibidez 1.ak) teoria eta praktika **txandakatzen** dituzte: lehenengo zerbait egin, gero azaldu, eta gero berriro egin. Kasu horietan, dokumentuaren ordena jarraitzen da.

Blokeak ordenan egiten dira: bakoitzak aurrekoaren emaitza behar du. **6. blokean ez dago koderik**: aurreko blokeetan ikasitakoa aplikatu behar da.

- **Kontsultatzeko**: aurkibidean bloke bakoitzaren teoria-atalak daude. Erroreak eta bertsio zaharretako kodea eranskinetan daude.
- **AA bati galderak egiteko**: fitxategi hau txatera igotzen da, eta galdera esaldi honekin hasten da:

  ```
  Erantzun erantsitako dokumentuan oinarrituta (Odoo 19). Dokumentuan ez badago,
  esan argi eta garbi, eta ez erabili Odoo-ren bertsio zaharretako sintaxirik.
  Galdera: ...
  ```

- **Zerbait ez dabilenean**: Odoo-k esaten du non dagoen arazoa. AAri galdetu aurretik, ikus [Zerbait ez dabilenean](#zerbait-ez-dabilenean).
- **AA tutore gisa erabiltzeko**: `Odoo19_tutore_prompt.md` prompt-a erabiltzen da, dokumentu hau erantsita. AAk blokez bloke gidatzen du: teoria → praktika → egiaztapena → galderak.
- **Praktikak egiaztatzeko**: `egiaztatu.py` script-ak P1–P17 pausoak egiaztatzen ditu, eta pauso bakoitzean zer falta den esaten du, kodea eman gabe. Bloke bakoitzaren praktikaren amaieran exekutatzen da (ikus [Egiaztatu automatikoki](#egiaztatu-automatikoki-egiaztatupy)). 5.1 ariketarako (`akademia`) bakarrik da, eta dokumentu honetako izenak zehatz-mehatz erabili behar dira (ereduak, eremuak, IDak).

## Aurkibidea

- [0. blokea: Garapen ingurunea](#0-blokea-garapen-ingurunea)
- [1. blokea: Modulu bat sortu](#1-blokea-modulu-bat-sortu) (P1)
- [2. blokea: Eredua eta segurtasuna](#2-blokea-eredua-eta-segurtasuna) (P2)
- [3. blokea: Datu-fitxategiak](#3-blokea-datu-fitxategiak) (P3)
- [4. blokea: Ekintzak eta menuak](#4-blokea-ekintzak-eta-menuak) (P4)
- [5. blokea: Bistak](#5-blokea-bistak) (P5–P7)
- [6. blokea: Errepasoa, Saioa eredua](#6-blokea-errepasoa-saioa-eredua) (P8)
- [7. blokea: Ereduen arteko erlazioak](#7-blokea-ereduen-arteko-erlazioak) (P9–P11)
- [8. blokea: Herentzia](#8-blokea-herentzia) (P12)
- [9. blokea: Domeinuak](#9-blokea-domeinuak) (P13–P14)
- [10. blokea: Kalkulatutako eremuak eta aurrezarritako balioak](#10-blokea-kalkulatutako-eremuak-eta-aurrezarritako-balioak) (P15–P16)
- [11. blokea: Egoerak eta botoiak](#11-blokea-egoerak-eta-botoiak) (P17)
- [12. blokea (aukerakoa): Web kontrolatzaileak](#12-blokea-aukerakoa-web-kontrolatzaileak) (P18–P20)
- [Eranskinak](#eranskinak): ohiko erroreak, bertsio zaharretako kodea

---

## 0. blokea: Garapen ingurunea

### 0.1 Zer ikasiko da

Odoo eta PostgreSQL Docker-en martxan jartzea, kodea VS Code-n editatzeko prestatzea eta, behar izanez gero, aurreko datu-basea ingurune berrira ekartzea.

### 0.2 Teoria

Odoo eta PostgreSQL Docker edukiontzietan exekutatuko dira, eta kodea mahaigaineko edozein editorerekin aldatu daiteke (VS Code).

#### Karpeten egitura

```
odoo-compose/
├── addons/                 ← moduluak hemen
│   └── akademia/
└── docker-compose.yml
```

#### `docker-compose.yml`

```yaml
services:
  web:
    image: odoo:19.0
    # command: -- -d DATU_BASEAREN_IZENA -u akademia
    depends_on:
      - db-odoo
    ports:
      - "8069:8069"
    environment:
      - HOST=db-odoo
      - USER=odoo
      - PASSWORD=odoo
    volumes:
      - odoo-web-data:/var/lib/odoo
      - ./addons:/mnt/extra-addons

  db-odoo:
    image: postgres:15
    ports:
      - "5434:5432"
    environment:
      - POSTGRES_DB=postgres
      - POSTGRES_PASSWORD=odoo
      - POSTGRES_USER=odoo
    volumes:
      - odoo-db-data:/var/lib/postgresql/data

volumes:
  odoo-web-data:
  odoo-db-data:
```

- `./addons:/mnt/extra-addons`: ordenagailuko `addons` karpeta eta edukiontziko `/mnt/extra-addons` karpeta **lotuta daude**. VS Code-n editatzen dena Odoo-k zuzenean ikusten du. Odoo-k karpeta horretan bilatzen ditu modulu gehigarriak.
- `# command: ...`: iruzkinduta dago (`#`), eta oraingoz ez du ezer egiten. Datu-basea sortu edo leheneratu ondoren aktibatuko da ([0.3, 6. urratsa](#lehen-aldiz-urratsez-urrats)).
- `odoo-web-data` eta `odoo-db-data`: **izena duten bolumenak**. Edukiontziak ezabatzean ere datuak gordetzen dituzte. Lehenengoak Odoo-ren fitxategiak gordetzen ditu (eranskinak, irudiak), eta bigarrenak datu-basea.

#### Docker komandoak

Exekutatu `docker-compose.yml` dagoen karpetatik:

| Komandoa | Zertarako |
|---|---|
| `docker compose up -d` | Edukiontziak abiarazi, atzeko planoan |
| `docker compose restart web` | Odoo berrabiarazi eta `akademia` eguneratu (Python edo manifestua aldatu ondoren) |
| `docker compose logs -f web` | Odoo-ren logak zuzenean ikusi (erroreak) |
| `docker compose exec web bash` | Odoo edukiontzian terminal bat ireki |
| `docker compose down` | Edukiontziak gelditu eta ezabatu (datuak bolumenetan geratzen dira) |

`Failed to connect to the docker API` errorea agertzen bada, Docker Desktop ez dago martxan.

### 0.3 Praktika

#### Hasi baino lehen: aurreko datu-basearen babeskopia

Lehendik erabilitako datu-basea ingurune berrira eraman daiteke. Bertsioak errespetatu behar dira. Horretarako, Odoo-ren interfazetik babeskopia bat egin eta ingurune berrian leheneratu behar da. Babeskopia ingurune berria abiarazi **aurretik** egiten da; leheneratzea [2.45 ataleko](#lehen-aldiz-urratsez-urrats) 5. urratsean.

> **Garrantzitsua:** Babeskopia egin ondoren, **gelditu edukiontzi zaharrak**. 

Aurreko ebaluazioan erabilitako datu basea erabiltzeko jarraitu beharreko pausuak:

1. Docker Desktop-en, *Containers* atalean, abiarazi edukiontzi zaharrak (*Start*): lehenengo PostgreSQL-ena, gero Odoo-rena.
2. Ireki Odoo-ren datu-baseen kudeatzailea: `http://localhost:8069/web/database/manager` (edo saioa hasteko pantailako **Manage Databases** esteka).
3. Datu-basearen ondoan, **Backup**:
   - *Master Password*: datu-basea sortzean jarritakoa: **`2paag2-odoo`**.
   - *Backup Format*: **zip**.
   - *Include filestore*: markatuta (eranskinak eta irudiak barne).
   - **Backup**. `.zip` fitxategi bat deskargatzen da. Gorde leku seguru batean.
4. Docker Desktop-en, **gelditu** edukiontzi zaharrak (*Stop*). Ingurune berriak 8069 portuan exekutatuko da.

> Babeskopiak **bertsio nagusi berdinean** bakarrik balio du (19 → 19). Datu-baseak Enterprise moduluak baditu, ez du funtzionatuko Community irudian.

#### Lehen aldiz: urratsez urrats

1. **Abiarazi Docker Desktop**, eta itxaron behean "Engine running" agertu arte. Lehendik odoo edukiontzirik martxan badago, gelditu.
2. **Ireki proiektua VS Code-n**: *File* → *Open Folder* → aukeratu `odoo-compose` karpeta (`docker-compose.yml` duena). Ireki **karpeta osoa**, ez `addons` bakarrik: horrela fitxategi-zuhaitza eta terminala leku berean daude.
3. **Ireki terminala VS Code-n**: *Terminal* → *New Terminal*. Terminala zuzenean `odoo-compose` karpetan irekitzen da, eta hor exekutatu behar dira `docker compose` komando guztiak.
4. **Abiarazi edukiontziak**:

   ```bash
   docker compose up -d
   ```

   Lehenengo aldian irudiak deskargatzen ditu (minutu batzuk). Egiaztatzeko: `docker compose ps` komandoak bi edukiontzi erakutsi behar ditu, `running` egoeran.
5. **Datu-basea**. Bi aukera:
   - **Aurreko datu-basea leheneratu** ([babeskopia atalean](#hasi-baino-lehen-aurreko-datu-basearen-babeskopia) babeskopia egin bada). Ez da berririk sortu behar:
     1. Ireki `http://localhost:8069/web/database/manager` → **Restore Database**:
        - *Master Password*: `2paag3-odoo` (ingurune berrian oraindik beste bat jarri ez bada).
        - *File*: deskargatutako `.zip` fitxategia.
        - *Database Name*: zaharraren izen bera (edo beste bat).
        - *Neutralize*: **markatu gabe**.
        - Aukeratu **This database was moved** (zaharra ez da gehiago erabiliko).
        - **Continue**. Minutu batzuk behar ditzake.
     2. Sartu aurreko erabiltzaile eta pasahitzarekin. **Egiaztatu:** aurreko ariketetako datuak (kontaktuak, produktuak, instalatutako aplikazioak) ikusten direla.
   - **Datu-base berria sortu**: ireki `http://localhost:8069`, eta bete *Master Password*, *Database Name*, *Email* (erabiltzaile-izena izango da) eta *Password*. **Ez markatu *Demo data***: moduluaren datuak `data/` karpetatik kargatuko dira.
6. **Abiaraztean modulua eguneratzeko konfigurazioa**: `docker-compose.yml` fitxategian, `web` zerbitzuan, `command` lerroa aktibatu: kendu hasierako `#` ikurra, eta ordezkatu `DATU_BASEAREN_IZENA` 5. urratseko izenarekin. Adibidez, datu-basearen izena `odoo` bada:

```yaml
  web:
    image: odoo:19.0
    command: -- -d odoo -u akademia
```

> Lerroa datu-basea sortu **ondoren** aktibatzen da. Aurretik aktibatuz gero, Odoo-k datu-basea automatikoki sortuko luke, formulariorik gabe: `admin`/`admin` erabiltzailearekin, ingelesez, herrialderik gabe eta dolarretan.

- `-d DATU_BASEAREN_IZENA`: zein datu-base erabiltzen den.
- `-u akademia`: Odoo abiarazten den bakoitzean, geroago sortuko dugun `akademia` modulua eguneratzen du (Odooko interfazetik aplikazioan *Upgrade*-k egitea bezala da). Modulua oraindik instalatuta ez badago, ez du ezer egiten.
- Horri esker, `docker compose restart web` egitean, Python kodea berriro kargatzen da **eta** modulua eguneratzen da Odoon. 


   Gorde, eta exekutatu `docker compose up -d`. `restart`-ek ez du `docker-compose.yml` berriro irakurtzen; `up -d`-k edukiontzia berriro sortzen du konfigurazio berriarekin. Datuak bolumenetan daude, eta ez dira galtzen.

**Egiaztatu:** `http://localhost:8069` helbidean Odoo-ren saio-hasiera agertzen da, eta saioa hasi daiteke (aurreko datu-basearekin edo berriarekin), 6. urratseko aldaketaren ondoren ere.

### 0.4 Galderak

1. Zer gertatzen da `addons/` karpetan fitxategi bat editatzean: edukiontzira kopiatu behar da, ala Odoo-k zuzenean ikusten du? Zergatik?
2. Zergatik gelditu behar dira edukiontzi zaharrak ingurune berria abiarazi aurretik?

---

## 1. blokea: Modulu bat sortu

### 1.1 Zer ikasiko da

Odoo modulu bat zer den, `scaffold` komandoarekin eskeleto bat sortzea, haren adibidea martxan jartzea, manifestua egokitzea, modulua Odoo-n instalatzea eta, azkenik, modulua garbitzea. Lan-fluxua ere ikasiko da: zer egin fitxategi mota bakoitza aldatzean.

### 1.2 Teoria: zer da Odoo modulu bat

Odoo-n, funtzionalitate guztiak **modulu** gisa paketatzen dira. Modulu batek negozio-logika berria gehi diezaioke sistemari, adibidez ikastaroak kudeatzeko aplikazio bat. Lehendik dagoen logika ere alda diezaioke, adibidez kontaktuei eremu berri bat gehituz.

Modulu batek osagai hauek izan ditzake:

| Osagaia | Zer da | Fitxategi mota |
|---|---|---|
| **Ereduak** (negozio-objektuak) | Datuen egitura: Odoo-k datu-baseko taula bihurtzen ditu | Python (`.py`) |
| **Datu-fitxategiak** | Bistak, menuak, ekintzak, baimenak, hasierako datuak | XML, CSV |
| **Web kontroladoreak** | Nabigatzailearen eskaerei erantzuten diete (web orriak, APIak) | Python |
| **Web datu estatikoak** | Irudiak, CSS, JavaScript | `static/` karpetan |

Oinarrizko modulu batek lehenengo biak bakarrik behar ditu.

### 1.3 Praktika: modulua sortu

#### P1.a Eskeletoa sortu: `scaffold`

Odoo-k komando bat dauka modulu baten oinarrizko egitura sortzeko. Edukiontzi barruan exekutatu behar da. Horretarako, ireki terminala docker-compose karpetan (nahi izanez gero, VS Code-n ireki karpeta eta ireki VS Code-ko terminala) eta exekutatu ondorengo komandoak:

```bash
docker compose exec web bash
cd /mnt/extra-addons
odoo scaffold akademia .
exit
```

`odoo scaffold akademia .` komandoarekin, akademia modulua uneko direktorioan sortzeko eskatzen da. Docker-eko `/mnt/extra-addons` eta `addons/akademia/` karpeta lotuta daudenez, akademia karpeta agertuko da karpeta horretan. Bertako fitxategiek modulu baten adibidea jasotzen dute, iruzkinduta.

> Edukiontziko terminala irekitzeko **alternatiba Docker Desktop-ekin**: *Containers* → zabaldu proiektua → `web` edukiontzia → *Exec* fitxa. Edukiontziaren terminal bat irekitzen du, `docker compose exec web bash` komandoaren baliokidea.

**Egiaztatu:** VS Code-ko fitxategi-zuhaitzean `addons/akademia/` karpeta agertzen da, `scaffold`-aren egiturarekin ([Kontsultatu egitura 1.4 atalean](#scaffold-ak-sortutako-egitura)).

### 1.4 Teoria: moduluaren egitura eta adibide-kodea

#### `scaffold`-ak sortutako egitura

P1.a pausoan sortutako `addons/akademia/` karpetak egitura hau du:

```
akademia/
├── __init__.py              ← Python paketea: zein fitxategi inportatu
├── __manifest__.py          ← moduluaren deskribapena
├── controllers/
│   ├── __init__.py
│   └── controllers.py       ← kontrolatzaileak
├── demo/
│   └── demo.xml
├── models/
│   ├── __init__.py
│   └── models.py            ← ereduak
├── security/
│   └── ir.model.access.csv  ← sarbide-baimenak
└── views/
    ├── templates.xml        ← txantiloiak
    └── views.xml            ← bistak, ekintzak, menuak
```

#### `__init__.py`: Python inportazioak

Modulu bat **Python pakete** bat da. Odoo-k moduluaren `__init__.py` exekutatzen du, eta hark esaten du zein fitxategi kargatu. `scaffold`-ak hiru `__init__.py` sortzen ditu:

```python
# akademia/__init__.py
from . import controllers   # controllers/ karpeta (bere __init__.py exekutatzen da)
from . import models        # models/ karpeta (bere __init__.py exekutatzen da)
```

```python
# akademia/models/__init__.py
from . import models        # models/models.py fitxategia
```

```python
# akademia/controllers/__init__.py
from . import controllers   # controllers/controllers.py fitxategia
```

Katea beti berdina da: moduluaren `__init__.py` → karpetaren `__init__.py` → `.py` fitxategia. Python fitxategi berri bat sortzen denean (adibidez, `models/akademia_ikastaroa.py`), dagokion `__init__.py` fitxategian inportatu behar da.

**Python fitxategi bat inportatzen ez bada, Odoo-k ez du ikusten.** Oso ohiko errorea da.

#### Fitxategien izenak

`scaffold`-ak izen orokorrak erabiltzen ditu (`models.py`, `views.xml`). Odoo-ren [kode-gidak](https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html) eredu bakoitzeko fitxategi bat gomendatzen du, ereduaren izen osoarekin (puntuak azpimarra bihurtuta). Modulu honek konbentzio hori jarraitzen du:

| Zer | Izena | Adibidea (`akademia.ikastaroa` eredua) |
|---|---|---|
| Eredua | `models/<eredua>.py` | `models/akademia_ikastaroa.py` |
| Bistak, ekintzak, menuak | `views/<eredua>_views.xml` | `views/akademia_ikastaroa_views.xml` |
| Datuak | `data/<eredua>_data.xml` | `data/akademia_ikastaroa_data.xml` |

Heredatutako ereduek ere izen bera jarraitzen dute: `res.partner` → `models/res_partner.py` eta `views/res_partner_views.xml`.

#### `scaffold`-aren adibide-kodea

`scaffold`-ak sortutako fitxategi gehienek **iruzkinduta dagoen adibide-kodea** dute: Python-en `#` ikurrarekin hasten diren lerroak, eta XMLn `<!--` eta `-->` artean dagoena. Iruzkinduta dagoen kodea ez da exekutatzen. Iruzkinak kenduz gero, adibide oso bat lortzen da, eta modulu batek behar dituen elementuak ikusten dira:

| Fitxategia | Adibide-kodea | Iruzkinak kenduz gero |
|---|---|---|
| `models/models.py` | `akademia.akademia` eredua: `name`, `value`, `value2` (kalkulatua) eta `description` eremuak | Odoo-k datu-baseko taula bat sortzen du |
| `__manifest__.py` | `'security/ir.model.access.csv'` lerroa | Ereduaren sarbide-baimenak kargatzen dira |
| `security/ir.model.access.csv` | Iruzkinik gabe dago | Ereduari irakurri, idatzi, sortu eta ezabatzeko baimena ematen dio |
| `views/views.xml` | Zerrenda bista, leiho-ekintza, *server action* bat eta menuak | Menuak agertzen dira, eta zerrenda irekitzen da |
| `controllers/controllers.py` | Web kontrolatzaile bat | 1.–11. blokeetan ez da behar. 12. blokean (aukerakoa) berriro sortzen da |
| `demo/demo.xml` | Demo datuak | Datu-basea *Demo data*-rekin sortu bada bakarrik kargatzen dira |

**Kontuz `views.xml` fitxategiarekin:** *Server to list* menuak bi elementu aipatzen ditu: *server action*-a (`action="akademia.action_server"`) eta *Menu 2* (`parent="akademia.menu_2"`). Menuaren iruzkina kenduz gero, baina haiena ez, errore hau agertzen da: `External ID not found in the system: akademia.action_server`. Alderantziz ez da arazorik: ekintza edo *Menu 2* iruzkinik gabe egon daitezke menu hori gabe. Ariketa honetan hirurak iruzkinduta uzten dira.

### 1.5 Teoria: manifestua

#### `__manifest__.py`: moduluaren "NAN"-a

`scaffold`-ak sortutako manifestua:

```python
{
    'name': "akademia",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
```

| Gakoa | Esanahia |
|---|---|
| `name`, `summary`, `description` | *Apps* atalean erakusten den informazioa |
| `version` | Konbentzioa: `<Odoo bertsioa>.<moduluaren bertsioa>`, adibidez `19.0.1.0.0` |
| `license` | Ez badago, Odoo-k abisua ematen du eta `LGPL-3` hartzen du |
| `depends` | Lehenago instalatuta egon behar duten moduluak. `base` beti egon behar da |
| `data` | Beti kargatzen diren XML/CSV fitxategiak. **Azaltzen diren ordenan** kargatzen dira |
| `demo` | Datu-basea demo datuekin sortu bada bakarrik kargatzen diren fitxategiak |
| `application` | `True` bada, aplikazio gisa markatzen da, eta *Apps* ataleko "Apps/Aplicaciones" iragazkian agertzen da |

**Manifestuan `data` atalean fitxategiak nola ordenatu garrantzitsua da**: fitxategi batek beste batean definitutako zerbait aipatzen badu, bigarrenak lehenago egon behar du. Ohiko ordena: segurtasuna → bistak eta menuak → datuak.

`scaffold`-aren manifestuan kontuan hartzekoak:

- `'version': '0.1'`: funtzionatuko du, baina Odoo 19ren konbentzioa `'19.0.1.0.0'` da.
- `license` gakoa falta da: Odoo-k abisua ematen du logean eta LGPL-3 ezartzen dio lehenespenez. `'license': 'LGPL-3'` gehitu daiteke.
- `security/ir.model.access.csv` iruzkinduta dago: eredu (model) bat sortzen denean iruzkina kendu behar da ([2. blokea](#segurtasuna-sarbide-baimenak)).
- `'application'` gakoa ez dago: gako gabe, modulua ez da *Apps* ataleko "Apps/Aplicaciones" iragazkiarekin agertzen (menuak, ordea, agertzen dira).

Praktikan ([P1.c](#p1c-manifestua-egokitu)) manifestua `akademia` moduluarentzat egokituko da.

### 1.6 Praktika: adibidea martxan jarri eta lehen aldiz instalatu

#### P1.b Kendu beharreko iruzkinak identifikatu eta kendu

Helburua: `scaffold`-aren adibidea martxan jartzea, Odoo-n menu bat eta zerrenda bat ikusteko.

1. `models/models.py`: kendu `# ` ikurra **eta ondoko espazioa** lerro **guztietatik** (VS Code-n: hautatu lerroak eta `Ctrl + ç`), lehenengo `from odoo import ...` lerroa barne. Espazioa ere kendu behar da: bestela `from` lerroa espazio batekin hasiko litzateke, eta `IndentationError` agertuko litzateke (VS Code-ko laster-teklek automatikoki kentzen dute).
2. `views/views.xml`: kendu `<!--` eta `-->` bloke hauetatik:
   - *explicit list view definition* (zerrenda bista)
   - *actions opening views on models* (`akademia.action_window`)
   - *Top menu item* (`akademia.menu_root`)
   - *menu categories*: **Menu 1** bakarrik. *Menu 2* iruzkinduta utzi.
   - *actions*: **List** menua bakarrik. *Server to list* iruzkinduta utzi.
3. **Ez ukitu** *server action* blokea (`akademia.action_server`).

Bloke batean elementu bat iruzkinduta utzi eta bestea ez, `<!--` eta `-->` mugitu behar dira. Adibidez, *menu categories* blokea horrela geratzen da:

```xml
    <menuitem name="Menu 1" id="akademia.menu_1" parent="akademia.menu_root"/>
<!--
    <menuitem name="Menu 2" id="akademia.menu_2" parent="akademia.menu_root"/>
-->
```

**Egiaztatu:** VS Code-k ez du XMLan errorerik markatzen (etiketa guztiak itxita), eta `models.py` fitxategian ez dago `#` ikurrik.

#### P1.c Manifestua egokitu

`akademia/__manifest__.py` fitxategia, [manifestuaren teoriaren](#__manifest__py-moduluaren-nan-a) arabera: izena, laburpena, deskribapena, egilea, kategoria, bertsioa, lizentzia eta `application`. `data` zerrendan, `security/ir.model.access.csv` lerroaren iruzkina kenduko da (P1.b-ko eredua erabiltzeko baimenak), eta `demo` gakoa ezabatuko dira.

```python
{
    'name': "Akademia",
    'summary': "Ikastaroak eta saioak kudeatzeko modulua",
    'description': """
Akademia moduluak entrenamenduak kudeatzeko balio du:
ikastaroak, saioak eta asistentzia.
    """,
    'author': "Egilearen izena",
    'website': "https://www.adibidea.eus",
    'category': 'Education',
    'version': '19.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    'application': True,
}
```

**Egiaztatu:** fitxategia gordetzean, VS Code-k ez du errorerik markatzen (komak, komatxoak eta kortxeteak itxita).

#### P1.d Modulua lehen aldiz instalatu

1. Berrabiarazi Odoo, manifestua aldatu delako (P1.c) eta Python fitxategiak ere bai (P1.b): `docker compose restart web`.
2. Ireki Odoo (http://localhost:8069).
3. Aktibatu **garatzaile modua**: *Settings* → behean *Activate the developer mode*. Bestela, gehitu `?debug=1` URLari: `http://localhost:8069/odoo?debug=1`.
4. *Apps* → **Update Apps List**. Odoo-k `addons` karpeta berriro irakurtzen du.
5. Bilatu "Akademia" → **Activate**. `'application': True` dagoenez, "Apps/Aplicaciones" iragazkiarekin ere agertzen da.


**Egiaztatu:**
- *Apps* atalean "Akademia" agertzen da (manifestuko izena), "Ikastaroak eta saioak kudeatzeko modulua" laburpenarekin, eta instalatuta dago.
- Menu nagusian *akademia* aplikazioa agertzen da (minuskulaz: izen hori `views.xml`-ko menutik dator, ez manifestutik). *Menu 1* → *List* zerrenda irekitzen du. Erregistro bat sortzean (adibidez *value* = 50), *value2* eremua automatikoki kalkulatzen da (0,5) (ikusi `models/models.py`).

![Apps pantaila: "Akademia" modulua, "Apps/Aplicaciones" iragazkiarekin](img/A01_modulua_instalatuta.png)

### 1.7 Teoria: lan-fluxua

Moduluko fitxategi bat aldatu eta Odoo-n aldaketak aplikatzeko pauso batzuk edo beste batzuk jarraitu beharko dira aldatu den fitxategiaren arabera. Hauek dira: 

| Zer aldatu da | Zer egin behar da |
|---|---|
| XML edo CSV fitxategi bat | *Apps* → modulua → *Upgrade* |
| Python fitxategi bat (`.py`) | `docker compose restart web` |
| Python fitxategi berri bat | Inportatu dagokion `__init__.py` fitxategian, gero `docker compose restart web` |
| XML/CSV fitxategi berri bat | Gehitu `__manifest__.py` fitxategiko `data` zerrendan, gero `docker compose restart web` |
| `__manifest__.py` (edozein aldaketa) | `docker compose restart web` |

`docker compose restart web` egitean, Odoo-k modulua eguneratu ere egiten du (0. blokeko `-u akademia` aukera), eta ez da *Upgrade* egin behar. Zalantzarik izanez gero, `restart` beti nahikoa da.

**Berrabiarazi ondoren, freskatu nabigatzailea (F5).** Odoo-k orria irekitzean kargatzen ditu bistak eta eremuen informazioa (domeinuak barne). Freskatu gabe, nabigatzaileak aurreko bertsioa erakusten jarraitzen du, eta badirudi aldaketak ez direla aplikatu.

**Kontuz:** berrabiaraztean errore bat badago (Python edo XML), Odoo-k ez du errore-leihorik erakusten: modulua ez da eguneratzen, eta aldaketak ez dira ikusten. Errorea logetan dago: `docker compose logs --tail 50 web` (ikus [Zerbait ez dabilenean](#zerbait-ez-dabilenean)). *Upgrade* botoiarekin, aldiz, errorea leiho batean agertzen da: horregatik erabiltzen da XML/CSV aldaketetan.

**Zergatik berrabiarazi Python fitxategi bat edo manifestua aldatzean?** Odoo-k Python kodea eta moduluen manifestuak abiaraztean kargatzen ditu memorian, eta ez ditu berriro irakurtzen berrabiarazi arte. Berrabiarazi gabe *Upgrade* eginez gero, Odoo-k kode eta manifestu zaharrak erabiltzen ditu: eremu berriak ez dira sortzen, eta `data` zerrendan gehitutako fitxategi berriak ez dira kargatzen. XML/CSV fitxategien edukia, berriz, modulua eguneratzean irakurtzen da: lehendik manifestuan dagoen fitxategi bat aldatzeko, *Upgrade* nahikoa da.

#### Zerbait ez dabilenean

Odoo-k ia beti esaten du non dagoen arazoa. Galdetu aurretik, begiratu hemen:

| Non | Noiz | Zer egin |
|---|---|---|
| Odoo-ren errore-leihoa (*Oops!*, *Odoo Server Error*...) | *Upgrade* egitean edo zerbait gordetzean | *See technical details* sakatu. Leihoko arbel-ikonoak errore osoa kopiatzen du |
| Odoo-ren logak: `docker compose logs --tail 50 web` | `restart` ondoren aldaketak ikusten ez direnean, Odoo abiarazten ez denean, edo orria kargatzen ez denean | Azken lerroetan `ERROR` edo `Traceback` bilatu |
| `egiaztatu.py` | Errorerik ez dagoenean, baina zerbait falta denean | Pauso bakoitzean zer falta den esaten du |

Errore-mezu luze bat **amaieratik** irakurtzen da: azken lerroak zer gertatu den esaten du, eta haren gainean fitxategia eta lerroa agertzen dira (ikus [Traceback bat irakurtzea](#traceback-bat-irakurtzea) eta ohiko erroreen taula).

AA bati laguntza eskatzean, errore osoa itsatsi behar da (ez "ez dabil" bakarrik), eta azken lerroak zer dioela uste den esan.

### 1.8 Praktika: modulua garbitu

#### P1.e Modulua garbitu

`akademia` moduluak behar ez dituelako, `scaffold`-ak automatikoki sortutako hainbat fitxategi kenduko dira. `akademia` moduluak bere ereduak eta bistak izango ditu (2. bloketik aurrera).

1. Garbitu `scaffold`-ak sortutakoa, ariketa honetan behar ez dena:
   - Ezabatu `controllers/` eta `demo/` karpetak, eta `views/templates.xml` fitxategia.
   - Berrizendatu `models/models.py` → `models/akademia_ikastaroa.py`.
   - Utzi `views/views.xml` eta `security/ir.model.access.csv` fitxategiak oraingoz (gero ordezkatuko dira), baina manifestutik kendu (5. urratsa).

2. `akademia/__init__.py` ezabatu controllers-en inportazioa:

   ```python
   from . import models
   ```

3. `akademia/models/__init__.py` inportatu berrizendatutako fitxategia:

   ```python
   from . import akademia_ikastaroa
   ```

4. `akademia/models/akademia_ikastaroa.py`: ezabatu eduki osoa (P1.b-ko `akademia.akademia` eredua). Fitxategia hutsik geratzen da oraingoz.

5. `akademia/__manifest__.py`: hustu `data` zerrenda:

   ```python
       'data': [
       ],
   ```

   **Zergatik?** Manifestuak kargatzen dituen fitxategiek existitu behar dute, eta haien edukiak zuzena izan behar du:
   - `views/views.xml` eta CSVak `akademia.akademia` eredua erabiltzen dute, eta eredua ezabatu da. Manifestuan utziz gero, modulua eguneratzean errore hau agertzen da: `ParseError: while parsing .../views/views.xml ... Error while validating view`.
   - `views/templates.xml` ezabatu da. Manifestuan utziz gero: `FileNotFoundError: No such file or directory: '.../views/templates.xml'`.

   Bi kasuetan, eguneratzeak huts egiten du, eta modulua ez da eguneratzen. `restart` bidez eguneratzean, errorea logetan agertzen da (`docker compose logs --tail 50 web`), ez Odoo-ren leiho batean.

#### P1.f Aldaketak aplikatu

Python fitxategiak (`__init__.py`, `akademia_ikastaroa.py`) eta manifestua aldatu dira, beraz [lan-fluxuaren](#17-teoria-lan-fluxua) arabera:

1. `docker compose restart web` (Odoo-k modulua eguneratzen du abiaraztean).
2. Freskatu nabigatzailea.

**Egiaztatu:** `scaffold`-aren adibideko *akademia* menua desagertu da: Odoo-k fitxategietan jada ez dauden eredua, bista eta menuak ezabatu ditu eguneratzean. Oraindik ez du menurik.

#### Egiaztatu automatikoki: `egiaztatu.py`

`egiaztatu.py` script-ak moduluko fitxategiak eta Odoo-ren datu-basea irakurtzen ditu, eta pauso bakoitza osatuta dagoen esaten du. Ez du ezer aldatzen.

1. `egiaztatu.py` `addons/` karpetan egon behar da, `akademia` karpetaren **ondoan** (ez barruan). Git biltegitik hasi bada, jada hor dago. Bestela, deskargatu Moodle-tik eta kopiatu hor:

   ```
   addons/
   ├── akademia/
   └── egiaztatu.py
   ```

2. Exekutatu, `docker-compose.yml` dagoen karpetatik:

   ```bash
   docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P1
   ```

   `P1` jarrita, P1 arte bakarrik egiaztatzen da. Argumenturik gabe, P1–P17.

3. Irakurri irteera:
   - `[ OK ]`: pausoa osatuta dago.
   - `[FALTA]`: zerbait falta da edo ez da zuzena. Azpiko `->` lerroak non begiratu esaten du, eta teoriako atala aipatzen du.
   - `[ABISUA]`: ez da errorea, baina begiratzea komeni da.
   - "Fitxategian dago, baina Odoo-n ez" motako mezuak: fitxategia ondo dago, baina aldaketa ez da Odoo-ra iritsi. Jarraitu [lan-fluxua](#17-teoria-lan-fluxua) (`restart` edo *Upgrade*), eta `restart` ondoren berdin jarraitzen badu, begiratu logak.
   - Amaieran, laburpena eta lehen pauso osatugabea.

**Egiaztatu:** `[ OK ] P1. Modulu bat sortu` agertzen da. Argumenturik gabe exekutatuz gero, P2–P17 `[FALTA]` gisa agertzea normala da: oraindik ez dira egin.

### 1.9 Galderak

1. Zein fitxategik esaten dio Odoo-ri zein Python fitxategi kargatu, eta zeinek zein XML/CSV fitxategi?
2. Zergatik ez da nahikoa *Upgrade* egitea Python fitxategi bat aldatu ondoren?
3. Zer gertatuko litzateke `models/__init__.py` fitxategian `from . import akademia_ikastaroa` lerroa ahaztuz gero?
4. `views.xml` fitxategian, zergatik ezin da *Server to list* menuaren iruzkina kendu *server action*-arena kendu gabe? Eta alderantziz, posible da?

---

## 2. blokea: Eredua eta segurtasuna

### 2.1 Zer ikasiko da

Eredu bat zer den (ORM), eremu motak eta haien atributuak, eta eredu bati sarbide-baimenak ematea. Lehen eredua sortuko da: Ikastaroa.

### 2.2 Teoria

#### ORM eta ereduak

##### ORM

**ORM** (*Object-Relational Mapping*) geruzak Python klaseak datu-baseko taula bihurtzen ditu. Ez da SQLrik idatzi behar: klase bat definitzen da, eta Odoo-k taula sortzen du eta irakurketak, idazketak eta baimenak kudeatzen ditu.

##### Eredu bat definitu

```python
# models/jatetxea_platera.py
from odoo import fields, models


class Platera(models.Model):
    _name = 'jatetxea.platera'
    _description = 'Platera'
    # _rec_name = 'izena'             # erregistroaren izena ematen duen eremua.

    name = fields.Char(string="Izena", required=True)
    # izena = fields.Char(string="Izena", required=True)   # _rec_name = 'izena' erabiliz gero, eremu hau litzateke erregistroaren izena
    osagaiak = fields.Text(string="Osagaiak")
```

| Atributua | Esanahia |
|---|---|
| `_name` | Ereduaren izen teknikoa. Konbentzioa: `<moduluaren izena>.<ereduaren izena>`, adibidez `jatetxea.platera` (`jatetxea` modulua, `platera` eredua). Datu-baseko taula: `jatetxea_platera` (puntua → azpimarra) |
| `_description` | Izen irakurgarria. Odoo 19n ez badago, abisua ematen du |
| `_rec_name` | Erregistro bakoitzari izena emateko erabiltzen den **eremua** (lehenetsia: `name`). Izen hori formularioaren izenburuan, ogi-apurretan eta Many2one zerrendetan agertzen da. |
| `_inherit` | Herentzia. [8. blokea](#herentzia)-an ikusiko da. |

**Zergatik da eremuaren izena `name` eta ez `izena`?** Eremu gehienek euskarazko izena dute (`osagaiak`, `prezioa`...), baina `name` ingelesez uzten da: Odoo-k automatikoki erabiltzen du erregistroaren izen gisa (`_rec_name`-ren balio lehenetsia), eta ez da ezer konfiguratu behar. Beste izen bat erabili nahi izanez gero (adibidez `izena`), `_rec_name = 'izena'` gehitu behar da ereduan. Bestela, platerak "jatetxea.platera,1" bezala agertuko dira zerrendetan eta izenburuetan. Interfazean ez dago alderik: erabiltzaileak etiketa ikusten du (`string="Izena"`), ez izen teknikoa.

##### Eremu sinpleak

| Mota | Erabilera | Adibidea |
|---|---|---|
| `fields.Char` | Testu laburra | `name = fields.Char()` |
| `fields.Text` | Testu luzea | `osagaiak = fields.Text()` |
| `fields.Html` | Formatudun testua | `oharrak = fields.Html()` |
| `fields.Integer` | Zenbaki osoa | `kaloriak = fields.Integer()` |
| `fields.Float` | Zenbaki hamartarra | `prezioa = fields.Float(digits=(6, 2))` |
| `fields.Boolean` | Bai/ez | `eskuragarri = fields.Boolean()` |
| `fields.Date` | Data | `sortze_data = fields.Date()` |
| `fields.Datetime` | Data eta ordua | `noiz = fields.Datetime()` |
| `fields.Selection` | Aukera-zerrenda itxia | `fields.Selection([('a', 'A'), ('b', 'B')])` |

`digits=(6, 2)`: 6 digitu guztira, horietatik 2 hamartar (beraz, gehienez 4 digitu komaren aurretik).

##### Eremuen atributu arruntenak

| Atributua | Lehenetsia | Esanahia |
|---|---|---|
| `string` | eremuaren izena | Erabiltzaileak ikusten duen etiketa |
| `required` | `False` | Derrigorrezkoa da |
| `help` | — | Laguntza-testua (sagua gainean jartzean) |
| `index` | `False` | Datu-basean indize bat sortzen du (bilaketa azkarragoak) |
| `default` | — | Aurrezarritako balioa ([10. blokea](#aurrezarritako-balioak-default)) |
| `readonly` | `False` | Interfazetik ezin da aldatu |

##### Erreserbatutako eremuak

Odoo-k eredu guztietan sortzen ditu automatikoki. Irakurri daitezke, baina **ez dira idatzi behar**:

| Eremua | Esanahia |
|---|---|
| `id` | Erregistroaren identifikadorea eredu horretan |
| `create_date`, `create_uid` | Noiz eta nork sortu zuen |
| `write_date`, `write_uid` | Noiz eta nork aldatu zuen azkenekoz |
| `display_name` | Erregistroaren izena interfazean (normalean `name` eremutik kalkulatua) |

#### Segurtasuna: sarbide-baimenak

Eredu berri batek **ez du inolako baimenik** defektuz: erabiltzaileek ezin dute erabili, eta haren menuak ez dira agertzen. Odoo-k abisu hau idazten du logean: `The models [...] have no access rules in module akademia, consider adding some`. Baimenak `security/ir.model.access.csv` fitxategian ematen dira:

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_jatetxea_platera,jatetxea.platera,model_jatetxea_platera,base.group_user,1,1,1,1
```

| Zutabea | Esanahia |
|---|---|
| `id` | Lerroaren kanpoko IDa (bakarra) |
| `name` | Izen deskribatzailea |
| `model_id:id` | Eredua: **`model_` + `_name`, puntuak azpimarra bihurtuta**. `jatetxea.platera` → `model_jatetxea_platera` |
| `group_id:id` | Zein erabiltzaile-taldek. `base.group_user` = barne-erabiltzaile guztiak |
| `perm_read/write/create/unlink` | Irakurri / aldatu / sortu / ezabatu (1 = bai, 0 = ez) |

- **Eredu bakoitzeko lerro bat**. Eredu berri bat sortzean, ez ahaztu lerroa gehitzea.
- Fitxategiaren izenak (`ir.model.access.csv`) esaten dio Odoo-ri zein eredutan kargatu. **Ez aldatu izena.**
- Fitxategia manifestuko `data` zerrendan egon behar da, eta lehenengoetakoa izan behar da.

### 2.3 Praktika

#### P2. Eredu bat definitu: Ikastaroa

**Helburua:** ikastaroak gordetzeko lehen eredua sortzea (`akademia.ikastaroa`: izena eta deskribapena), eta erabiltzaileei hura erabiltzeko baimena ematea. Eredurik gabe, Odoo-k ez du ikastaroak non gorde.

`models/akademia_ikastaroa.py`:

```python
from odoo import fields, models


class Ikastaroa(models.Model):
    _name = 'akademia.ikastaroa'
    _description = 'Ikastaroa'

    name = fields.Char(string="Izena", required=True)
    deskribapena = fields.Text(string="Deskribapena")
```

`security/ir.model.access.csv` (ordezkatu edukia):

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_akademia_ikastaroa,akademia.ikastaroa,model_akademia_ikastaroa,base.group_user,1,1,1,1
```

`__manifest__.py`, `data`:

```python
    'data': [
        'security/ir.model.access.csv',
    ],
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** *Settings* → *Technical* → *Database Structure* → *Models*. Bilatu `akademia.ikastaroa`: `name` eta `deskribapena` eremuak ditu.

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P2`.

### 2.4 Galderak

1. Zer taula sortzen du Odoo-k `akademia.ikastaroa` eredurako datu-basean?
2. Zer gertatzen da eredu berri batek CSV lerrorik ez badu? Nork erabili dezake?
3. CSVko `model_id:id` zutabean, zer idatzi behar da `akademia.saioa` eredurako?

---

## 3. blokea: Datu-fitxategiak

### 3.1 Zer ikasiko da

XML fitxategien bidez erregistroak sortzea, kanpoko IDak (external ID) zer diren, eta `data` eta `demo` zerrenden arteko aldea.

### 3.2 Teoria

#### Datu-fitxategiak

XML fitxategien bidez erregistroak sortzen dira datu-basean: bistak, menuak eta ekintzak, baita moduluaren ereduen datuak ere.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- data/jatetxea_platera_data.xml -->
<odoo>
    <record model="jatetxea.platera" id="platera_entsalada">
        <field name="name">Entsalada</field>
        <field name="osagaiak">Letxuga, tomatea eta tipula.</field>
    </record>
</odoo>
```

| Elementua | Esanahia |
|---|---|
| `model` | Zein eredutan sortzen den erregistroa |
| `id` | **Kanpoko IDa** (*external ID*): erregistroa izendatzeko modua, datu-baseko `id` zenbakia jakin gabe. Beste fitxategietatik `modulua.id` gisa aipatu daiteke (`jatetxea.platera_entsalada`) |
| `<field name="...">` | Eremuaren izena (ereduan definitutakoa) eta balioa |

- Datu-fitxategiak **modulua instalatzean edo eguneratzean bakarrik** kargatzen dira.
- `data` zerrendakoak **eguneratze bakoitzean berriro idazten dira**. Erabiltzaileak interfazean aldaketak egin baditu, XMLko balioek gainidatziko dituzte. Behin bakarrik sortu nahi badira, `<odoo noupdate="1">` erabiltzen da.
- Beste erregistro bat erreferentziatzeko: `<field name="kategoria_id" ref="kategoria_lehena"/>`.

### 3.3 Praktika

#### P3. Hasierako datuak

**Helburua:** modulua instalatzean ikastaro batzuk automatikoki sortzea, eredua hutsik ez egoteko eta probak egiteko datuak izateko.

Sortu `data/akademia_ikastaroa_data.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <record model="akademia.ikastaroa" id="ikastaroa_a1">
        <field name="name">A1 ikastaroa</field>
        <field name="deskribapena">Hasierako maila.</field>
    </record>
    <record model="akademia.ikastaroa" id="ikastaroa_a2">
        <field name="name">A2 ikastaroa</field>
    </record>
    <record model="akademia.ikastaroa" id="ikastaroa_b1">
        <field name="name">B1 ikastaroa</field>
        <field name="deskribapena">Erdi maila.</field>
    </record>
    <record model="akademia.ikastaroa" id="ikastaroa_b2">
        <field name="name">B2 ikastaroa</field>
    </record>
    <record model="akademia.ikastaroa" id="ikastaroa_c1">
        <field name="name">C1 ikastaroa</field>
        <field name="deskribapena">Maila aurreratua.</field>
    </record>
</odoo>
```

Gehitu manifestuan, segurtasunaren ondoren:

```python
    'data': [
        'security/ir.model.access.csv',
        'data/akademia_ikastaroa_data.xml',
    ],
```

Manifestua aldatu da: `docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** oraindik ez dago menurik ikastaroak ikusteko. Hurrengo pausoan ikusiko dira. (Garatzaile moduan: *Settings* → *Technical* → *Sequences & Identifiers* → *External Identifiers*, bilatu `akademia.ikastaroa_`.)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P3`.

### 3.4 Galderak

1. Zer da kanpoko ID bat, eta nola aipatzen da beste fitxategi batetik?
2. Zer gertatzen da erabiltzaile batek interfazean ikastaro baten izena aldatzen badu eta gero modulua eguneratzen bada? Nola saihestu?
3. Zergatik ez dira kargatuko datuak `demo` zerrendan jarriz gero, datu-basea *Demo data* gabe sortu bada?

---

## 4. blokea: Ekintzak eta menuak

### 4.1 Zer ikasiko da

Ekintza batek zer irekitzen duen eta menu batek nola abiarazten duen. XML fitxategien barruko ordena.

### 4.2 Teoria

#### Katea: menua → ekintza → bista → eredua

Odoo-n pantaila bat irekitzeko lau elementu lotzen dira, ordena honetan. Erabiltzaileak **menu** bat sakatzen du; menuak **ekintza** bat abiarazten du; ekintzak **bista** bat irekitzen du; eta bistak **ereduaren** datuak erakusten ditu.

| Ordena | Pieza | Non definitzen da | Zer egiten du | Teoriako zein bloketan lantzen da |
|---|---|---|---|---|
| 1 | Menua | XML: `<menuitem>` | Erabiltzaileak sakatzen duena; ekintza bat abiarazten du | 4. blokea |
| 2 | Ekintza | XML: `ir.actions.act_window` | Zein eredu ireki eta zein bista motarekin (`list,form`) | 4. blokea |
| 3 | Bista | XML: `ir.ui.view` | Datuak nola erakusten diren: zerrenda, formularioa, bilaketa | 5. blokea |
| 4 | Eredua | Python: `akademia.ikastaroa` | Datuen egitura; Odoo-k datu-baseko taula bat sortzen du | 2. blokea |

Hiru piezak (menua, ekintza eta bista) XMLn definitzen dira, eta normalean fitxategi berean: `views/akademia_ikastaroa_views.xml`. `views/` karpetak ereduaren interfazeko XML guztia gordetzen du, ez bistak bakarrik. Bista bat falta bada, Odoo-k automatikoki sortzen du.

#### Ekintzak eta menuak

**Ekintza** batek zer gertatzen den erabakitzen du (adibidez, eredu baten zerrenda irekitzea). **Menu**-elementu batek ekintza abiarazten du. Biak datu-baseko erregistroak dira, XML bidez sortuak.

##### Leiho-ekintza (`ir.actions.act_window`)

```xml
<!-- views/jatetxea_platera_views.xml -->
<record model="ir.actions.act_window" id="platera_list_action">
    <field name="name">Platerak</field>
    <field name="res_model">jatetxea.platera</field>
    <field name="view_mode">list,form</field>
    <field name="help" type="html">
        <p class="o_view_nocontent_smiling_face">Sortu lehenengo platera</p>
    </field>
</record>
```

- `res_model`: zein eredu ireki.
- `view_mode`: zein bista eskaini, ordenan. Lehenengoa irekitzen da.
- `help`: zerrenda hutsik dagoenean erakusten den mezua.

##### Menuak (`<menuitem>`)

```xml
<!-- views/jatetxea_platera_views.xml, ekintzaren ondoren -->
<menuitem id="menu_root" name="Jatetxea" sequence="10"/>
<menuitem id="platera_menu" name="Platerak" parent="menu_root"
          action="platera_list_action" sequence="10"/>
```

- `parent` gabeko menua = **aplikazio** bat (menu nagusian agertzen da).
- Haren seme-alabak goiko barran agertzen dira. `action` badute, ekintza irekitzen dute zuzenean. `action` gabe, azpimenu bat dira.
- `sequence`: ordena (txikiena lehenengo).

**Ordena garrantzitsua da**: XMLa goitik behera irakurtzen da. **Ekintza menua baino lehen** definitu behar da, bestela errore hau agertzen da: `External ID not found in the system: jatetxea.platera_list_action`.

### 4.3 Praktika

#### P4. Menuko sarrerak

**Helburua:** *Akademia* aplikazioa goiko menuan agertzea, eta haren barruan *Ikastaroak* menua, ikastaroak ikusteko eta sortzeko. Orain arte eredua badago, baina interfazetik ez dago hara iristeko biderik.

Ezabatu `views/views.xml` eta sortu `views/akademia_ikastaroa_views.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <!-- ===== EKINTZAK (menuak baino lehen!) ===== -->
    <record model="ir.actions.act_window" id="ikastaroa_list_action">
        <field name="name">Ikastaroak</field>
        <field name="res_model">akademia.ikastaroa</field>
        <field name="view_mode">list,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">Sortu lehenengo ikastaroa</p>
        </field>
    </record>

    <!-- ===== MENUAK ===== -->
    <menuitem id="menu_root" name="Akademia" sequence="10"/>
    <menuitem id="ikastaroa_menu" name="Ikastaroak" parent="menu_root"
              action="ikastaroa_list_action" sequence="10"/>
</odoo>
```

Manifestua:

```python
    'data': [
        'security/ir.model.access.csv',
        'views/akademia_ikastaroa_views.xml',
        'data/akademia_ikastaroa_data.xml',
    ],
```

Manifestua aldatu da: `docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** menu nagusian *Akademia* aplikazioa agertzen da. *Ikastaroak* menuak 5 ikastaroak erakusten ditu.

> **Oraindik ez dago bistarik:** `views/akademia_ikastaroa_views.xml` fitxategiak ekintza eta menuak bakarrik ditu. Ikusten den zerrenda Odoo-k automatikoki sortu du, eta horregatik du "Izena" zutabe bakarra. 5. blokean bistak idatziko dira.

![Akademia → Ikastaroak: 5 ikastaroen zerrenda (A1–C1)](img/A04_ikastaroak_zerrenda.png)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P4`.

### 4.4 Galderak

1. Zer gertatzen da menua ekintza baino lehen definitzen bada XML fitxategian?
2. Nola bereizten da aplikazio baten menu nagusia azpimenu batetik?
3. Menuko ekintza bati eredua zehaztu badiogu, baina bista ez, Odoo-k erakutsiko du?
---

## 5. blokea: Bistak

### 5.1 Zer ikasiko da

Zerrenda, formulario eta bilaketa bistak XML bidez definitzea: `<sheet>`, `<group>`, `<notebook>`... Botoiak 11. blokean azalduko dira.

### 5.2 Teoria

#### Bistak

Bista batek eredu baten erregistroak nola erakusten diren definitzen du. Bista mota bakoitzak zeregin bat du, eta Odoo-k erabiltzaileak egiten duenaren arabera aukeratzen du:

| Mota | Zertarako | Noiz agertzen da |
|---|---|---|
| `list` (zerrenda) | **Erregistro asko** batera ikusteko, errenkada bana | Menua sakatzean (ekintzaren `view_mode`-ko lehena delako) |
| `form` (formularioa) | **Erregistro bakar bat** ikusteko eta editatzeko, eremu guztiekin | Zerrendako errenkada bat sakatzean, edo *New* botoiarekin |
| `search` (bilaketa) | Goiko bilatzailea: iragazkiak eta bilaketak | Zerrendarekin batera, beti |

Ekintzaren `view_mode` eremuak (`list,form`) erabakitzen du zein mota erabili daitezkeen eta zein den lehena. Beste mota batzuk ere badaude (`kanban`, `calendar`, `pivot`, `graph`...).

Bista bat `ir.ui.view` ereduaren erregistro bat da, eta haren edukia `arch` eremuan doa:

```xml
<!-- views/jatetxea_platera_views.xml -->
<record model="ir.ui.view" id="platera_form_view">
    <field name="name">jatetxea.platera.form</field>
    <field name="model">jatetxea.platera</field>
    <field name="arch" type="xml">
        <!-- bistaren edukia: <list>, <form>, <search>... -->
    </field>
</record>
```

Erregistro horretako `<field name="...">` bakoitzak `ir.ui.view` ereduaren eremu bati ematen dio balioa:

| Lerroa | Zer da |
|---|---|
| `id="platera_form_view"` | Kanpoko IDa: bista beste leku batetik aipatzeko. Konbentzioa: `<eredua>_<mota>_view` |
| `<field name="name">` | Bistaren izena: deskribatzailea, garatzaile moduan ikusten da. Konbentzioa: `<eredua>.<mota>` |
| `<field name="model">` | Bistak erakusten duen eredua |
| `<field name="arch" type="xml">` | Bistaren edukia. Erroko elementuak (`<list>`, `<form>`, `<search>`) bista mota erabakitzen du |

**Nola aurkitzen du Odoo-k bista?** *Ikastaroak* menua sakatzean, hau gertatzen da:

1. Menuak `ikastaroa_list_action` ekintza abiarazten du (P4).
2. Ekintzak bi gauza esaten ditu: zein eredu (`res_model`: `akademia.ikastaroa`) eta zein bista mota (`view_mode`: `list,form`). **Ez du bista zehatz bat aipatzen.**
3. Odoo-k `akademia.ikastaroa` eredurako `list` motako bista bat bilatzen du (`model` eremua eta `<list>` erroko elementua dituena). Baldin badago, hura erabiltzen du. Ez badago, oinarrizko bat sortzen du automatikoki: P4-n gertatzen zena ("Izena" zutabe bakarra).
4. Zerrendako ikastaro bat sakatzean, Odoo-k formulario bat behar du, eta gauza bera egiten du: `akademia.ikastaroa` eredurako `<form>` motako bista bat bilatzen du. P4-n ez zegoenez, formulario automatiko bat sortu zuen, ereduaren eremu guztiekin.

**Zer aldatzen da P5-ean?** P5-ean `ikastaroa_form_view` bista idazten da, `model` eremuan `akademia.ikastaroa` duela eta `<form>` erroko elementuarekin. Hori da, hain zuzen, 4. urratsean Odoo-k bilatzen duena. Beraz, hurrengo aldian bista hori aurkituko du, eta automatikoaren ordez erakutsiko du. Ekintza ez da aldatu behar, ez baitu bista zehatzik aipatzen: Odoo-k bilatzen du.

##### Zerrenda bista (`<list>`)

```xml
<!-- views/jatetxea_platera_views.xml, zerrenda-bistaren arch eremuan -->
<list decoration-danger="kaloriak &gt; 600">
    <field name="name"/>
    <field name="kategoria_id"/>
    <field name="prezioa" string="Prezioa (€)" sum="Guztira"/>
    <field name="kaloriak" optional="hide"/>
</list>
```

Eremu bakoitza zutabe bat da, idatzitako ordenan. Atributu guztiak aukerakoak dira:

| Atributua | Non | Zer egiten du |
|---|---|---|
| `string="..."` | `<field>` | Zutabearen izenburua aldatzen du bista honetan. Bestela, ereduko `string` erabiltzen da |
| `sum="..."` | `<field>` (zenbakiak) | Zutabearen batura erakusten du behean |
| `optional="hide"` / `optional="show"` | `<field>` | Erabiltzaileak zutabea erakutsi edo ezkutatu dezake. `hide`: hasieran ezkutatuta |
| `decoration-danger="..."` | `<list>` | Baldintza betetzen duten errenkadak gorriz. Beste batzuk: `decoration-success` (berdea), `decoration-warning` (laranja), `decoration-muted` (grisa) |

Atributu baten barruan `<` ikurra ezin da zuzenean idatzi: `&lt;` erabiltzen da eta `>` `&gt;` gisa idazten da.

##### Formularioa (`<form>`)

Formulario baten egitura orokorra:

```xml
<!-- views/jatetxea_platera_views.xml, formulario-bistaren arch eremuan -->
<form string="Platera">
    <sheet>
        <div class="oe_title"> ... </div>   <!-- 1. izenburua -->
        <group> ... </group>                <!-- 2 eta 3. eremuak etiketekin -->
        <notebook> ... </notebook>          <!-- 4. fitxak -->
    </sheet>
</form>
```

`<sheet>`-ek orri zuriaren itxura ematen dio formularioari. Jarraian, zati bakoitza bere adibidearekin azalduko da; amaieran, dena batera.

**1. Izenburua: `oe_title` eta `<h1>`**

```xml
<!-- formularioaren <sheet> barruan -->
<div class="oe_title">
    <label for="name"/>
    <h1><field name="name" placeholder="Adib.: Entsalada"/></h1>
</div>
```

- `<group>`-etik kanpo dagoen `<field>` batek ez du etiketarik: balioa bakarrik erakusten da. Hemen `<h1>` barruan dago, eta letra handiz agertzen da.
- `<label for="name"/>`: eremuaren etiketa ("Izena") nahi den tokian jartzen du. Aukerakoa da. Beste testu bat jartzeko: `<label for="name" string="Plateraren izena"/>`.
- `placeholder`: eremua hutsik dagoenean agertzen den testu grisa.

**2. Eremuak etiketekin: `<group>`**

```xml
<!-- formularioaren <sheet> barruan -->
<group>
    <field name="prezioa"/>
    <field name="kaloriak"/>
</group>
```

`<group>` barruko `<field>` bakoitza lerro bat da: ezkerrean etiketa, eskuinean balioa. Etiketa ereduko `string` da. Etiketarik ez erakusteko, `nolabel="1"`.

**3. Bi zutabe: `<group>`-ak beste `<group>` baten barruan**

```xml
<!-- formularioaren <sheet> barruan -->
<group>
    <group string="Datu nagusiak">
        <field name="kategoria_id"/>
        <field name="prezioa"/>
    </group>
    <group string="Sukaldea">
        <field name="sukaldaria_id"/>
        <field name="kaloriak"/>
    </group>
</group>
```

Kanpoko `<group>`-ak bi zutabetan jartzen ditu barrukoak: lehena ezkerrean, bigarrena eskuinean. Barruko `<group>`-en `string` atributua taldearen izenburua da (aukerakoa).

**4. Fitxak: `<notebook>` eta `<page>`**

```xml
<!-- formularioaren <sheet> barruan -->
<notebook>
    <page string="Osagaiak">
        <field name="osagaiak" placeholder="Osagaien zerrenda..."/>
    </page>
    <page string="Oharrak">
        <separator string="Sukaldarientzako oharrak"/>
        <field name="oharrak"/>
    </page>
</notebook>
```

`<page>` bakoitza fitxa bat da (`string` = fitxaren izena). Testu luzeak (`Text`, `Html`) eta erlazio-zerrendak (One2many, 7. blokea) fitxetan jartzen dira normalean, `<group>`-etik kanpo, zabalera osoa hartu dezaten. `<separator string="..."/>`: izenburu-lerroa da, edukia zatitzeko. HTML arrunta ere erabili daiteke (`<p>`, `<div>`...).

**5. `<field>`-en atributu erabilienak**

| Atributua | Zer egiten du | Adibidea |
|---|---|---|
| `string` | Etiketa aldatzen du bista honetan | `string="Prezioa (€)"` |
| `placeholder` | Testu grisa, eremua hutsik dagoenean | `placeholder="Adib.: Entsalada"` |
| `nolabel="1"` | `<group>` barruan, etiketarik gabe | `<field name="osagaiak" nolabel="1"/>` |
| `readonly`, `required`, `invisible` | `"1"`: beti. Adierazpena: beste eremuen balioaren arabera | `invisible="not kaloriak"` (kaloriarik ez badago, ezkutatuta) |
| `widget` | Eremua erakusteko modua | `widget="many2many_tags"`: Many2many bat txartel txiki gisa, zerrendaren ordez. |

**Dena batera:**

```xml
<!-- views/jatetxea_platera_views.xml, formulario-bistaren arch eremuan -->
<form string="Platera">
    <sheet>
        <div class="oe_title">
            <label for="name"/>
            <h1><field name="name" placeholder="Adib.: Entsalada"/></h1>
        </div>
        <group>
            <group string="Datu nagusiak">
                <field name="kategoria_id"/>
                <field name="prezioa" string="Prezioa (€)"/>
                <field name="eskuragarri"/>
            </group>
            <group string="Sukaldea">
                <field name="sukaldaria_id"/>
                <field name="kaloriak"/>
                <field name="kaloria_maila" invisible="not kaloriak"/>
            </group>
        </group>
        <group>
            <field name="hornitzaile_idak" widget="many2many_tags"/>
        </group>
        <notebook>
            <page string="Osagaiak">
                <field name="osagaiak" placeholder="Osagaien zerrenda..."/>
            </page>
            <page string="Oharrak">
                <separator string="Sukaldarientzako oharrak"/>
                <field name="oharrak"/>
            </page>
        </notebook>
    </sheet>
</form>
```

**Beste formularioetatik ikasi.** Garatzaile moduan (?debug=1), edozein formulario ireki (adibidez, kontaktuak), goiburuan eskuinean agertzen den *Debug* ikonoa sakatu → *View: Mota (Form, List...)*: bista horren XMLa erakusten du. Odoo-k berak nola antolatzen dituen formularioak ikusteko modu ona da (ikusi bakarrik; ez aldatu hor).

![Debug ikonoa erabili bistaren XMLa ikusteko](img/A05_Debug_ikonoa_bistak_ikusteko.png)

##### Bilaketa bista (`<search>`)

```xml
<!-- views/jatetxea_platera_views.xml -->
<record model="ir.ui.view" id="platera_search_view">
    <field name="name">jatetxea.platera.search</field>
    <field name="model">jatetxea.platera</field>
    <field name="arch" type="xml">
        <search>
            <field name="name"/>
            <field name="osagaiak"/>
            <filter name="eskuragarriak" string="Eskuragarri"
                    domain="[('eskuragarri', '=', True)]"/>
            <filter name="kategoriaka" string="Kategoria"
                    context="{'group_by': 'kategoria_id'}"/>
        </search>
    </field>
</record>
```

- `<field>`: bilatzailean idatzitakoa eremu horretan bilatzen da.
- `<filter domain="...">`: iragazki finko bat, *Filters* menuan. Domeinuak 9. blokean azalduko dira.
- `<filter context="{'group_by': '...'}">`: eremu baten arabera taldekatzen du, *Group By* menuan.

Bilaketa bistarik ez badago, Odoo-k `name` eremuaren araberako bat sortzen du.

### 5.3 Praktika

#### P5. Formularioa XML bidez

**Helburua:** Odoo-k automatikoki sortzen duen formularioaren ordez, norberak diseinatutako bat erabiltzea: izena izenburu gisa, eta eremuak ordenatuta.

`views/akademia_ikastaroa_views.xml` fitxategian, **ekintzen aurretik**:

```xml
    <!-- ===== IKASTAROA: bistak ===== -->
    <record model="ir.ui.view" id="ikastaroa_form_view">
        <field name="name">akademia.ikastaroa.form</field>
        <field name="model">akademia.ikastaroa</field>
        <field name="arch" type="xml">
            <form string="Ikastaroa">
                <sheet>
                    <div class="oe_title">
                        <h1><field name="name" placeholder="Ikastaroaren izena"/></h1>
                    </div>
                    <group>
                        <field name="deskribapena"/>
                    </group>
                </sheet>
            </form>
        </field>
    </record>
```

`<div class="oe_title">` eta `<h1>`: izena formularioaren izenburu gisa erakusten da, letra handiz eta etiketarik gabe. `placeholder` testua eremua hutsik dagoenean agertzen da. Odoo-ren formulario gehienek horrela erakusten dute erregistroaren izena.

*Upgrade*.

**Egiaztatu:** ikastaro bat irekitzean, izena izenburu handi gisa agertzen da, etiketarik gabe, eta azpian *Deskribapena*. Odoo-k automatikoki sortutako formularioan, berriz, *Izena* etiketa eta eremu arrunta zeuden. *New* sakatzean, izenburuan "Ikastaroaren izena" testua agertzen da.

`views/akademia_ikastaroa_views.xml` orain: **formularioa** (berria), ekintza, menuak. Zerrenda oraindik automatikoa da.

#### P6. Notebook-ak

**Helburua:** deskribapena (testu luzea) fitxa batean jartzea, formularioa antolatuago egoteko eta etorkizuneko eremuentzat lekua izateko.

Aldatu formularioa: `deskribapena` fitxa batera eraman, eta bigarren fitxa bat gehitu.

```xml
            <form string="Ikastaroa">
                <sheet>
                    <div class="oe_title">
                        <h1><field name="name" placeholder="Ikastaroaren izena"/></h1>
                    </div>
                    <notebook>
                        <page string="Deskribapena">
                            <field name="deskribapena"/>
                        </page>
                        <page string="Honi buruz">
                            <p>Hau notebook erabiltzeko adibide bat da.</p>
                        </page>
                    </notebook>
                </sheet>
            </form>
```

*Upgrade*.

**Egiaztatu:** formularioak bi fitxa ditu: *Deskribapena* eta *Honi buruz*.

`views/akademia_ikastaroa_views.xml` orain: formularioa (**notebook-ekin**), ekintza, menuak.

![Ikastaro baten formularioa, *Deskribapena* eta *Honi buruz* fitxekin](img/A06_ikastaroa_notebook.png)

#### P7. Ikastaroak bilatu

**Helburua:** goiko bilatzailean ikastaroak izenaren eta deskribapenaren arabera bilatu ahal izatea. Bilaketa-bistarik gabe, izenaren arabera bakarrik bilatzen da.

`views/akademia_ikastaroa_views.xml` fitxategian, formularioaren ondoren:

```xml
    <record model="ir.ui.view" id="ikastaroa_search_view">
        <field name="name">akademia.ikastaroa.search</field>
        <field name="model">akademia.ikastaroa</field>
        <field name="arch" type="xml">
            <search>
                <field name="name"/>
                <field name="deskribapena"/>
            </search>
        </field>
    </record>
```

*Upgrade*.

**Egiaztatu:** bilatzailean "A1" idaztean, bi aukera agertzen dira: *Bilatu Izena* eta *Bilatu Deskribapena*.

`views/akademia_ikastaroa_views.xml` orain: formularioa, **bilaketa bista** (berria), ekintza, menuak. Zerrenda bista 7. blokean (P9) idatziko da.

![Bilatzailea "A1" testuarekin, *Izena* eta *Deskribapena* aukerak erakusten.](img/A07_ikastaroak_bilatu.png)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P7`.

### 5.4 Galderak

1. Zer elementu erabiltzen da Odoo 19n zerrenda bista definitzeko? 
2. Zer eremuren arabera bilatu daiteke bilaketa bistarik ez badago?
3. Nola jartzen dira formulario bateko eremuak bi zutabetan? Eta nola aldatzen da eremu baten etiketa bista batean bakarrik?


---

## 6. blokea: Errepasoa, Saioa eredua

### 6.1 Zer ikasiko da

Bloke honetan ez dago teoria berririk, ez eta koderik ere. 2., 4. eta 5. blokeetan ikasitakoa aplikatzen da eredu berri batean, laguntzarik gabe. Ikastaroa eredua eredutzat hartu daiteke.

### 6.2 Teoria

Errepasatu, behar izanez gero:
- [Eredu bat definitu](#eredu-bat-definitu) eta [eremu sinpleak](#eremu-sinpleak) (2. blokea)
- [Segurtasuna](#segurtasuna-sarbide-baimenak) (2. blokea)
- [Ekintzak eta menuak](#ekintzak-eta-menuak) (4. blokea)
- [Formularioa](#formularioa-form) (5. blokea)

### 6.3 Praktika

#### P8. Saioa eredua

**Helburua:** *Akademia* aplikazioan *Saioak* menu berri bat, saioak sortu eta ikusteko.

**Izenak** (zehatz-mehatz erabili: hurrengo blokeek izen hauek erabiltzen dituzte):

| Zer | Izena |
|---|---|
| Eredua (`_name`) | `akademia.saioa` |
| `_description` | `Saioa` |
| Klasea | `Saioa`, fitxategi berri batean: `models/akademia_saioa.py` |
| Bisten, ekintzaren eta menuaren fitxategia | Fitxategi berria: `views/akademia_saioa_views.xml` |
| Formularioaren IDa | `saioa_form_view` |
| Ekintzaren IDa | `saioa_list_action` (izena: *Saioak*) |
| Menuaren IDa | `saioa_menu` (izena: *Saioak*, `menu_root` barruan, `sequence="20"`) |

**Eremuak:**

| Eremua | Mota | Etiketa (`string`) | Bestelakoak |
|---|---|---|---|
| `name` | Testu laburra | Izena | Derrigorrezkoa |
| `hasiera_data` | Data | Hasiera data | — |
| `iraupena` | Zenbaki hamartarra | — | 6 digitu, horietatik 2 hamartar; laguntza-testua: "Iraupena egunetan" |
| `ikasleak` | Zenbaki osoa | Ikasle kopurua | — |

**Egin beharrekoak:**

- [ ] Eredua, fitxategi berri batean: `models/akademia_saioa.py`.
- [ ] Fitxategi berria inportatu `models/__init__.py` fitxategian.
- [ ] Sarbide-baimena `security/ir.model.access.csv` fitxategian.
- [ ] Formularioa (lau eremuekin), ekintza eta menua, fitxategi berri batean: `views/akademia_saioa_views.xml`.
- [ ] `views/akademia_saioa_views.xml` manifestuko `data` zerrendan gehitu.
- [ ] Aldaketak aplikatu ([lan-fluxua](#17-teoria-lan-fluxua)).

**Pistak** (blokeatuta egonez gero bakarrik):
- P2, P4 eta P5 pausoak dira eredua. Gauza bera da, beste izen eta fitxategi batzuekin.
- Fitxategi berriek hasiera bera behar dute: Python-en `from odoo import fields, models`, eta XMLn `<?xml ...?>` lerroa eta `<odoo>` elementua.
- Fitxategi berri bat sortzean, gogoratu 1. blokeko katea: Python fitxategia `__init__.py`-n inportatu, eta XML fitxategia manifestuan gehitu.
- `views/akademia_saioa_views.xml`-k `menu_root` erabiltzen du, eta hura `views/akademia_ikastaroa_views.xml`-n dago. Zein ordenatan kargatu behar dira manifestuan?
- Gogoratu XMLko ordena: ekintza menua baino lehen.
- Manifestua aldatu denez, berrabiarazi egin behar da (`docker compose restart web`).

**Egiaztatu:** goiko barran *Saioak* menua agertzen da. Saio bat sortu daiteke, eta lau eremuak formularioan ikusten dira. Probak egin ondoren, **ezabatu sortutako saioak**: 7. blokean saio bakoitzak ikastaro bat izan beharko du derrigorrez.

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P8`. Bloke honetan ez dago koderik: script-ak esaten du zer falta den (eremu bat, CSV lerro bat, menuaren ordena...), eta hori da laguntza nagusia.

### 6.4 Galderak

1. Zein fitxategi aldatu dira pauso honetan, eta zein ordenatan aplikatu dira aldaketak Odoo-n?
2. Zergatik joan behar du `views/akademia_saioa_views.xml`-k manifestuan `views/akademia_ikastaroa_views.xml`-ren ondoren?
3. Zer gertatu da (edo gertatuko litzateke) CSV lerroa ahaztuz gero?

---

## 7. blokea: Ereduen arteko erlazioak

### 7.1 Zer ikasiko da

Ereduak elkarren artean lotzea: Many2one, One2many eta Many2many, eta Odoo-k datu-basean nola gordetzen dituen.

### 7.2 Teoria

#### Ereduen arteko erlazioak

**Zertarako dira?** Orain arte eredu bakoitza bere kasa zegoen: platerak alde batetik, kategoriak bestetik. Errealitatean, datuak lotuta daude: plater bat kategoria batekoa da, eta hainbat hornitzailek hornitzen dute. Erlazio-eremuek lotura hori gordetzen dute. Horri esker:

- Datua leku bakarrean gordetzen da. Kategoriaren izena kategoria ereduan dago, ez plater bakoitzean berriz idatzita; kategoria izena aldatzean, plater guztietan ikusten da aldatuta.
- Interfazean, erabiltzaileak lehendik dagoen erregistro bat aukeratzen du, testua idatzi beharrean, eta lotutako erregistroa ireki dezake.
- Kodean, lotutako datuak zuzenean irakurtzen dira (`platera.kategoria_id.name`), eta erlazioen arabera bilatu daiteke (9. blokeko domeinuak).

**Non jartzen dira?** Erlazioak beste eremuak bezalakoak dira: ereduaren klasean definitzen dira (`models/*.py`), `fields.Many2one(...)`, `fields.One2many(...)` edo `fields.Many2many(...)` erabiliz. Gero, bistetan `<field name="..."/>` gisa jartzen dira, eta Odoo-k eremu motaren arabera erabakitzen du nola erakutsi:

| Mota | Formularioan |
|---|---|
| `Many2one` | Goitibeherako zerrenda, bilatzailearekin |
| `One2many` | Zerrenda bat, formularioaren barruan |
| `Many2many` | Zerrenda bat, edo txartelak (`widget="many2many_tags"`) |

**Zein mota aukeratu?** Bi galdera egin behar dira, norabide bakoitzeko bat, eta bi erantzunek batera erabakitzen dute (A eta B bi eredu dira):

| A batek zenbat B ditu? | B batek zenbat A ditu? | Erlazioa | Non definitzen da |
|---|---|---|---|
| Bat | Asko | `Many2one` | A ereduan (`b_id`). Nahi bada, B ereduan alderantzizko `One2many`-a (`a_idak`), B-tik zerrenda ikusteko |
| Asko | Asko | `Many2many` | Bietako batean |
| Bat | Bat | Bat-bat | Odoo-k ez du `One2one` motarik: `Many2one` bat erabiltzen da, eta balio bera bi aldiz ez errepikatzeko murrizketa bat (`UNIQUE`) gehitzen da |

Adibidez: plater batek kategoria **bat** du, eta kategoria batek plater **asko** → `Many2one` plateran (`kategoria_id`), eta `One2many` kategorian (`platera_idak`). Plater batek hornitzaile **asko** ditu, eta hornitzaile batek plater **asko** → `Many2many`.

`One2many` ez da aparteko erabaki bat: beti `Many2one` baten alderantzizkoa da, eta aukerakoa.

Praktikan: saio bat ikastaro batekoa da (P9, `Many2one`), ikastaro batek saio asko ditu (P10, `One2many`), eta saio batek ikasle asko ditu eta ikasle bat saio askotan egon daiteke (P11, `Many2many`).

| Mota | Esanahia | Datu-basean |
|---|---|---|
| `Many2one` | Erregistro hau **beste erregistro bakar batekin** lotzen da (plater bat → kategoria bat) | Zutabe bat, lotutako erregistroaren `id`-arekin |
| `One2many` | Many2one baten **alderantzizkoa** (kategoria bat → bere plater guztiak) | Ezer ez: birtuala da |
| `Many2many` | Erregistro hau **beste hainbatekin** lotzen da, eta alderantziz (plater batek hornitzaile asko; hornitzaile batek plater asko) | Tarteko taula bat |

Adibideetan, `jatetxea` moduluak eredu bakoitzeko fitxategi bat du: `models/jatetxea_platera.py` (`Platera` klasea, `jatetxea.platera`) eta `models/jatetxea_kategoria.py` (`Kategoria` klasea, `jatetxea.kategoria`). Kode bakoitzaren lehen lerroak adierazten du non doan.

##### Many2one

```python
# models/jatetxea_platera.py, Platera klasean
kategoria_id = fields.Many2one(
    'jatetxea.kategoria', string="Kategoria", ondelete='set null')
```

- Lehen argumentua: lotutako eredua.
- `ondelete`: lotutako erregistroa ezabatzean zer gertatzen den. `'set null'` (eremua hutsik geratzen da, lehenetsia), `'cascade'` (hau ere ezabatzen da) edo `'restrict'` (ezin da ezabatu).
- Konbentzioa: izena `_id` atzizkiarekin.
- Python-en: `platera.kategoria_id.name` (lotutako erregistroaren eremuak zuzenean irakurri daitezke).

##### One2many

```python
# models/jatetxea_kategoria.py, Kategoria klasean
platera_idak = fields.One2many('jatetxea.platera', 'kategoria_id', string="Platerak")
```

- Bigarren argumentua: **beste ereduko Many2one eremuaren izena**. Many2one hori gabe ezin da One2many bat egin.
- Konbentzioa: izena `_ids` (edo `_idak`) atzizkiarekin.
- Erregistro-multzo bat itzultzen du.

Kategoriaren formularioan, bere platerren zerrenda txertatu daiteke:

```xml
<!-- views/jatetxea_kategoria_views.xml, kategoriaren formularioan -->
<field name="platera_idak">
    <list>
        <field name="name"/>
        <field name="prezioa"/>
    </list>
</field>
```

##### Many2many

```python
# models/jatetxea_platera.py, Platera klasean
hornitzaile_idak = fields.Many2many('res.partner', string="Hornitzaileak")
```

Odoo-k tarteko taula sortzen du automatikoki. Izena bi ereduen izenetatik ateratzen da: `jatetxea_platera_res_partner_rel`.

##### Odoo-k dakartzan eredu erabilgarriak

| Eredua | Zer da |
|---|---|
| `res.partner` | Kontaktuak (pertsonak eta enpresak) |
| `res.users` | Odoo-ko erabiltzaileak |
| `res.partner.category` | Kontaktuen etiketak |
| `res.company` | Enpresak |

`res.` aurrizkia *resource* (baliabidea) hitzetik dator: Odoo-ren oinarrizko datuen ereduak dira (erabiltzaileak, kontaktuak, enpresak, txanponak...), `base` moduluan definituak.

### 7.3 Praktika

#### P9. Many2one erlazioak

**Helburua:** ereduak elkarrekin lotzea: nor arduratzen den ikastaro batez, nork ematen duen saio bat, eta zein ikastarotakoa den saio bakoitza. Orain arte, ikastaroak eta saioak bakoitza bere kasa zeuden.

- Ikastaro batek **arduradun** bat du (Odoo-ko erabiltzaile bat: `res.users`).
- Saio batek **irakasle** bat du (kontaktu bat: `res.partner`).
- Saio bat **ikastaro** bati lotuta dago.

`models/akademia_ikastaroa.py`, `Ikastaroa` klasean:

```python
    arduradun_id = fields.Many2one(
        'res.users', string="Arduraduna", ondelete='set null', index=True)
```

`models/akademia_saioa.py`, `Saioa` klasean:

```python
    irakaslea_id = fields.Many2one('res.partner', string="Irakaslea")
    ikastaroa_id = fields.Many2one(
        'akademia.ikastaroa', string="Ikastaroa", ondelete='cascade', required=True)
```

> **Kontuz:** `ikastaroa_id` derrigorrezkoa da. Aurreko pausoan saioak sortu badira (ikastarorik gabe, noski), eguneratzeak ez du huts egingo, baina logean errore hau agertuko da: `column "ikastaroa_id" of relation "akademia_saioa" contains null values`. Datu-basean murrizketa ez da aplikatuko. Saihesteko, ezabatu proba-saio horiek eguneratu aurretik.

`views/akademia_ikastaroa_views.xml`. Ikastaroaren **zerrenda bista** berria (formularioaren aurretik):

```xml
    <record model="ir.ui.view" id="ikastaroa_list_view">
        <field name="name">akademia.ikastaroa.list</field>
        <field name="model">akademia.ikastaroa</field>
        <field name="arch" type="xml">
            <list>
                <field name="name"/>
                <field name="arduradun_id"/>
            </list>
        </field>
    </record>
```

Ikastaroaren formularioan, `oe_title` blokearen ondoren (`<notebook>`-aren aurretik), talde berri bat:

```xml
                    <group>
                        <field name="arduradun_id"/>
                    </group>
```

`views/akademia_saioa_views.xml`. Saioaren formularioa, bi zutabetan:

```xml
            <form string="Saioa">
                <sheet>
                    <group>
                        <group string="Orokorra">
                            <field name="ikastaroa_id"/>
                            <field name="name"/>
                            <field name="irakaslea_id"/>
                        </group>
                        <group string="Datak eta asistentzia">
                            <field name="hasiera_data"/>
                            <field name="iraupena"/>
                            <field name="ikasleak"/>
                        </group>
                    </group>
                </sheet>
            </form>
```

`views/akademia_saioa_views.xml`. Saioaren **zerrenda bista** berria (formularioaren aurretik):

```xml
    <record model="ir.ui.view" id="saioa_list_view">
        <field name="name">akademia.saioa.list</field>
        <field name="model">akademia.saioa</field>
        <field name="arch" type="xml">
            <list>
                <field name="name"/>
                <field name="ikastaroa_id"/>
                <field name="irakaslea_id"/>
                <field name="hasiera_data"/>
                <field name="iraupena"/>
                <field name="ikasleak"/>
            </list>
        </field>
    </record>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** ikastaro batean arduradun bat aukeratu daiteke (erabiltzaileen zerrenda). Saioen zerrendak saioaren eremuak erakusten ditu zutabetan, *Ikastaroa* eta *Irakaslea* barne.

![Saioen zerrenda, *Ikastaroa* eta *Irakaslea* zutabeekin.](img/A09_saioak_zerrenda.png)

#### P10. One2many alderantzizko erlazioak

**Helburua:** ikastaro batetik haren saio guztiak ikustea, ikastaroaren formularioan zerrenda gisa. P9ko `ikastaroa_id`-aren alderantzizkoa da: ez du datu berririk gordetzen.

`Ikastaroa` klasean:

```python
    saio_idak = fields.One2many(
        'akademia.saioa', 'ikastaroa_id', string="Saioak")
```

Ikastaroaren formularioan, `notebook` barruan, *Deskribapena* fitxaren ondoren:

```xml
                        <page string="Saioak">
                            <field name="saio_idak">
                                <list>
                                    <field name="name"/>
                                    <field name="irakaslea_id"/>
                                </list>
                            </field>
                        </page>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** ikastaro baten *Saioak* fitxak bere saioak erakusten ditu. Bertatik saio berriak sortu daitezke (*Gehitu lerro bat*).

![Ikastaro baten formularioa, *Saioak* fitxa irekita.](img/A10_ikastaroa_saioak_fitxa.png)

#### P11. Many2many erlazio anitzak

**Helburua:** saio bakoitzean zein ikasle dauden jasotzea. Saio batek ikasle asko ditu, eta ikasle bat saio askotan egon daiteke; horregatik da `Many2many`. Ikasleak kontaktuak dira (`res.partner`).

`models/akademia_saioa.py`, `Saioa` klasean:

```python
    ikasle_idak = fields.Many2many('res.partner', string="Ikasleak")
```

`views/akademia_saioa_views.xml`, Saioaren formularioan, kanpoko `</group>`-aren ondoren (`</sheet>`-aren aurretik):

```xml
                    <notebook>
                        <page string="Ikasleak">
                            <field name="ikasle_idak"/>
                        </page>
                    </notebook>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** saio baten *Ikasleak* fitxan kontaktuak gehitu daitezke.

![Saio baten formularioa, *Ikasleak* fitxa.](img/A11_saioa_ikasleak.png)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P11`.

### 7.4 Galderak

1. Erlazio mota bakoitzak zer sortzen du datu-basean: zutabe bat, ezer ez, ala tarteko taula bat?
2. Zergatik behar du One2many batek Many2one bat beste ereduan?
3. Zer gertatzen da saioekin ikastaro bat ezabatzean, `ondelete='cascade'` dela eta?

---

## 8. blokea: Herentzia

### 8.1 Zer ikasiko da

Lehendik dagoen eredu bat eta bista bat aldatzea modulu propio batetik, jatorrizko kodea ukitu gabe.

### 8.2 Teoria

#### Herentzia

Herentziari esker, lehendik dagoena **modulu propio batetik** aldatu daiteke, jatorrizko kodea ukitu gabe.

##### Ereduen herentzia (`_inherit`)

```python
# models/res_partner.py (heredatutako ereduaren izena: res.partner → res_partner)
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    hornitzailea = fields.Boolean(string="Hornitzailea", default=False)
```

- `_inherit` **`_name` gabe** = lehendik dagoen eredua hedatzen da. Ez da eredu berririk sortzen. `res_partner` taulak zutabe berri bat izango du.
- Eremuak gehitu daitezke, lehendik daudenak aldatu, eta metodoak gehitu edo gainidatzi.
- Ez da CSV lerrorik behar: eredua lehendik dago, bere baimenekin.

##### Bisten herentzia (`inherit_id`)

Ez da bista oso bat berridazten. Aldaketak bakarrik deskribatzen dira:

```xml
<!-- views/res_partner_views.xml -->
<record model="ir.ui.view" id="partner_hornitzailea_form_view">
    <field name="name">res.partner.form.jatetxea</field>
    <field name="model">res.partner</field>
    <field name="inherit_id" ref="base.view_partner_form"/>
    <field name="arch" type="xml">
        <notebook position="inside">
            <page string="Jatetxea">
                <group>
                    <field name="hornitzailea"/>
                </group>
            </page>
        </notebook>
    </field>
</record>
```

- `inherit_id`: heredatzen den bistaren kanpoko IDa (`base.view_partner_form` = kontaktuen formularioa). Bisten IDak garatzaile moduan ikusi daitezke: zabaldu *Debug* menua (goiburuan eskuinean agertzen den debug botoia sakatuta) IDa lortu nahi den bistan → *View: Form*. Aukeraren izena uneko bistaren araberakoa da: zerrendan *View: List* agertzen da; formularioaren IDa lortzeko, erregistro bat ireki behar da lehenik (adibidez, kontaktu bat). Irekitzen den leihoan, *External ID* eremuak bistaren IDa erakusten du.
- Elementu bat aurkitzeko bi modu daude:

```xml
<!-- heredatutako bistaren arch eremuan -->
<!-- Elementuaren izenarekin (laburra) -->
<field name="email" position="after">
    <field name="hornitzailea"/>
</field>

<!-- XPath adierazpenarekin (malguagoa) -->
<xpath expr="//field[@name='email']" position="after">
    <field name="hornitzailea"/>
</xpath>
```

| `position` | Zer egiten du |
|---|---|
| `inside` | Elementuaren barruan, amaieran |
| `after` | Elementuaren ondoren |
| `before` | Elementuaren aurretik |
| `replace` | Elementua ordezkatu |
| `attributes` | Elementuaren atributuak aldatu: `<attribute name="required">1</attribute>` |

XPath adierazpenak **elementu bakar bat** aurkitu behar du. Ez badu ezer aurkitzen, errorea agertzen da.

### 8.3 Praktika

#### P12. Lehendik dagoen edukia aldatu (herentzia)

**Helburua:** Odoo-ren kontaktuak (`res.partner`) akademiaren beharretara egokitzea, haien kodea ukitu gabe. Bi informazio falta zaizkie: kontaktua irakaslea den ala ez (P13n, irakasleen zerrenda iragazteko erabiliko da), eta ikasle gisa zein saiotara joan den (kontaktutik bertatik ikusteko, saioak banan-banan ireki gabe).

- Kontaktuei (`res.partner`) bi eremu gehitu: `irakaslea` (bai/ez) eta `saio_idak` (bertaratu den saioak).
- Kontaktuaren formularioan fitxa berri bat agertzea.
- *Konfigurazioa* → *Kontaktuak* menua gehitzea.

Sortu `models/res_partner.py` (Odoo-ren konbentzioa: heredatutako ereduaren izena, puntua azpimarra bihurtuta):

```python
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    irakaslea = fields.Boolean(string="Irakaslea", default=False)
    saio_idak = fields.Many2many(
        'akademia.saioa', string="Bertaratutako saioak", readonly=True)
```

`saio_idak` eremuak Saioaren `ikasle_idak` eremuaren **tarteko taula bera** erabiltzen du (biek `res.partner` eta `akademia.saioa` lotzen dituzte). Horregatik, kontaktua **ikasle gisa** bertaratu den saioak erakusten ditu.

`models/__init__.py`:

```python
from . import akademia_ikastaroa
from . import akademia_saioa
from . import res_partner
```

Sortu `views/res_partner_views.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <!-- Kontaktuaren formularioa heredatu: fitxa berri bat gehitu -->
    <record model="ir.ui.view" id="partner_irakaslea_form_view">
        <field name="name">res.partner.form.akademia</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <notebook position="inside">
                <page string="Akademia">
                    <group>
                        <field name="irakaslea"/>
                        <field name="saio_idak"/>
                    </group>
                </page>
            </notebook>
        </field>
    </record>

    <record model="ir.actions.act_window" id="kontaktu_list_action">
        <field name="name">Kontaktuak</field>
        <field name="res_model">res.partner</field>
        <field name="view_mode">list,form</field>
    </record>

    <menuitem id="konfigurazio_menu" name="Konfigurazioa"
              parent="menu_root" sequence="90"/>
    <menuitem id="kontaktu_menu" name="Kontaktuak"
              parent="konfigurazio_menu" action="kontaktu_list_action"/>
</odoo>
```

`menu_root` beste fitxategi batean dago (`akademia_ikastaroa_views.xml`), baina modulu berean. Horregatik `akademia_ikastaroa_views.xml`-k manifestuan **lehenago** egon behar du:

```python
    'data': [
        'security/ir.model.access.csv',
        'views/akademia_ikastaroa_views.xml',
        'views/akademia_saioa_views.xml',
        'views/res_partner_views.xml',
        'data/akademia_ikastaroa_data.xml',
    ],
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** *Konfigurazioa* → *Kontaktuak* menua agertzen da. Kontaktu baten formularioak *Akademia* fitxa du, *Irakaslea* laukitxoarekin eta bertaratutako saioekin.

![Kontaktu baten formularioa, *Akademia* fitxa irekita.](img/A12_kontaktua_akademia_fitxa.png)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P12`.

### 8.4 Galderak

1. Zer alde dago `_name` eta `_inherit` erabiltzearen artean?
2. Zergatik ez da CSV lerrorik behar `res.partner` heredatzean?
3. Bista heredatzean, zer egiten du `position="inside"` aukerak? Eta `position="after"` aukerak?

---

## 9. blokea: Domeinuak

### 9.1 Zer ikasiko da

Erregistroak iragazteko baldintzak idaztea, eta Many2one eremu baten aukerak mugatzea.

### 9.2 Teoria

#### Domeinuak

**Domeinu** bat erregistroak iragazteko baldintza-zerrenda bat da. Baldintza bakoitza tupla bat da: `(eremua, eragilea, balioa)`.

```python
[('hornitzailea', '=', True)]
```

| Eragilea | Esanahia |
|---|---|
| `=`, `!=`, `>`, `>=`, `<`, `<=` | Konparaketak |
| `like`, `ilike` | Testua barnean du (`ilike`: maiuskula/minuskulak kontuan hartu gabe) |
| `in`, `not in` | Zerrenda batean dago |

**Eragile logikoak** aurrizki gisa idazten dira (argumentuen **aurretik**):
- Defektuz, baldintzak **AND** bidez konbinatzen dira.
- `'|'` = OR, hurrengo **bi** baldintzen artean.
- `'&'` = AND (esplizitua).
- `'!'` = NOT, hurrengo baldintzaren gainean.

```python
# Hornitzailea markatuta dutenak EDO "Hornitzaile" duen etiketa bat dutenak
['|', ('hornitzailea', '=', True), ('category_id.name', 'ilike', "Hornitzaile")]
```

`category_id.name`: puntuaren bidez erlazio batetik beste ereduko eremu batera iristen gara.

**Erabilera nagusia**: Many2one eremu batean aukerak mugatzea.

```python
# models/jatetxea_platera.py, Platera klasean
hornitzaile_nagusia_id = fields.Many2one(
    'res.partner', string="Hornitzaile nagusia", domain=[('hornitzailea', '=', True)])
```

### 9.3 Praktika

#### P13. Domeinuak eremu erlazionaletan

**Helburua:** saio baten irakaslea aukeratzean, *Irakaslea* markatuta duten kontaktuak bakarrik agertzea. Orain arte, edozein kontaktu aukeratu daiteke irakasle gisa.

`models/akademia_saioa.py`, `Saioa` klasean, aldatu `irakaslea_id`:

```python
    irakaslea_id = fields.Many2one(
        'res.partner', string="Irakaslea",
        domain=[('irakaslea', '=', True)])
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** sortu bi kontaktu, bat *Irakaslea* markatuta eta bestea ez. Saio batean irakaslea aukeratzean, lehena bakarrik agertzen da.

#### P14. Domeinu konplexuagoak

**Helburua:** irakasleen zerrenda zabaltzea. Irakasle izan daitezke *Irakaslea* markatuta dutenak **edo** "Monitorea" duen etiketaren bat dutenak. Bi etiketa sortuko dira: *Monitorea / 1 maila* eta *Monitorea / 2 maila*.

`models/akademia_saioa.py`, `Saioa` klasean:

```python
    irakaslea_id = fields.Many2one(
        'res.partner', string="Irakaslea",
        domain=['|', ('irakaslea', '=', True),
                ('category_id.name', 'ilike', "Monitorea")])
```

`views/res_partner_views.xml`, amaieran (`</odoo>` aurretik), etiketak kudeatzeko ekintza eta menua:

```xml
    <record model="ir.actions.act_window" id="kontaktu_kategoria_list_action">
        <field name="name">Kontaktu etiketak</field>
        <field name="res_model">res.partner.category</field>
        <field name="view_mode">list,form</field>
    </record>
    <menuitem id="kontaktu_kategoria_menu" name="Kontaktu etiketak"
              parent="konfigurazio_menu" action="kontaktu_kategoria_list_action"/>
```

Etiketak **datuak** direnez (erregistroak): `data/` karpetan idatziko dira, P3ko ikastaroak bezala. Odoo-k datuak eredu bakoitzeko fitxategi batean antolatzen ditu, `data/<eredua>_data.xml` izenarekin. Sortu `data/res_partner_category_data.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <record model="res.partner.category" id="monitorea1">
        <field name="name">Monitorea / 1 maila</field>
    </record>
    <record model="res.partner.category" id="monitorea2">
        <field name="name">Monitorea / 2 maila</field>
    </record>
</odoo>
```

`__manifest__.py`, `data` zerrendan, `data/akademia_ikastaroa_data.xml` lerroaren ondoren:

```python
        'data/res_partner_category_data.xml',
```

Python fitxategi bat aldatu da eta manifestua ere bai: `docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** sortu kontaktu bat *Irakaslea* markatu gabe, baina *Monitorea / 1 maila* etiketarekin. Saio batean irakaslea aukeratzean, agertu egiten da. Etiketarik eta markarik gabeko kontaktuak ez dira agertzen.

![Irakasleak eta monitoreak](img/A14a_irakasle_eta_monitoreak.png) 

![Saio baten *Irakaslea* eremuaren zerrenda zabalduta, irakasleak eta monitoreak bakarrik erakusten.](img/A14_irakaslea_aukeratu.png) 


**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P14`.

### 9.4 Galderak

1. Nola idazten da "A edo B" domeinu batean? Zergatik doa eragilea baldintzen aurretik?
2. Zer esan nahi du `category_id.name` adierazpenak?
3. Zein da `like` eta `ilike` eragileen arteko aldea?

---

## 10. blokea: Kalkulatutako eremuak eta aurrezarritako balioak

### 10.1 Zer ikasiko da

Metodo batekin kalkulatutako balioak dituzten eremuak sortzea, eta erregistro berriei balio lehenetsiak ematea.

### 10.2 Teoria

#### Kalkulatutako eremuak eta aurrezarritako balioak

##### Kalkulatutako eremuak (`compute`)

Eremu baten balioa ez da gordetzen: metodo batek kalkulatzen du.

```python
# models/jatetxea_platera.py 
from odoo import api, fields, models

class Platera(models.Model):
    # ...
    kaloriak = fields.Integer(string="Kaloriak")

    # ...
    kaloria_maila = fields.Char(
        string="Kaloria-maila",
        compute='_compute_kaloria_maila')

    @api.depends('kaloriak')
    def _compute_kaloria_maila(self):
        for platera in self:
            if platera.kaloriak > 600:
                platera.kaloria_maila = "Altua"
            else:
                platera.kaloria_maila = "Normala"
```

- `compute='metodoaren_izena'`. Konbentzioa: `_compute_<eremua>`.
- `self` eredu horretako **erregistro-multzoa** da. `for` bat erabili korritzeko.
- Kalkulatutako eremuari **erregistro guztietarako** esleitu behar zaio **balio bat**, adar guztietan. Bestela errorea: `Compute method failed to assign`.
- `@api.depends(...)`: parentesi arteko eremuren bat aldatzean birkalkulatu. Erlazioen bidez ere bai: `@api.depends('kategoria_id.name')`.
- Lehenetsiz, ez da datu-basean gordetzen. `store=True` jarriz gero gordetzen da, eta ordenatu eta bilatu daiteke.
- `len(erregistroak)`: erregistro-multzo bateko elementu kopurua. Adibidez, `len(platera.hornitzaile_idak)`.
- 0–100 arteko zenbaki bat barra gisa erakusteko: `widget="progressbar"` (adibidez, `<field name="ehunekoa" widget="progressbar"/>`).

##### Aurrezarritako balioak (`default`)

```python
# models/jatetxea_platera.py, Platera klasean
eskuragarri = fields.Boolean(default=True)
sortze_data = fields.Date(default=fields.Date.today)
sukaldaria_id = fields.Many2one('res.users', default=lambda self: self.env.user)
```

- Balio finko bat (`True`, `0`, `"Ezezaguna"`) edo **funtzio** bat.
- `fields.Date.today` **parentesirik gabe**: funtzioa erregistro bakoitza sortzean deitzen da. `fields.Date.today()` idatziz gero, zerbitzaria abiarazi zen eguna geratuko litzateke finko.
- `lambda self: self.env.user`: `lambda` izenik gabeko funtzio labur bat da, lerro bakar batean idatzia. Hau eta `def erabiltzailea(self): return self.env.user` gauza bera dira. Odoo-k erregistroa sortzean deitzen dio, eta `self.env.user` uneko erabiltzailea da.

### 10.3 Praktika

#### P15. Kalkulatutako eremuak

**Helburua:** saio bakoitzean bertaratutako ikasleen ehunekoa erakustea (zerrendako ikasleak / ikasle kopurua), saioa zenbateraino betetzen den eskuz kalkulatu gabe ikusteko.

`models/akademia_saioa.py`, lehenengo lerroa (inportazioa): gehitu `api`:

```python
from odoo import api, fields, models
```

`models/akademia_saioa.py`, `Saioa` klasean:

```python
    bertaratutako_ikasleak = fields.Float(
        string="Bertaratutako ikasleak (%)",
        compute='_compute_bertaratutako_ikasleak')

    @api.depends('ikasleak', 'ikasle_idak')
    def _compute_bertaratutako_ikasleak(self):
        for saioa in self:
            if not saioa.ikasleak:
                saioa.bertaratutako_ikasleak = 0.0
            else:
                saioa.bertaratutako_ikasleak = (
                    100.0 * len(saioa.ikasle_idak) / saioa.ikasleak)
```

`views/akademia_saioa_views.xml`, Saioaren formularioan, `ikasleak` eremuaren ondoren:

```xml
                            <field name="bertaratutako_ikasleak" widget="progressbar"/>
```

`views/akademia_saioa_views.xml`, Saioaren zerrendan, `ikasleak` eremuaren ondoren:

```xml
                <field name="bertaratutako_ikasleak" widget="progressbar"/>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** saio batean *Ikasle kopurua* = 4 jarri eta 3 ikasle gehitu: barrak % 75 erakusten du. Ikasle bat gehitu edo kentzean, barra berehala aldatzen da (gorde gabe ere).

![Saioen zerrenda, bertaratutako ikasleen barrarekin.](img/A15_saioa_progressbar.png) 

#### P16. Aurrezarritako balioak

**Helburua:** saio berri bat sortzean ohiko balioak beteta egotea (gaurko data, aktibo), erabiltzaileak idatzi behar ez ditzan.

- `hasiera_data`: gaurko data lehenetsita.
- `aktibo` eremu berria, `True` lehenetsita.

`models/akademia_saioa.py`, `Saioa` klasean, aldatu `hasiera_data` eta gehitu `aktibo`:

```python
    hasiera_data = fields.Date(string="Hasiera data", default=fields.Date.today)
    aktibo = fields.Boolean(string="Aktibo", default=True)
```

`views/akademia_saioa_views.xml`, Saioaren formularioan, *Orokorra* taldean, `irakaslea_id` eremuaren ondoren:

```xml
                            <field name="aktibo"/>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** saio berri bat sortzean, *Hasiera data* gaurko data da eta *Aktibo* markatuta dago.

![Saio berri baten formularioa, gaurko data eta *Aktibo* markatuta.](img/A16_saio_berria.png)

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P16`.

### 10.4 Galderak

1. Zergatik korritzen da `self` `for` batekin kalkulu-metodo batean?
2. Zer gertatzen da kalkulu-metodoak `else` adarrean balioa esleitzen ez badu?
3. Zergatik idazten da `fields.Date.today` parentesirik gabe `default` atributuan?

---

## 11. blokea: Egoerak eta botoiak

### 11.1 Zer ikasiko da

Erregistro baten egoera (`Selection` eremua) formularioko botoiekin aldatzea: botoi bakoitzak ereduaren metodo bat exekutatzen du.

### 11.2 Teoria

#### Egoerak eta botoiak

Erregistro askok bizi-ziklo bat dute: hasteko, zirriborro moduan gordetzen da eskaera, ondoren, baieztatu egiten da eta, azkenik, egindakotzat ematen da. Odoo-n hiru elementurekin egiten da:

1. **Egoera**: `Selection` eremu bat. Konbentzioz, `state` izena du.
2. **Metodoak**: egoera aldatzen duen metodoa, aldaketa bakoitzeko bat.
3. **Botoiak**: formularioaren `<header>`-ean kokatu ohi dira. Botoi bakoitzak metodo bati deitzen dio.

##### Egoera eta metodoak (Python)

```python
# models/jatetxea_platera.py, Platera klasean
state = fields.Selection([
    ('prestatzen', "Prestatzen"),
    ('menuan', "Menuan"),
    ('kenduta', "Kenduta"),
], string="Egoera", default='prestatzen')

def action_menuan_jarri(self):
    for platera in self:
        platera.state = 'menuan'

def action_kendu(self):
    for platera in self:
        platera.state = 'kenduta'
```

- `Selection`: aukera bakoitza `('gakoa', "Etiketa")` bikote bat da. Datu-basean gakoa gordetzen da; interfazean, etiketa erakusten da.
- `default`: erregistro berrien hasierako egoera. Eremua lehendik erregistroak dituen eredu bati gehitzean, Odoo-k balio hori ematen die lehendik daudenei ere.
- Metodoek ez dute dekoratzailerik. `self` ereduaren erregistro-multzoa da: `for` bidez korritzen da, 10. blokeko `compute` metodoetan bezala.
- Metodoaren izena ezin da `_` ikurrarekin hasi: horrela hasten diren metodoak pribatuak dira, eta botoiek ezin diete deitu. Konbentzioa: `action_<zer>`.

##### Botoiak (`<header>`)

```xml
<!-- views/jatetxea_platera_views.xml, formulario-bistaren arch eremuan -->
<form string="Platera">
    <header>
        <button name="action_menuan_jarri" type="object" string="Menuan jarri"
                class="oe_highlight" invisible="state != 'prestatzen'"/>
        <button name="action_kendu" type="object" string="Menutik kendu"
                invisible="state != 'menuan'"/>
        <field name="state" widget="statusbar"/>
    </header>
    <sheet>
        <!-- formularioaren gainerako edukia -->
    </sheet>
</form>
```

| Elementua edo atributua | Esanahia |
|---|---|
| `<header>` | Formularioaren goiko barra. `<form>`-en barruan doa, `<sheet>`-en aurretik |
| `type="object"` | Botoia sakatzean, ereduaren metodo bat exekutatzen da. `name` = metodoaren izena |
| `string` | Botoiaren testua |
| `class="oe_highlight"` | Botoi nagusia, kolorez nabarmenduta |
| `invisible="state != 'prestatzen'"` | Botoia egoera horretan bakarrik ikusten da (5. blokeko `invisible` adierazpenak) |
| `<field name="state" widget="statusbar"/>` | Egoerak barra gisa, uneko egoera nabarmenduta |

- Ez da kontrolatzailerik (`controllers/`) behar: Odoo-k berak deitzen dio metodoari. Metodoa amaitzean, formularioa berriro kargatzen da eta egoera berria ikusten da.
- Metodoa ereduan ez badago, *Upgrade*-k errorea ematen du: `action_x is not a valid action on jatetxea.platera`.
- `type="action"` ere badago: botoiak ekintza bat irekitzen du, menu batek bezala (`name="%(ekintzaren_id)d"`). 

### 11.3 Praktika

#### P17. Saioaren egoerak

**Helburua:** saio batek hiru egoera ditu: *Zirriborroa* → *Baieztatuta* → *Eginda*. Formularioko botoiekin aldatzen dira.

`models/akademia_saioa.py`, `Saioa` klasean, `ikasle_idak` eremuaren ondoren:

```python
    state = fields.Selection([
        ('zirriborroa', "Zirriborroa"),
        ('baieztatuta', "Baieztatuta"),
        ('eginda', "Eginda"),
    ], string="Egoera", default='zirriborroa')
```

`models/akademia_saioa.py`, `Saioa` klasearen amaieran:

```python
    def action_baieztatu(self):
        for saioa in self:
            saioa.state = 'baieztatuta'

    def action_eginda(self):
        for saioa in self:
            saioa.state = 'eginda'

    def action_zirriborroa(self):
        for saioa in self:
            saioa.state = 'zirriborroa'
```

`views/akademia_saioa_views.xml`, Saioaren formularioan, `<form string="Saioa">` lerroaren ondoren eta `<sheet>` baino lehen:

```xml
                <header>
                    <button name="action_baieztatu" type="object" string="Baieztatu"
                            class="oe_highlight" invisible="state != 'zirriborroa'"/>
                    <button name="action_eginda" type="object" string="Markatu eginda"
                            class="oe_highlight" invisible="state != 'baieztatuta'"/>
                    <button name="action_zirriborroa" type="object" string="Zirriborrora itzuli"
                            invisible="state == 'zirriborroa'"/>
                    <field name="state" widget="statusbar"/>
                </header>
```

`docker compose restart web`, eta freskatu nabigatzailea (F5).

**Egiaztatu:** saio bat ireki: goian *Zirriborroa* egoera eta *Baieztatu* botoia agertzen dira. Botoia sakatzean, egoera *Baieztatuta* bihurtzen da, eta *Markatu eginda* eta *Zirriborrora itzuli* botoiak agertzen dira. Lehendik zeuden saioak *Zirriborroa* egoeran daude.

![Saio baten formularioa, egoera-barra eta botoiekin.](img/A17_saioa_egoerak.png)

#### Amaierako egitura

```
akademia/
├── __init__.py                          from . import models
├── __manifest__.py
├── models/
│   ├── __init__.py                      akademia_ikastaroa, akademia_saioa, res_partner inportatzen ditu
│   ├── akademia_ikastaroa.py            Ikastaroa
│   ├── akademia_saioa.py                Saioa (egoerak eta botoiak barne)
│   └── res_partner.py                   ResPartner (_inherit res.partner)
├── security/
│   └── ir.model.access.csv              2 lerro (ikastaroa, saioa)
├── data/
│   ├── akademia_ikastaroa_data.xml      5 ikastaro
│   └── res_partner_category_data.xml    2 etiketa (Monitorea)
└── views/
    ├── akademia_ikastaroa_views.xml     Ikastaroa: bistak (list, form, search), ekintza, menu_root eta menua
    ├── akademia_saioa_views.xml         Saioa: bistak (list, form), ekintza, menua
    └── res_partner_views.xml            herentzia, Konfigurazioa menua, etiketen ekintza eta menua
```

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P17`.

### 11.4 Galderak

1. Nola ezkutatzen da botoi bat egoeraren arabera Odoo 19n?
2. Non idazten da `type="object"` botoi batek exekutatzen duen kodea? Zer gertatzen da metodoa ez badago?
3. Zer gordetzen da datu-basean `Selection` eremu batean: gakoa ala etiketa?

---

## 12. blokea (aukerakoa): Web kontrolatzaileak

> **Bloke osagarria eta aukerakoa da**, 11. blokea amaitu dutenentzat.

### 12.1 Zer ikasiko da

URL bati erantzuten dion kodea idaztea (kontrolatzaile bat), eta moduluaren datuak HTML orri batean erakustea (QWeb txantiloiak), Odoo-ren interfazetik kanpo.

### 12.2 Teoria

#### Kontrolatzaileak

Orain arte dena Odoo-ren interfazearen barruan egin da: menuak, ekintzak eta bistak. **Kontrolatzaile** bat URL bati erantzuten dion Python kodea da: nabigatzailean `http://localhost:8069/jatetxea` idaztean, Odoo-k metodo bat exekutatzen du, eta haren emaitza bidaltzen dio nabigatzaileari. Web orriak egiteko edo beste aplikazio batzuei datuak emateko erabiltzen dira. 11. blokeko botoiek ez dute kontrolatzailerik behar.

```python
# controllers/main.py
from odoo import http
from odoo.http import request


class Jatetxea(http.Controller):

    @http.route('/jatetxea', auth='user')
    def index(self, **kw):
        return "Ongi etorri jatetxera!"
```

- `http.Controller`: kontrolatzaile-klase guztien oinarria.
- `@http.route(URLa, auth=...)`: metodoa zein URLri lotzen zaion.
- Itzultzen den testua nabigatzailera bidaltzen da.
- `**kw`: URLko parametroak (`?izena=...`). Erabiltzen ez badira ere, jartzen da.

| `auth` | Nor sartu daiteke |
|---|---|
| `'user'` | Saioa hasita duten erabiltzaileek. Saiorik gabe, Odoo-k saio-hasierara bidaltzen du |
| `'public'` | Edonork, saiorik gabe ere. Moduluaren baimenak (CSVa) barne-erabiltzaileentzat bakarrik direnez, saiorik gabe datuak irakurtzean errorea ematen du (`AccessError`) |
| `'none'` | Datu-baserik gabe ere (kasu berezietarako) |

**Fitxategiak** ([Fitxategien izenak](#fitxategien-izenak)): Odoo-ren konbentzioa `controllers/main.py` da. `controllers/__init__.py`-k `from . import main` du, eta moduluaren erroko `__init__.py`-k `from . import controllers`. Python denez, aldaketa bakoitzaren ondoren: `docker compose restart web`.

#### Datuak irakurri: `request.env`

Kontrolatzaile batean, `request.env['jatetxea.platera']` eredua da, Python-etik erabiltzeko. `.search([])` metodoak erregistro guztiak itzultzen ditu (edo domeinu bat betetzen dutenak, 9. blokea), saioa hasita duen erabiltzailearen baimenekin.

#### QWeb txantiloiak

HTML orri bat itzultzeko, **txantiloi** bat erabiltzen da. XML fitxategi batean definitzen da (`views/<eredua>_templates.xml`), eta manifestuko `data` zerrendan gehitzen da.

```python
# controllers/main.py, Jatetxea klasean
    @http.route('/jatetxea/platerak', auth='user')
    def platerak(self, **kw):
        platerak = request.env['jatetxea.platera'].search([])
        return request.render('jatetxea.platera_zerrenda', {
            'platerak': platerak,
        })
```

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- views/jatetxea_platera_templates.xml -->
<odoo>
    <template id="platera_zerrenda" name="Platerren zerrenda">
        <h1>Platerak</h1>
        <ul>
            <t t-foreach="platerak" t-as="platera">
                <li>
                    <a t-attf-href="/jatetxea/platerak/{{ platera.id }}">
                        <t t-out="platera.name"/>
                    </a>
                </li>
            </t>
        </ul>
    </template>
</odoo>
```

- `request.render('modulua.txantiloia', {...})`: txantiloia erabiltzen du, eta hiztegiko aldagaiak (`platerak`) txantiloian erabili daitezke.

| QWeb | Zer egiten du |
|---|---|
| `<t t-foreach="platerak" t-as="platera">` | Begizta: elementu bakoitzeko errepikatzen da, `platera` aldagaian |
| `<t t-out="platera.name"/>` | Balio bat idazten du. Odoo-k HTML karaktere bereziak babesten ditu (segurua da) |
| `t-if="..."` / `t-else=""` | Baldintza: elementua baldintza betetzen bada bakarrik agertzen da |
| `t-attf-href="/.../{{ platera.id }}"` | Atributu bat, `{{ }}` arteko balioekin |
| `<t>` | Elementu hutsa: ez da HTMLn agertzen, haren edukia bakarrik |

#### URLko parametroak

```python
# controllers/main.py, Jatetxea klasean
    @http.route('/jatetxea/platerak/<model("jatetxea.platera"):platera>', auth='user')
    def platera(self, platera, **kw):
        return request.render('jatetxea.platera_fitxa', {
            'platera': platera,
        })
```

```xml
<!-- views/jatetxea_platera_templates.xml, platera_zerrenda txantiloiaren ondoren -->
    <template id="platera_fitxa" name="Plateraren fitxa">
        <h1><t t-out="platera.name"/></h1>
        <p>Kategoria: <t t-out="platera.kategoria_id.name"/></p>
        <p t-if="platera.osagaiak"><t t-out="platera.osagaiak"/></p>
        <p t-else="">Osagairik ez.</p>
        <p><a href="/jatetxea/platerak">Platerren zerrendara itzuli</a></p>
    </template>
```

- `<model("jatetxea.platera"):platera>`: URLko zenbakia (`/jatetxea/platerak/3`) erregistro bihurtzen du, eta metodoari `platera` argumentu gisa pasatzen dio. Erregistro hori ez badago, 404 errorea.
- `<int:zenbakia>`: zenbaki oso bat, erregistro bihurtu gabe.
- Txantiloian, erlazioen bidez ere irakurtzen da: `platera.kategoria_id.name`.

### 12.3 Praktika

#### P18. Lehen kontrolatzailea

**Helburua:** `http://localhost:8069/akademia` helbideak testu bat erakustea, kontrolatzaile baten bidez.

Sortu `controllers/main.py`:

```python
from odoo import http
from odoo.http import request


class Akademia(http.Controller):

    @http.route('/akademia', auth='user')
    def index(self, **kw):
        return "Kaixo, Akademia!"
```

Sortu `controllers/__init__.py`:

```python
from . import main
```

Moduluaren erroko `__init__.py`:

```python
from . import controllers
from . import models
```

`docker compose restart web`.

**Egiaztatu:** `http://localhost:8069/akademia` helbidean "Kaixo, Akademia!" agertzen da. Saioa itxita (edo leiho pribatu batean), saio-hasierara bidaltzen du.

#### P19. Ikastaroen zerrenda (QWeb)

**Helburua:** `/akademia/ikastaroak` helbidean ikastaroen zerrenda erakustea, HTML orri batean.

`controllers/main.py`, `Akademia` klasean:

```python
    @http.route('/akademia/ikastaroak', auth='user')
    def ikastaroak(self, **kw):
        ikastaroak = request.env['akademia.ikastaroa'].search([])
        return request.render('akademia.ikastaroa_zerrenda', {
            'ikastaroak': ikastaroak,
        })
```

Sortu `views/akademia_ikastaroa_templates.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <template id="ikastaroa_zerrenda" name="Ikastaroen zerrenda">
        <h1>Ikastaroak</h1>
        <ul>
            <t t-foreach="ikastaroak" t-as="ikastaroa">
                <li>
                    <a t-attf-href="/akademia/ikastaroak/{{ ikastaroa.id }}">
                        <t t-out="ikastaroa.name"/>
                    </a>
                </li>
            </t>
        </ul>
    </template>
</odoo>
```

`__manifest__.py`, `data` zerrendan, `views/res_partner_views.xml` lerroaren ondoren:

```python
        'views/akademia_ikastaroa_templates.xml',
```

Python eta manifestua aldatu dira: `docker compose restart web`.

**Egiaztatu:** `http://localhost:8069/akademia/ikastaroak` helbidean bost ikastaroak agertzen dira, esteka gisa.

#### P20. Ikastaro baten fitxa

**Helburua:** ikastaro baten esteka sakatzean, haren datuak eta saioak erakustea.

`controllers/main.py`, `Akademia` klasean:

```python
    @http.route('/akademia/ikastaroak/<model("akademia.ikastaroa"):ikastaroa>', auth='user')
    def ikastaroa(self, ikastaroa, **kw):
        return request.render('akademia.ikastaroa_fitxa', {
            'ikastaroa': ikastaroa,
        })
```

`views/akademia_ikastaroa_templates.xml`, `ikastaroa_zerrenda` txantiloiaren ondoren:

```xml
    <template id="ikastaroa_fitxa" name="Ikastaroaren fitxa">
        <h1><t t-out="ikastaroa.name"/></h1>
        <p><t t-out="ikastaroa.deskribapena"/></p>
        <p>Arduraduna: <t t-out="ikastaroa.arduradun_id.name"/></p>
        <h2>Saioak</h2>
        <p t-if="not ikastaroa.saio_idak">Ikastaro honek ez du saiorik.</p>
        <ul t-else="">
            <li t-foreach="ikastaroa.saio_idak" t-as="saioa">
                <t t-out="saioa.name"/> (<t t-out="saioa.hasiera_data"/>):
                <t t-out="saioa.irakaslea_id.name"/>
            </li>
        </ul>
        <p><a href="/akademia/ikastaroak">Ikastaroen zerrendara itzuli</a></p>
    </template>
```

`docker compose restart web`.

**Egiaztatu:** zerrendako ikastaro bat sakatzean, haren izena, deskribapena, arduraduna eta saioak agertzen dira. Saiorik gabeko ikastaro batean, "Ikastaro honek ez du saiorik." `/akademia/ikastaroak/999` bezalako helbide batek 404 errorea ematen du.

**Egiaztatu automatikoki:** `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P20`.

### 12.4 Galderak

1. Zertan desberdintzen dira kontrolatzaile bat eta 11. blokeko `type="object"` botoi bat?
2. Zer gertatzen da `/akademia` saiorik gabe irekitzean? Zergatik?
3. Zertarako da `t-foreach`-eko `t-as` atributua?

---

## Eranskinak

### E.1 Ohiko erroreak eta traceback-ak irakurtzea

`akademia` moduluan, `egiaztatu.py` script-ak errore asko detektatzen ditu automatikoki (Python sintaxia, XML gaizki eratua, `<tree>`, CSV lerro faltak, ekintza eta menuen ordena...): `docker compose exec web python3 /mnt/extra-addons/egiaztatu.py`. Ikus [Egiaztatu automatikoki](#egiaztatu-automatikoki-egiaztatupy).

#### Traceback bat irakurtzea

Odoo-k errore bat ematen duenean, **traceback** luze bat erakusten du. Ez irakurri goitik behera. Hasi **amaieratik**:

1. **Azken lerroa(k)**: zer gertatu den. Adibidez, `ValueError: External ID not found in the system: akademia.saioa_list_action`.
2. **`while parsing ...`**: zein fitxategi eta zein lerro. Adibidez, `/mnt/extra-addons/akademia/views/akademia_ikastaroa_views.xml:57`.
3. Batzuetan, errorea eragin duen XML elementua ere agertzen da.

Instalazio-erroreak `docker compose logs -f web` komandoarekin ere ikusi daitezke.

#### Ohiko erroreak

| Errorea | Esanahia | Non begiratu |
|---|---|---|
| `External ID not found in the system: X` | XMLak oraindik existitzen ez den zerbait aipatzen du | Ordena (ekintza menua baino lehen?), idazkera, iruzkinduta dagoen zerbait? |
| `Invalid view type: 'tree'` | Odoo 18tik aurrera `<tree>` ez da existitzen | `<tree>` → `<list>` |
| `Invalid field 'X' in 'Y'` | Eremu hori ez dago eredu horretan | Idazkera. Python fitxategia inportatu da? Berrabiarazi da? |
| `Field "X" does not exist in model "Y"` | Bistak ereduak ez duen eremu bat erabiltzen du | **Python aldatu da, baina ez da berrabiarazi** |
| `IndentationError` | Python koskak gaizki | Klase baten lerro guztiek koska bera (4 espazio) |
| `SyntaxError` | Python gaizki idatzita | Komatxoak, parentesiak, komak |
| `XMLSyntaxError` / `ParseError` | XMLa gaizki eratuta | Etiketa bat itxi gabe? Komatxo kurbatuak (`“ ”`)? |
| `Compute method failed to assign` | Kalkulu-metodoak ez dio balio bat esleitu erregistro guztiei | Adar guztietan (`if`/`else`) esleitzen da? |
| Eredua ez da menuan agertzen | Baimenik ez | CSVa manifestuan? `model_id:id` zuzena? |
| Modulua ez da *Apps* atalean agertzen | Odoo-k ez du ikusten | *Update Apps List*, "Apps" iragazkia kendu, karpeta `addons` barruan? |
| Aldaketak ez dira ikusten | Modulua ez da eguneratu, edo nabigatzailea ez da freskatu | Freskatu nabigatzailea (F5). Ez bada aski, `docker compose restart web`. Berdin jarraitzen badu, logak begiratu: abiaraztean errore bat egon daiteke |
| `UndefinedColumn: column X does not exist` | Python-ek eremua ezagutzen du, baina datu-basean ez dago zutabea: berrabiarazi da, baina modulua ez da eguneratu | `docker-compose.yml`-n `-u akademia` dago? Aldatu ondoren `docker compose up -d` egin zen? Logetan, abiaraztean errorerik? |

#### Kodea kopiatzean kontuz

Testu-prozesadoreek (Word, PDF) **komatxo kurbatuak** (`“ ”`, `‘ ’`) eta koska okerrak sartzen dituzte. Kodean beti `"` eta `'` erabili behar dira, eta koskak espazioekin egin.

### E.2 Bertsio zaharretako kodea Odoo 19ra egokitzea

Odoo-ren tutorial, bideo eta foro asko bertsio zaharretakoak dira. Hauek dira aldaketa nagusiak:

| Bertsio zaharretan | Odoo 19n | Noiztik |
|---|---|---|
| `<tree>` | `<list>` | 18 |
| `view_mode`: `tree,form` | `list,form` | 18 |
| `<field name="view_type">form</field>` (ekintzetan) | Ezabatu (errorea ematen du) | 13 |
| `@api.multi`, `@api.one` | Ezabatu (errorea ematen du) | 13 |
| `attrs="{'invisible': [('state', '=', 'done')]}"` | `invisible="state == 'done'"` | 17 |
| `states="draft,done"` (botoietan) | `invisible="state not in ('draft', 'done')"` | 17 |
| `name_get()` | `_compute_display_name()` | 17 |
| `_sql_constraints = [...]` | `models.Constraint(...)` | 19 |
| `print foo` | `print(foo)` (Python 3) | — |
| `docker-compose` | `docker compose` | — |
| `version: '3.1'` (`docker-compose.yml`) | Ezabatu | — |

---

## Erreferentzia ofiziala

- Odoo 19 tutorial ofiziala (ingelesez): [Server framework 101](https://www.odoo.com/documentation/19.0/developer/tutorials/server_framework_101.html)
