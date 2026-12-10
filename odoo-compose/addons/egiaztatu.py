#!/usr/bin/env python3
"""
egiaztatu.py - "akademia" moduluaren praktiken egiaztatzailea (Odoo 19)

Odoo edukiontzi barruan exekutatzen da (docker-compose.yml dagoen karpetatik):

    docker compose exec web python3 /mnt/extra-addons/egiaztatu.py
    docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P5
    docker compose exec web python3 /mnt/extra-addons/egiaztatu.py P5 -d datu_basearen_izena

- Argumenturik gabe: P1etik P17ra egiaztatzen du.
- "P5": P1etik P5era bakarrik.
- "P20": 12. bloke aukerakoa ere bai (P18-P20).
- "-d": datu-basearen izena (bestela, "akademia" instalatuta duena bilatzen du).

Bi gauza egiaztatzen ditu:
  1. Fitxategiak (addons/akademia/): manifestua, Python, XML, CSV.
  2. Odoo-ren datu-basea: modulua instalatuta eta eguneratuta dagoen.
Ez du ezer aldatzen: irakurri bakarrik egiten du.
"""
import ast
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET

MODULUA = 'akademia'
OINARRIA = os.path.dirname(os.path.abspath(__file__))
MOD_DIR = os.path.join(OINARRIA, MODULUA)

# ---------------------------------------------------------------- irteera
KOLOREA = sys.stdout.isatty()


def kol(testua, kodea):
    return f'\033[{kodea}m{testua}\033[0m' if KOLOREA else testua


OK = kol('[ OK ]', '32')
FALTA = kol('[FALTA]', '31')
ABISUA = kol('[ABISUA]', '33')

UPGRADE_PY = ('Python aldatu da: "docker compose restart web" (Odoo-k modulua eguneratzen du abiaraztean). '
              'Berdin jarraitzen badu: "docker compose logs --tail 50 web" (abiaraztean errorerik?) eta '
              'docker-compose.yml-n "-u akademia" (0. blokea).')
UPGRADE_XML = ('XML/CSV aldatu da: Apps -> Upgrade. Fitxategia manifestuan gehitu berri bada, '
               '"docker compose restart web".')


class Pausoa:
    def __init__(self, kodea, izena, atala):
        self.kodea, self.izena, self.atala = kodea, izena, atala
        self.emaitzak = []  # (egoera, testua, iradokizuna)

    def ok(self, testua):
        self.emaitzak.append(('ok', testua, None))

    def falta(self, testua, iradokizuna=None):
        self.emaitzak.append(('falta', testua, iradokizuna))

    def abisua(self, testua, iradokizuna=None):
        self.emaitzak.append(('abisua', testua, iradokizuna))

    def egiaztatu(self, baldintza, ok_testua, falta_testua, iradokizuna=None):
        if baldintza:
            self.ok(ok_testua)
        else:
            self.falta(falta_testua, iradokizuna)
        return bool(baldintza)

    @property
    def ondo(self):
        return all(e != 'falta' for e, _, _ in self.emaitzak)


# ---------------------------------------------------------------- fitxategiak
def bidea(*zatiak):
    return os.path.join(MOD_DIR, *zatiak)


def irakurri(erlatiboa):
    p = bidea(erlatiboa)
    if not os.path.isfile(p):
        return None
    with open(p, encoding='utf-8', errors='replace') as f:
        return f.read()


def manifestua():
    testua = irakurri('__manifest__.py')
    if testua is None:
        return None, 'ez dago'
    try:
        return ast.literal_eval(testua), None
    except Exception as e:  # noqa: BLE001
        return None, f'ezin da irakurri ({e.__class__.__name__}: {e})'


def manifestuko_data():
    m, _ = manifestua()
    if not isinstance(m, dict):
        return []
    return [d for d in m.get('data', []) if isinstance(d, str)]


def inportazioak(erlatiboa):
    """'from . import X' lerroetako izenak."""
    testua = irakurri(erlatiboa)
    if testua is None:
        return set()
    try:
        zuhaitza = ast.parse(testua)
    except SyntaxError:
        return set()
    izenak = set()
    for n in ast.walk(zuhaitza):
        if isinstance(n, ast.ImportFrom) and n.level == 1 and not n.module:
            izenak.update(a.name for a in n.names)
    return izenak


def python_klaseak():
    """Moduluko .py fitxategi guztietako Odoo klaseak.
    Itzultzen du: {eredua: {'_description':.., 'fitxategia':.., 'eremuak': {izena: (mota, args, kwargs)},
                            'metodoak': {izena: FunctionDef}, 'inherit': bool}}"""
    ereduak = {}
    for erroa, _, fitx in os.walk(MOD_DIR):
        for f in fitx:
            if not f.endswith('.py') or f == '__manifest__.py':
                continue
            p = os.path.join(erroa, f)
            try:
                with open(p, encoding='utf-8', errors='replace') as fh:
                    zuhaitza = ast.parse(fh.read())
            except SyntaxError:
                continue
            for klasea in [n for n in zuhaitza.body if isinstance(n, ast.ClassDef)]:
                info = {'eremuak': {}, 'metodoak': {}, 'fitxategia': os.path.relpath(p, MOD_DIR)}
                izena = inherit = None
                for b in klasea.body:
                    if isinstance(b, ast.Assign) and len(b.targets) == 1 and isinstance(b.targets[0], ast.Name):
                        hel = b.targets[0].id
                        if hel in ('_name', '_description', '_inherit') and isinstance(b.value, ast.Constant):
                            info[hel] = b.value.value
                            if hel == '_name':
                                izena = b.value.value
                            if hel == '_inherit':
                                inherit = b.value.value
                        elif (isinstance(b.value, ast.Call) and isinstance(b.value.func, ast.Attribute)
                              and isinstance(b.value.func.value, ast.Name) and b.value.func.value.id == 'fields'):
                            kw = {k.arg: k.value for k in b.value.keywords if k.arg}
                            info['eremuak'][hel] = (b.value.func.attr, b.value.args, kw)
                    elif isinstance(b, ast.FunctionDef):
                        info['metodoak'][b.name] = b
                gakoa = izena or inherit
                if gakoa:
                    info['inherit'] = izena is None
                    ereduak.setdefault(gakoa, {'eremuak': {}, 'metodoak': {}})
                    ereduak[gakoa]['eremuak'].update(info['eremuak'])
                    ereduak[gakoa]['metodoak'].update(info['metodoak'])
                    for k in ('_description', 'fitxategia', 'inherit', '_inherit'):
                        if k in info:
                            ereduak[gakoa][k] = info[k]
    return ereduak


def konst(nodoa):
    try:
        return ast.literal_eval(nodoa)
    except Exception:  # noqa: BLE001
        return None


def xml_erregistroak():
    """Manifestuko XML fitxategietako <record> eta <menuitem> elementuak, ordenan.
    Itzultzen du: [(fitxategia, posizioa, elementua)]"""
    emaitza = []
    for d in manifestuko_data():
        if not d.endswith('.xml'):
            continue
        p = bidea(d)
        if not os.path.isfile(p):
            continue
        try:
            erroa = ET.parse(p).getroot()
        except ET.ParseError:
            continue
        for i, el in enumerate(erroa.iter()):
            if el.tag in ('record', 'menuitem', 'template'):
                emaitza.append((d, i, el))
    return emaitza


def xml_id_laburra(id_):
    return id_.split('.', 1)[1] if id_ and id_.startswith(MODULUA + '.') else id_


def xml_bilatu(id_):
    for f, i, el in xml_erregistroak():
        if xml_id_laburra(el.get('id')) == id_:
            return f, i, el
    return None, None, None


def eremu_balioa(record, izena):
    for f in record.findall('field'):
        if f.get('name') == izena:
            return f
    return None


def arch(record):
    f = eremu_balioa(record, 'arch')
    if f is None or len(f) == 0:
        return None
    return f[0]


def bista_eredurako(eredua, mota):
    """Ereduaren mota bateko bista (form, list, search) XMLan."""
    for f, i, el in xml_erregistroak():
        if el.tag != 'record' or el.get('model') != 'ir.ui.view':
            continue
        m = eremu_balioa(el, 'model')
        a = arch(el)
        if m is not None and (m.text or '').strip() == eredua and a is not None and a.tag == mota:
            return el, a
    return None, None


def eremuak_bistan(a):
    return {f.get('name') for f in a.iter('field')} if a is not None else set()


def csv_lerroak():
    testua = irakurri('security/ir.model.access.csv')
    if testua is None:
        return None
    return list(csv.DictReader(testua.splitlines()))


# ---------------------------------------------------------------- datu-basea
class DB:
    def __init__(self, izena_arg=None):
        self.konexioa = None
        self.errorea = None
        self.izena = None
        try:
            import psycopg2
        except ImportError:
            self.errorea = 'psycopg2 ez dago (script-a Odoo edukiontzian exekutatu behar da).'
            return
        self.psycopg2 = psycopg2
        param = dict(host=os.environ.get('HOST', 'db'), port=int(os.environ.get('PORT', 5432)),
                     user=os.environ.get('USER', 'odoo'), password=os.environ.get('PASSWORD', 'odoo'))
        try:
            if izena_arg:
                hautagaiak = [izena_arg]
            else:
                c = psycopg2.connect(dbname='postgres', **param)
                cur = c.cursor()
                cur.execute("SELECT datname FROM pg_database WHERE datistemplate = false "
                            "AND datname NOT IN ('postgres') ORDER BY datname")
                hautagaiak = [r[0] for r in cur.fetchall()]
                c.close()
            aurkituak = []
            for d in hautagaiak:
                try:
                    c = psycopg2.connect(dbname=d, **param)
                    cur = c.cursor()
                    cur.execute("SELECT state FROM ir_module_module WHERE name = %s", (MODULUA,))
                    r = cur.fetchone()
                    if r:
                        aurkituak.append((d, r[0], c))
                    else:
                        c.close()
                except Exception:  # noqa: BLE001
                    continue
            instalatuak = [a for a in aurkituak if a[1] == 'installed']
            hautatua = (instalatuak or aurkituak)
            if not hautatua:
                self.errorea = ('Ez da aurkitu "akademia" modulua ezagutzen duen datu-baserik. '
                                'Apps -> Update Apps List egin da?')
                return
            if len(instalatuak) > 1 and not izena_arg:
                self.errorea = ('"akademia" instalatuta duten datu-base bat baino gehiago daude: '
                                + ', '.join(a[0] for a in instalatuak)
                                + '. Erabili "-d izena".')
                return
            self.izena, _, self.konexioa = hautatua[0]
            for a in aurkituak:
                if a[2] is not self.konexioa:
                    a[2].close()
        except Exception as e:  # noqa: BLE001
            self.errorea = f'Ezin da datu-basera konektatu: {e}'

    @property
    def ondo(self):
        return self.konexioa is not None

    def q(self, sql, args=()):
        if not self.ondo:
            return []
        cur = self.konexioa.cursor()
        try:
            cur.execute(sql, args)
            return cur.fetchall()
        except Exception:  # noqa: BLE001
            self.konexioa.rollback()
            return []

    def q1(self, sql, args=()):
        r = self.q(sql, args)
        return r[0] if r else None

    def modulua(self):
        return self.q1("SELECT state, latest_version, shortdesc->>'en_US' FROM ir_module_module WHERE name=%s",
                       (MODULUA,))

    def eredua(self, eredua):
        return self.q1("SELECT id FROM ir_model WHERE model=%s", (eredua,)) is not None

    def eremua(self, eredua, izena):
        """(ttype, relation, required, on_delete, relation_field) edo None"""
        return self.q1("SELECT ttype, relation, required, on_delete, relation_field FROM ir_model_fields "
                       "WHERE model=%s AND name=%s", (eredua, izena))

    def xml_id(self, izena, eredua=None):
        sql = "SELECT model, res_id FROM ir_model_data WHERE module=%s AND name=%s"
        args = [MODULUA, izena]
        if eredua:
            sql += " AND model=%s"
            args.append(eredua)
        return self.q1(sql, args)

    def sarbidea(self, eredua):
        return self.q1("SELECT a.id FROM ir_model_access a JOIN ir_model m ON m.id=a.model_id "
                       "WHERE m.model=%s", (eredua,)) is not None

    def kopurua(self, eredua):
        r = self.q1("SELECT count(*) FROM ir_model_data WHERE module=%s AND model=%s", (MODULUA, eredua))
        return r[0] if r else 0

    def bistaren_arch(self, xml_izena):
        r = self.xml_id(xml_izena, 'ir.ui.view')
        if not r:
            return None
        a = self.q1("SELECT arch_db->>'en_US' FROM ir_ui_view WHERE id=%s", (r[1],))
        return a[0] if a else None


# ---------------------------------------------------------------- laguntzaileak
def eremua_egiaztatu(p, db, eredua, ereduak, izena, mota, deskribapena, **baldintzak):
    """Eremu bat fitxategian eta Odoo-n."""
    e = ereduak.get(eredua, {}).get('eremuak', {}).get(izena)
    if e is None:
        p.falta(f'{eredua}: "{izena}" eremua ez dago ({deskribapena}).')
        return False
    ftype, args, kw = e
    if ftype != mota:
        p.falta(f'{eredua}: "{izena}" eremuaren mota fields.{ftype} da; {deskribapena} izan behar du.')
        return False
    zuzena = True
    for gakoa, balioa in baldintzak.items():
        if gakoa == 'erlazioa':
            lehena = konst(args[0]) if args else konst(kw.get('comodel_name'))
            if lehena != balioa:
                p.falta(f'{eredua}: "{izena}" eremuak "{balioa}" ereduarekin lotu behar du.')
                zuzena = False
        elif gakoa == 'alderantzizkoa':
            bigarrena = konst(args[1]) if len(args) > 1 else konst(kw.get('inverse_name'))
            if bigarrena != balioa:
                p.falta(f'{eredua}: "{izena}" One2many eremuaren bigarren argumentuak beste ereduko '
                        f'Many2one eremuaren izena izan behar du ("{balioa}").')
                zuzena = False
        else:
            if konst(kw.get(gakoa)) != balioa:
                p.falta(f'{eredua}: "{izena}" eremuan "{gakoa}" atributua falta da edo ez da zuzena.')
                zuzena = False
    if zuzena:
        if db.ondo:
            r = db.eremua(eredua, izena)
            if r is None:
                p.falta(f'{eredua}: "{izena}" eremua fitxategian dago, baina Odoo-n ez.', UPGRADE_PY)
                return False
        p.ok(f'{eredua}: "{izena}" eremua ({deskribapena}).')
    return zuzena


def eredua_egiaztatu(p, db, eredua, ereduak, deskribapena_testua):
    k = ereduak.get(eredua)
    if not k or k.get('inherit'):
        p.falta(f'"{eredua}" eredua ez dago Python fitxategietan.',
                'Klase bat behar da, _name = "' + eredua + '" duena. Ziurtatu fitxategia inportatuta dagoela '
                '__init__.py fitxategian (teoria: "__init__.py: Python inportazioak").')
        return False
    p.ok(f'"{eredua}" eredua {k.get("fitxategia")} fitxategian.')
    p.egiaztatu(k.get('_description') == deskribapena_testua or k.get('_description'),
                f'_description = "{k.get("_description")}".',
                f'"{eredua}" ereduak ez du _description atributurik.',
                'Odoo 19n abisua ematen du (teoria: "Eredu bat definitu").')
    if db.ondo and not db.eredua(eredua):
        p.falta(f'"{eredua}" eredua fitxategian dago, baina Odoo-n ez.', UPGRADE_PY)
        return False
    return True


def csv_egiaztatu(p, db, eredua):
    lerroak = csv_lerroak()
    behar = 'model_' + eredua.replace('.', '_')
    if lerroak is None:
        p.falta('security/ir.model.access.csv ez dago.')
        return
    lerroa = [r for r in lerroak if (r.get('model_id:id') or '').strip() == behar]
    if not lerroa:
        idatzitakoak = ', '.join(sorted({(r.get('model_id:id') or '').strip() for r in lerroak}))
        p.falta(f'CSVan ez dago "{eredua}" ereduaren lerrorik (model_id:id = "{behar}" bilatu da; '
                f'daudenak: {idatzitakoak or "bat ere ez"}).',
                'Teoria: "Segurtasuna: sarbide-baimenak".')
        return
    r = lerroa[0]
    if (r.get('group_id:id') or '').strip() != 'base.group_user':
        p.abisua(f'CSV lerroaren taldea "{r.get("group_id:id")}" da (adibidean base.group_user).')
    if not all((r.get(k) or '').strip() == '1' for k in ('perm_read', 'perm_write', 'perm_create', 'perm_unlink')):
        p.abisua('CSV lerroak ez ditu lau baimenak (1,1,1,1).')
    if 'security/ir.model.access.csv' not in manifestuko_data():
        p.falta('security/ir.model.access.csv ez dago manifestuko "data" zerrendan (edo iruzkinetan dago).')
        return
    if db.ondo and not db.sarbidea(eredua):
        p.falta(f'CSV lerroa fitxategian dago, baina Odoo-n ez dago "{eredua}" ereduaren baimenik.', UPGRADE_XML)
        return
    p.ok(f'Sarbide-baimena "{eredua}" eredurako (CSV).')


def manifestuan(p, fitxategia):
    data = manifestuko_data()
    return p.egiaztatu(fitxategia in data, f'{fitxategia} manifestuko "data" zerrendan.',
                       f'{fitxategia} ez dago manifestuko "data" zerrendan.',
                       'XML/CSV fitxategi berri bat manifestuan gehitu behar da (teoria: "Lan-fluxua").')


def xml_id_odoon(p, db, izena, eredua, deskribapena):
    if not db.ondo:
        return True
    if db.xml_id(izena, eredua) is None:
        p.falta(f'{deskribapena} ("{izena}") fitxategian dago, baina Odoo-n ez.', UPGRADE_XML)
        return False
    return True


def ekintza_egiaztatu(p, db, id_, eredua):
    f, i, el = xml_bilatu(id_)
    if el is None or el.get('model') != 'ir.actions.act_window':
        p.falta(f'Ez dago "{id_}" leiho-ekintzarik (ir.actions.act_window) manifestuko XML fitxategietan.',
                'Teoria: "Ekintzak eta menuak".')
        return None
    rm = eremu_balioa(el, 'res_model')
    vm = eremu_balioa(el, 'view_mode')
    zuzena = p.egiaztatu(rm is not None and (rm.text or '').strip() == eredua,
                         f'"{id_}" ekintzak "{eredua}" irekitzen du.',
                         f'"{id_}" ekintzaren res_model ez da "{eredua}".')
    if vm is not None and 'tree' in (vm.text or ''):
        p.falta(f'"{id_}" ekintzaren view_mode eremuan "tree" dago.', 'Odoo 19n "list,form" da.')
        zuzena = False
    if eremu_balioa(el, 'view_type') is not None:
        p.falta(f'"{id_}" ekintzak view_type eremua du.', 'Odoo 13tik aurrera ez da existitzen: ezabatu.')
        zuzena = False
    if zuzena:
        xml_id_odoon(p, db, id_, 'ir.actions.act_window', 'Ekintza')
    return (f, i)


def menua_egiaztatu(p, db, id_, gurasoa, ekintza=None, ekintza_pos=None):
    f, i, el = xml_bilatu(id_)
    if el is None or el.tag != 'menuitem':
        p.falta(f'Ez dago "{id_}" menurik.', 'Teoria: "Menuak (<menuitem>)".')
        return False
    g = xml_id_laburra(el.get('parent'))
    if gurasoa is None:
        p.egiaztatu(not g, f'"{id_}" goiko menua (aplikazioa) da.', f'"{id_}" menuak ez luke gurasorik izan behar.')
    else:
        p.egiaztatu(g == gurasoa, f'"{id_}" menua "{gurasoa}" menuaren barruan.',
                    f'"{id_}" menuaren gurasoa ("parent") "{gurasoa}" izan behar da.')
    if ekintza:
        a = xml_id_laburra(el.get('action'))
        p.egiaztatu(a == ekintza, f'"{id_}" menuak "{ekintza}" ekintza abiarazten du.',
                    f'"{id_}" menuaren "action" atributua "{ekintza}" izan behar da.')
        if ekintza_pos and ekintza_pos[0] == f and ekintza_pos[1] > i:
            p.falta(f'"{ekintza}" ekintza "{id_}" menuaren ondoren definitzen da {f} fitxategian.',
                    'Ekintza menua baino lehen definitu behar da (teoria: "Menuak (<menuitem>)").')
    xml_id_odoon(p, db, id_, 'ir.ui.menu', 'Menua')
    return True


def bista_egiaztatu(p, db, eredua, mota, eremuak, izena_testua):
    el, a = bista_eredurako(eredua, mota)
    if el is None:
        p.falta(f'Ez dago "{eredua}" ereduaren <{mota}> bistarik.',
                'Teoria: "Bistak". Odoo 19n zerrenda bista <list> da, ez <tree>.')
        return None
    falta = [e for e in eremuak if e not in eremuak_bistan(a)]
    p.egiaztatu(not falta, f'{izena_testua} ({", ".join(eremuak)} eremuekin).',
                f'{izena_testua}: eremu hauek falta dira: {", ".join(falta)}.')
    id_ = xml_id_laburra(el.get('id'))
    if db.ondo:
        arch_db = db.bistaren_arch(id_)
        if arch_db is None:
            p.falta(f'"{id_}" bista fitxategian dago, baina Odoo-n ez.', UPGRADE_XML)
        else:
            falta_db = [e for e in eremuak if f'name="{e}"' not in arch_db]
            if falta_db and not falta:
                p.falta(f'"{id_}" bista Odoo-n zaharra da (falta: {", ".join(falta_db)}).', UPGRADE_XML)
    return a


# ---------------------------------------------------------------- orokorrak
def orokorrak():
    p = Pausoa('0', 'Fitxategien egoera orokorra', '')
    if not os.path.isdir(MOD_DIR):
        p.falta(f'Ez dago "{MODULUA}" karpetarik {OINARRIA} karpetan.',
                'Modulua "odoo scaffold akademia ." komandoarekin sortzen da /mnt/extra-addons karpetan.')
        return p
    kurbatuak = re.compile('[“”‘’]')
    for erroa, _, fitx in os.walk(MOD_DIR):
        for f in fitx:
            pth = os.path.join(erroa, f)
            erl = os.path.relpath(pth, MOD_DIR)
            if f.endswith('.py'):
                with open(pth, encoding='utf-8', errors='replace') as fh:
                    t = fh.read()
                try:
                    compile(t, erl, 'exec')
                except SyntaxError as e:
                    irad = 'IndentationError bada, begiratu koskak (espazioak). Teoria: "Ohiko erroreak".'
                    if kurbatuak.search(t):
                        irad += ' Komatxo kurbatuak daude (“ ” ‘ ’): kodean " eta \' erabili behar dira.'
                    p.falta(f'{erl}: Python errorea {e.lineno}. lerroan: {e.msg}.', irad)
                    continue
                if re.search(r'@api\.(multi|one)\b', t):
                    p.falta(f'{erl}: @api.multi edo @api.one erabiltzen da.', 'Odoo 13tik aurrera ez da existitzen.')
            elif f.endswith('.xml'):
                with open(pth, encoding='utf-8', errors='replace') as fh:
                    t = fh.read()
                try:
                    ET.fromstring(t.encode('utf-8'))
                except ET.ParseError as e:
                    irad = 'Etiketa bat itxi gabe edo <!-- --> iruzkin bat osatu gabe?'
                    if kurbatuak.search(t):
                        irad += ' Komatxo kurbatuak daude (“ ” ‘ ’): atributuetan " erabili behar da.'
                    p.falta(f'{erl}: XMLa gaizki eratuta ({e}).', irad)
                    continue
                if re.search(r'<tree[\s>]', re.sub(r'<!--.*?-->', '', t, flags=re.S)):
                    p.falta(f'{erl}: <tree> erabiltzen da.', 'Odoo 19n <list> da.')
    if not p.emaitzak:
        p.ok('Python eta XML fitxategiak ondo eratuta daude.')
    return p


# ---------------------------------------------------------------- pausoak
def P1(db, E):
    p = Pausoa('P1', 'Modulu bat sortu', '1. blokea')
    m, err = manifestua()
    if m is None:
        p.falta(f'__manifest__.py: {err}.')
        return p
    p.egiaztatu(m.get('name') and m.get('name') != MODULUA, f'Manifestuko izena: "{m.get("name")}".',
                'Manifestuko "name" oraindik scaffold-arena da ("akademia").', 'P1.d: manifestua egokitu.')
    p.egiaztatu(str(m.get('version', '')).startswith('19.0'), f'Bertsioa: {m.get("version")}.',
                f'Bertsioa "{m.get("version")}" da; Odoo 19ren konbentzioa "19.0.x.y.z" da.')
    p.egiaztatu(m.get('license'), f'Lizentzia: {m.get("license")}.', '"license" gakoa falta da.',
                'Gabe, Odoo-k abisua ematen du logean.')
    p.egiaztatu(m.get('application') is True, 'application = True.', '"application": True falta da.')
    p.egiaztatu('base' in (m.get('depends') or []), 'depends: base.', '"depends" zerrendan "base" falta da.')
    p.egiaztatu('models' in inportazioak('__init__.py'), '__init__.py: "from . import models".',
                '__init__.py fitxategiak ez du models inportatzen.')
    if db.ondo:
        r = db.modulua()
        if not r or r[0] != 'installed':
            p.falta(f'Modulua ez dago instalatuta Odoo-n ({r[0] if r else "ezezaguna"}).',
                    'Apps -> Update Apps List -> "Apps" iragazkia kendu -> bilatu -> Activate.')
        else:
            p.ok(f'Modulua instalatuta dago "{db.izena}" datu-basean.')
            if r[2] != m.get('name') or (r[1] and r[1] != str(m.get('version'))):
                p.falta('Odoo-n izena edo bertsioa ez dator bat manifestuarekin.',
                        '"docker compose restart web" (P1.f).')
    return p


def P2(db, E):
    p = Pausoa('P2', 'Eredu bat definitu: Ikastaroa', '2. blokea')
    if 'akademia_ikastaroa' not in inportazioak('models/__init__.py'):
        p.falta('models/__init__.py fitxategiak ez du "akademia_ikastaroa" inportatzen.',
                '"from . import akademia_ikastaroa" behar da (models/akademia_ikastaroa.py fitxategirako).')
    k = E.get('akademia.ikastaroa', {})
    if k.get('fitxategia') and k.get('fitxategia') != os.path.join('models', 'akademia_ikastaroa.py'):
        p.abisua(f'Ikastaroa klasea {k.get("fitxategia")} fitxategian dago; dokumentuak models/akademia_ikastaroa.py erabiltzen du.')
    if eredua_egiaztatu(p, db, 'akademia.ikastaroa', E, 'Ikastaroa'):
        eremua_egiaztatu(p, db, 'akademia.ikastaroa', E, 'name', 'Char', 'testu laburra, derrigorrezkoa', required=True)
        eremua_egiaztatu(p, db, 'akademia.ikastaroa', E, 'deskribapena', 'Text', 'testu luzea')
    csv_egiaztatu(p, db, 'akademia.ikastaroa')
    return p


def P3(db, E):
    p = Pausoa('P3', 'Hasierako datuak', '3. blokea')
    f = 'data/akademia_ikastaroa_data.xml'
    if not p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} ez dago.'):
        return p
    manifestuan(p, f)
    erreg = [el for ff, i, el in xml_erregistroak() if ff == f and el.get('model') == 'akademia.ikastaroa']
    if not p.egiaztatu(erreg, f'{len(erreg)} ikastaro XMLan.', f'{f} fitxategian ez dago akademia.ikastaroa erregistrorik.'):
        return p
    izenik_gabe = [el.get('id') for el in erreg if eremu_balioa(el, 'name') is None]
    if izenik_gabe:
        p.falta(f'Erregistro hauek ez dute "name" eremurik (derrigorrezkoa): {", ".join(izenik_gabe)}.')
    if db.ondo:
        k = db.kopurua('akademia.ikastaroa')
        p.egiaztatu(k >= len(erreg), f'{k} ikastaro Odoo-n.', f'Odoo-n {k} ikastaro daude, XMLan {len(erreg)}.',
                    UPGRADE_XML)
    return p


def P4(db, E):
    p = Pausoa('P4', 'Menuko sarrerak', '4. blokea')
    f = 'views/akademia_ikastaroa_views.xml'
    if not p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} ez dago.'):
        return p
    manifestuan(p, f)
    pos = ekintza_egiaztatu(p, db, 'ikastaroa_list_action', 'akademia.ikastaroa')
    menua_egiaztatu(p, db, 'menu_root', None)
    menua_egiaztatu(p, db, 'ikastaroa_menu', 'menu_root', 'ikastaroa_list_action', pos)
    return p


def P5(db, E):
    p = Pausoa('P5', 'Formularioa XML bidez', '5. blokea')
    a = bista_egiaztatu(p, db, 'akademia.ikastaroa', 'form', ['name', 'deskribapena'], 'Ikastaroaren formularioa')
    if a is not None:
        p.egiaztatu(a.find('sheet') is not None, 'Formularioak <sheet> du.', 'Formularioak ez du <sheet> elementurik.',
                    'Teoria: "Formularioa (<form>)".')
    return p


def P6(db, E):
    p = Pausoa('P6', 'Notebook-ak', '5. blokea')
    _, a = bista_eredurako('akademia.ikastaroa', 'form')
    if a is None:
        p.falta('Ez dago ikastaroaren formulariorik (P5).')
        return p
    nb = a.find('.//notebook')
    if not p.egiaztatu(nb is not None, 'Formularioak <notebook> du.', 'Formularioak ez du <notebook> elementurik.'):
        return p
    orriak = nb.findall('page')
    p.egiaztatu(len(orriak) >= 2, f'{len(orriak)} fitxa (<page>).', 'Gutxienez bi fitxa (<page>) behar dira.')
    desk = [pg for pg in orriak if 'deskribapena' in eremuak_bistan(pg)]
    p.egiaztatu(desk, '"deskribapena" eremua fitxa batean dago.', '"deskribapena" eremua ez dago fitxa (<page>) batean.')
    return p


def P7(db, E):
    p = Pausoa('P7', 'Ikastaroak bilatu', '5. blokea')
    bista_egiaztatu(p, db, 'akademia.ikastaroa', 'search', ['name', 'deskribapena'], 'Bilaketa bista')
    return p


def P8(db, E):
    p = Pausoa('P8', 'Saioa eredua (errepasoa)', '6. blokea')
    p.egiaztatu(os.path.isfile(bidea('models/akademia_saioa.py')), 'models/akademia_saioa.py badago.',
                'models/akademia_saioa.py fitxategia ez dago.', 'Saioa eredua fitxategi berri batean doa: models/akademia_saioa.py.')
    p.egiaztatu('akademia_saioa' in inportazioak('models/__init__.py'), 'models/__init__.py: "from . import akademia_saioa".',
                'models/__init__.py fitxategiak ez du "akademia_saioa" inportatzen.',
                'Fitxategi berri bat inportatu egin behar da (teoria: "__init__.py: Python inportazioak").')
    f = 'views/akademia_saioa_views.xml'
    if p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} fitxategia ez dago.',
                   'Saioaren bistak, ekintza eta menua fitxategi berri batean doaz: views/akademia_saioa_views.xml.'):
        if manifestuan(p, f):
            d = manifestuko_data()
            if 'views/akademia_ikastaroa_views.xml' in d and d.index('views/akademia_ikastaroa_views.xml') > d.index(f):
                p.falta('Manifestuan views/akademia_saioa_views.xml views/akademia_ikastaroa_views.xml baino lehen dago.',
                        'akademia_saioa_views.xml-k akademia_ikastaroa_views.xml-ko menu_root erabiltzen du: akademia_ikastaroa_views.xml lehenago joan behar da.')
    k = E.get('akademia.saioa', {})
    if k.get('fitxategia') and k.get('fitxategia') != os.path.join('models', 'akademia_saioa.py'):
        p.abisua(f'Saioa klasea {k.get("fitxategia")} fitxategian dago; dokumentuak models/akademia_saioa.py erabiltzen du.')
    if eredua_egiaztatu(p, db, 'akademia.saioa', E, 'Saioa'):
        eremua_egiaztatu(p, db, 'akademia.saioa', E, 'name', 'Char', 'testu laburra, derrigorrezkoa', required=True)
        eremua_egiaztatu(p, db, 'akademia.saioa', E, 'hasiera_data', 'Date', 'data')
        eremua_egiaztatu(p, db, 'akademia.saioa', E, 'iraupena', 'Float', 'zenbaki hamartarra, 6 digitu eta 2 hamartar',
                         digits=(6, 2))
        eremua_egiaztatu(p, db, 'akademia.saioa', E, 'ikasleak', 'Integer', 'zenbaki osoa')
    csv_egiaztatu(p, db, 'akademia.saioa')
    bista_egiaztatu(p, db, 'akademia.saioa', 'form', ['name', 'hasiera_data', 'iraupena', 'ikasleak'],
                    'Saioaren formularioa')
    pos = ekintza_egiaztatu(p, db, 'saioa_list_action', 'akademia.saioa')
    menua_egiaztatu(p, db, 'saioa_menu', 'menu_root', 'saioa_list_action', pos)
    return p


def P9(db, E):
    p = Pausoa('P9', 'Many2one erlazioak', '7. blokea')
    eremua_egiaztatu(p, db, 'akademia.ikastaroa', E, 'arduradun_id', 'Many2one', 'erabiltzailea', erlazioa='res.users')
    eremua_egiaztatu(p, db, 'akademia.saioa', E, 'irakaslea_id', 'Many2one', 'kontaktua', erlazioa='res.partner')
    if eremua_egiaztatu(p, db, 'akademia.saioa', E, 'ikastaroa_id', 'Many2one', 'ikastaroa, derrigorrezkoa',
                        erlazioa='akademia.ikastaroa', required=True):
        kw = E['akademia.saioa']['eremuak']['ikastaroa_id'][2]
        if konst(kw.get('ondelete')) != 'cascade':
            p.abisua('ikastaroa_id: ondelete="cascade" ez dago (adibidean bai).')
    bista_egiaztatu(p, db, 'akademia.ikastaroa', 'list', ['name', 'arduradun_id'], 'Ikastaroen zerrenda')
    bista_egiaztatu(p, db, 'akademia.saioa', 'list', ['name', 'ikastaroa_id'], 'Saioen zerrenda')
    bista_egiaztatu(p, db, 'akademia.ikastaroa', 'form', ['arduradun_id'], 'Ikastaroaren formularioa')
    bista_egiaztatu(p, db, 'akademia.saioa', 'form', ['ikastaroa_id', 'irakaslea_id'], 'Saioaren formularioa')
    return p


def P10(db, E):
    p = Pausoa('P10', 'One2many alderantzizko erlazioak', '7. blokea')
    eremua_egiaztatu(p, db, 'akademia.ikastaroa', E, 'saio_idak', 'One2many', 'ikastaroaren saioak',
                     erlazioa='akademia.saioa', alderantzizkoa='ikastaroa_id')
    bista_egiaztatu(p, db, 'akademia.ikastaroa', 'form', ['saio_idak'], 'Ikastaroaren formularioa')
    return p


def P11(db, E):
    p = Pausoa('P11', 'Many2many erlazio anitzak', '7. blokea')
    eremua_egiaztatu(p, db, 'akademia.saioa', E, 'ikasle_idak', 'Many2many', 'ikasleak (kontaktuak)',
                     erlazioa='res.partner')
    bista_egiaztatu(p, db, 'akademia.saioa', 'form', ['ikasle_idak'], 'Saioaren formularioa')
    return p


def P12(db, E):
    p = Pausoa('P12', 'Lehendik dagoen edukia aldatu (herentzia)', '8. blokea')
    k = E.get('res.partner')
    if not k or not k.get('inherit'):
        p.falta('Ez dago res.partner heredatzen duen klaserik (_inherit = "res.partner").',
                'Teoria: "Ereduen herentzia (_inherit)". Gogoratu fitxategia __init__.py-n inportatzea.')
    else:
        p.ok(f'res.partner heredatuta ({k.get("fitxategia")}).')
        fitx = os.path.splitext(os.path.basename(k.get('fitxategia', '')))[0]
        karpeta = os.path.dirname(k.get('fitxategia', ''))
        init = os.path.join(karpeta, '__init__.py') if karpeta else '__init__.py'
        p.egiaztatu(fitx in inportazioak(init), f'{init}: "from . import {fitx}".',
                    f'{init} fitxategiak ez du "{fitx}" inportatzen.')
        if k.get('fitxategia') != os.path.join('models', 'res_partner.py'):
            p.abisua(f'res.partner heredatzen duen klasea {k.get("fitxategia")} fitxategian dago; '
                     'dokumentuak models/res_partner.py erabiltzen du.')
        eremua_egiaztatu(p, db, 'res.partner', E, 'irakaslea', 'Boolean', 'bai/ez')
        eremua_egiaztatu(p, db, 'res.partner', E, 'saio_idak', 'Many2many', 'saioak', erlazioa='akademia.saioa')
    f = 'views/res_partner_views.xml'
    if p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} ez dago.'):
        if manifestuan(p, f):
            d = manifestuko_data()
            if 'views/akademia_ikastaroa_views.xml' in d and d.index('views/akademia_ikastaroa_views.xml') > d.index(f):
                p.falta('Manifestuan views/res_partner_views.xml views/akademia_ikastaroa_views.xml baino lehen dago.',
                        'res_partner_views.xml-k akademia_ikastaroa_views.xml-ko menu_root erabiltzen du: akademia_ikastaroa_views.xml lehenago joan behar da.')
        her = [el for ff, i, el in xml_erregistroak() if ff == f and el.get('model') == 'ir.ui.view'
               and eremu_balioa(el, 'inherit_id') is not None]
        if p.egiaztatu(her, 'Bista heredatua (inherit_id) badago.', f'{f} fitxategian ez dago bista heredaturik (inherit_id).'):
            ref = eremu_balioa(her[0], 'inherit_id').get('ref')
            p.egiaztatu(ref == 'base.view_partner_form', 'inherit_id = base.view_partner_form.',
                        f'inherit_id "{ref}" da; kontaktuaren formularioa base.view_partner_form da.')
            p.egiaztatu({'irakaslea', 'saio_idak'} <= eremuak_bistan(arch(her[0])) | {
                x.get('name') for x in her[0].iter('field')}, 'Bista heredatuak irakaslea eta saio_idak ditu.',
                'Bista heredatuak irakaslea eta saio_idak eremuak erakutsi behar ditu.')
            xml_id_odoon(p, db, xml_id_laburra(her[0].get('id')), 'ir.ui.view', 'Bista heredatua')
        pos = ekintza_egiaztatu(p, db, 'kontaktu_list_action', 'res.partner')
        menua_egiaztatu(p, db, 'konfigurazio_menu', 'menu_root')
        menua_egiaztatu(p, db, 'kontaktu_menu', 'konfigurazio_menu', 'kontaktu_list_action', pos)
    return p


def domeinua(E):
    e = E.get('akademia.saioa', {}).get('eremuak', {}).get('irakaslea_id')
    return konst(e[2].get('domain')) if e else None


def P13(db, E):
    p = Pausoa('P13', 'Domeinuak eremu erlazionaletan', '9. blokea')
    d = domeinua(E)
    if not p.egiaztatu(isinstance(d, list), 'irakaslea_id eremuak domeinua du.',
                       'akademia.saioa ereduko irakaslea_id eremuak ez du domeinurik (domain=...).',
                       'Teoria: "Domeinuak".'):
        return p
    p.egiaztatu(('irakaslea', '=', True) in [tuple(x) if isinstance(x, (list, tuple)) else x for x in d],
                'Domeinuak irakasleak iragazten ditu (irakaslea = True).',
                'Domeinuak ez du ("irakaslea", "=", True) baldintza.')
    return p


def P14(db, E):
    p = Pausoa('P14', 'Domeinu konplexuagoak', '9. blokea')
    d = domeinua(E) or []
    tuplak = [tuple(x) if isinstance(x, (list, tuple)) else x for x in d]
    p.egiaztatu('|' in tuplak, 'Domeinuak OR ("|") du.', 'Domeinuak ez du "|" eragilerik.',
                'Eragilea baldintzen aurretik idazten da (teoria: "Domeinuak").')
    kat = [t for t in tuplak if isinstance(t, tuple) and t[0] == 'category_id.name']
    p.egiaztatu(kat and kat[0][1] in ('ilike', 'like') and 'monitorea' in str(kat[0][2]).lower(),
                'Domeinuak "Monitorea" etiketa bilatzen du (category_id.name).',
                'Domeinuak ez du category_id.name eremuan "Monitorea" bilatzen.')
    if len(tuplak) >= 3 and tuplak[0] != '|':
        p.falta('"|" eragileak domeinuaren hasieran egon behar du.', '["|", (baldintza1), (baldintza2)]')
    f = 'data/res_partner_category_data.xml'
    if p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} fitxategia ez dago.',
                   'Etiketak datuak dira: data/ karpetako fitxategi batean doaz.'):
        manifestuan(p, f)
    for id_ in ('monitorea1', 'monitorea2'):
        fitx, _, el = xml_bilatu(id_)
        if p.egiaztatu(el is not None and el.get('model') == 'res.partner.category',
                       f'"{id_}" etiketa (res.partner.category).', f'Ez dago "{id_}" etiketarik XMLan.'):
            if fitx != f:
                p.abisua(f'"{id_}" etiketa {fitx} fitxategian dago; dokumentuak {f} erabiltzen du.')
            xml_id_odoon(p, db, id_, 'res.partner.category', 'Etiketa')
    pos = ekintza_egiaztatu(p, db, 'kontaktu_kategoria_list_action', 'res.partner.category')
    menua_egiaztatu(p, db, 'kontaktu_kategoria_menu', 'konfigurazio_menu', 'kontaktu_kategoria_list_action', pos)
    return p


def P15(db, E):
    p = Pausoa('P15', 'Kalkulatutako eremuak', '10. blokea')
    e = E.get('akademia.saioa', {}).get('eremuak', {}).get('bertaratutako_ikasleak')
    if not eremua_egiaztatu(p, db, 'akademia.saioa', E, 'bertaratutako_ikasleak', 'Float', 'ehunekoa'):
        return p
    metodoa = konst(e[2].get('compute'))
    if not p.egiaztatu(metodoa, f'compute = "{metodoa}".', 'bertaratutako_ikasleak eremuak ez du "compute" atributurik.'):
        return p
    fn = E['akademia.saioa']['metodoak'].get(metodoa)
    if not p.egiaztatu(fn is not None, f'"{metodoa}" metodoa badago.', f'Ez dago "{metodoa}" metodorik Saioa klasean.'):
        return p
    dep = [d for d in fn.decorator_list if isinstance(d, ast.Call) and getattr(d.func, 'attr', '') == 'depends']
    if p.egiaztatu(dep, '@api.depends badago.', f'"{metodoa}" metodoak ez du @api.depends dekoratzailerik.'):
        args = {konst(a) for a in dep[0].args}
        falta = {'ikasleak', 'ikasle_idak'} - args
        p.egiaztatu(not falta, '@api.depends: ikasleak eta ikasle_idak.',
                    f'@api.depends: falta da {", ".join(sorted(falta))}.')
    p.egiaztatu(any(isinstance(n, ast.For) for n in ast.walk(fn)), 'Metodoak "for" batekin korritzen du self.',
                'Metodoak ez du "for" begiztarik.', 'self erregistro-multzo bat da (teoria: "Kalkulatutako eremuak").')
    esleipenak = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)
                  and any(isinstance(t, ast.Attribute) and t.attr == 'bertaratutako_ikasleak' for t in n.targets)]
    p.egiaztatu(len(esleipenak) >= 2, 'Balioa adar guztietan esleitzen da.',
                'Balioa adar batean bakarrik esleitzen da.', 'if/else adar guztietan esleitu behar da, bestela errorea.')
    for mota in ('form', 'list'):
        _, a = bista_eredurako('akademia.saioa', mota)
        pb = a is not None and any(f.get('name') == 'bertaratutako_ikasleak' and f.get('widget') == 'progressbar'
                                   for f in a.iter('field'))
        p.egiaztatu(pb, f'Saioaren {mota} bistan progressbar.',
                    f'Saioaren {mota} bistan ez dago bertaratutako_ikasleak eremua widget="progressbar" atributuarekin.')
    return p


def P16(db, E):
    p = Pausoa('P16', 'Aurrezarritako balioak', '10. blokea')
    e = E.get('akademia.saioa', {}).get('eremuak', {}).get('hasiera_data')
    if e:
        d = e[2].get('default')
        if isinstance(d, ast.Call):
            p.falta('hasiera_data: default balioan parentesiak daude (funtzioaren emaitza).',
                    'Funtzioa bera pasa behar da, parentesirik gabe (teoria: "Aurrezarritako balioak").')
        else:
            p.egiaztatu(isinstance(d, ast.Attribute) and d.attr == 'today', 'hasiera_data: gaurko data lehenetsita.',
                        'hasiera_data eremuak ez du gaurko data lehenetsita.')
    else:
        p.falta('akademia.saioa: hasiera_data eremua ez dago.')
    eremua_egiaztatu(p, db, 'akademia.saioa', E, 'aktibo', 'Boolean', 'bai/ez, True lehenetsita', default=True)
    bista_egiaztatu(p, db, 'akademia.saioa', 'form', ['aktibo'], 'Saioaren formularioa')
    return p


def P17(db, E):
    p = Pausoa('P17', 'Egoerak eta botoiak', '11. blokea')
    egoerak = ['zirriborroa', 'baieztatuta', 'eginda']
    if eremua_egiaztatu(p, db, 'akademia.saioa', E, 'state', 'Selection', 'egoera, "zirriborroa" lehenetsita',
                        default='zirriborroa'):
        _, args, kw = E['akademia.saioa']['eremuak']['state']
        aukerak = konst(args[0]) if args else konst(kw.get('selection'))
        gakoak = [a[0] for a in aukerak] if isinstance(aukerak, (list, tuple)) else []
        p.egiaztatu(gakoak == egoerak, 'state: zirriborroa, baieztatuta, eginda.',
                    f'state eremuaren aukerak ez dira zuzenak: {gakoak}.',
                    'Aukeren gakoak, ordena horretan: ' + ', '.join(egoerak) + '.')
    metodoak = {'action_baieztatu': 'baieztatuta', 'action_eginda': 'eginda', 'action_zirriborroa': 'zirriborroa'}
    for izena, egoera in metodoak.items():
        fn = E.get('akademia.saioa', {}).get('metodoak', {}).get(izena)
        if not p.egiaztatu(fn is not None, f'"{izena}" metodoa badago.', f'Ez dago "{izena}" metodorik Saioa klasean.'):
            continue
        esleitu = any(isinstance(n, ast.Assign) and konst(n.value) == egoera
                      and any(isinstance(t, ast.Attribute) and t.attr == 'state' for t in n.targets)
                      for n in ast.walk(fn))
        p.egiaztatu(esleitu, f'"{izena}": state = "{egoera}".',
                    f'"{izena}" metodoak ez du state eremua "{egoera}" balioarekin aldatzen.')
        if not any(isinstance(n, ast.For) for n in ast.walk(fn)):
            p.abisua(f'"{izena}" metodoak ez du "for" begiztarik.', 'self erregistro-multzo bat da (teoria: "Egoerak eta botoiak").')
    el, a = bista_eredurako('akademia.saioa', 'form')
    if a is None:
        p.falta('Ez dago Saioaren formulariorik.')
        return p
    h = a.find('header')
    if not p.egiaztatu(h is not None, 'Saioaren formularioak <header> du.',
                       'Saioaren formularioak ez du <header> elementurik (<form>-en barruan, <sheet>-en aurretik).'):
        return p
    botoiak = {b.get('name'): b for b in h.iter('button')}
    for izena in metodoak:
        b = botoiak.get(izena)
        if p.egiaztatu(b is not None and b.get('type') == 'object', f'<header>: "{izena}" botoia (type="object").',
                       f'<header> barruan ez dago "{izena}" botoirik type="object" atributuarekin.'):
            if not b.get('invisible'):
                p.abisua(f'"{izena}" botoiak ez du invisible atributurik: egoera guztietan ikusten da.')
    p.egiaztatu(any(f.get('name') == 'state' and f.get('widget') == 'statusbar' for f in h.iter('field')),
                '<header>: state eremua widget="statusbar" atributuarekin.',
                '<header> barruan ez dago state eremua widget="statusbar" atributuarekin.')
    if db.ondo:
        id_ = xml_id_laburra(el.get('id'))
        arch_db = db.bistaren_arch(id_) or ''
        falta_db = [m for m in metodoak if f'name="{m}"' not in arch_db]
        if falta_db:
            p.falta(f'"{id_}" bista Odoo-n zaharra da (falta: {", ".join(falta_db)}).', UPGRADE_XML)
    return p


# ---------------------------------------------------------------- 12. blokea (aukerakoa)
def kontrolatzailea():
    """controllers/main.py: (klasea, {url: metodoa}) edo (None, {})."""
    testua = irakurri('controllers/main.py')
    if testua is None:
        return None, {}
    try:
        zuhaitza = ast.parse(testua)
    except SyntaxError:
        return None, {}
    for n in zuhaitza.body:
        if isinstance(n, ast.ClassDef) and any(
                (isinstance(b, ast.Attribute) and b.attr == 'Controller') for b in n.bases):
            ibilbideak = {}
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    for d in m.decorator_list:
                        if isinstance(d, ast.Call) and getattr(d.func, 'attr', '') == 'route' and d.args:
                            ibilbideak[konst(d.args[0])] = (m, {k.arg: konst(k.value) for k in d.keywords})
            return n, ibilbideak
    return None, {}


def ibilbidea_egiaztatu(p, url, txantiloia=None):
    _, ib = kontrolatzailea()
    if not p.egiaztatu(url in ib, f'Ibilbidea: {url}.', f'controllers/main.py-k ez du "{url}" ibilbiderik.',
                       'Teoria: "Kontrolatzaileak".'):
        return
    m, kw = ib[url]
    if kw.get('auth') != 'user':
        p.abisua(f'"{url}": auth="{kw.get("auth")}"; dokumentuak auth=\'user\' erabiltzen du.')
    if txantiloia:
        p.egiaztatu(f"'akademia.{txantiloia}'" in ast.unparse(m) or f'"akademia.{txantiloia}"' in ast.unparse(m),
                    f'"{url}": request.render(\'akademia.{txantiloia}\', ...).',
                    f'"{url}" metodoak ez du "akademia.{txantiloia}" txantiloia erabiltzen.')


def txantiloia_egiaztatu(p, db, id_, aldagaiak):
    f = 'views/akademia_ikastaroa_templates.xml'
    _, _, el = xml_bilatu(id_)
    if not p.egiaztatu(el is not None and el.tag == 'template', f'"{id_}" txantiloia.',
                       f'Ez dago "{id_}" txantiloirik manifestuko XML fitxategietan.',
                       f'{f} sortu eta manifestuan gehitu.'):
        return
    testua = ET.tostring(el, encoding='unicode')
    for a in aldagaiak:
        if a not in testua:
            p.falta(f'"{id_}" txantiloiak ez du "{a}" erabiltzen.')
    xml_id_odoon(p, db, id_, 'ir.ui.view', 'Txantiloia')


def P18(db, E):
    p = Pausoa('P18', 'Lehen kontrolatzailea (aukerakoa)', '12. blokea')
    k, _ = kontrolatzailea()
    if not p.egiaztatu(k is not None, 'controllers/main.py: http.Controller klasea.',
                       'Ez dago http.Controller-etik datorren klaserik controllers/main.py fitxategian.'):
        return p
    p.egiaztatu('main' in inportazioak('controllers/__init__.py'), 'controllers/__init__.py: "from . import main".',
                'controllers/__init__.py fitxategiak ez du "main" inportatzen.')
    p.egiaztatu('controllers' in inportazioak('__init__.py'), '__init__.py: "from . import controllers".',
                'Moduluaren __init__.py fitxategiak ez du "controllers" inportatzen.')
    ibilbidea_egiaztatu(p, '/akademia')
    return p


def P19(db, E):
    p = Pausoa('P19', 'Ikastaroen zerrenda, QWeb (aukerakoa)', '12. blokea')
    ibilbidea_egiaztatu(p, '/akademia/ikastaroak', 'ikastaroa_zerrenda')
    f = 'views/akademia_ikastaroa_templates.xml'
    if p.egiaztatu(os.path.isfile(bidea(f)), f'{f} badago.', f'{f} fitxategia ez dago.'):
        manifestuan(p, f)
    txantiloia_egiaztatu(p, db, 'ikastaroa_zerrenda', ['t-foreach', 't-out'])
    return p


def P20(db, E):
    p = Pausoa('P20', 'Ikastaro baten fitxa (aukerakoa)', '12. blokea')
    ibilbidea_egiaztatu(p, '/akademia/ikastaroak/<model("akademia.ikastaroa"):ikastaroa>', 'ikastaroa_fitxa')
    txantiloia_egiaztatu(p, db, 'ikastaroa_fitxa', ['saio_idak'])
    return p


PAUSOAK = [P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11, P12, P13, P14, P15, P16, P17, P18, P19, P20]


# ---------------------------------------------------------------- nagusia
def main():
    args = sys.argv[1:]
    muga, db_izena = 17, None
    i = 0
    while i < len(args):
        a = args[i]
        if a in ('-d', '--db') and i + 1 < len(args):
            db_izena = args[i + 1]
            i += 1
        elif re.fullmatch(r'[Pp]?\d+', a):
            muga = max(1, min(20, int(a.lstrip('Pp'))))
        elif a in ('-h', '--help'):
            print(__doc__)
            return 0
        i += 1

    print(kol(f'=== "{MODULUA}" moduluaren egiaztapena (P1-P{muga}) ===', '1'))
    o = orokorrak()
    if not os.path.isdir(MOD_DIR):
        idatzi(o)
        return 0
    db = DB(db_izena)
    if db.ondo:
        print(f'Datu-basea: {db.izena}')
    else:
        print(f'{ABISUA} Odoo-ren datu-basea ez da egiaztatuko: {db.errorea}')
        print('         Fitxategiak bakarrik egiaztatzen dira.')
    print()
    if not o.ondo:
        idatzi(o)

    E = python_klaseak()
    emaitzak = []
    for f in PAUSOAK[:muga]:
        try:
            p = f(db, E)
        except Exception as e:  # noqa: BLE001
            p = Pausoa(f.__name__, 'Errorea egiaztatzean', '')
            p.falta(f'Ezin izan da egiaztatu ({e.__class__.__name__}: {e}). Begiratu aurreko pausoak.')
        emaitzak.append(p)
        idatzi(p)

    ondo = [p for p in emaitzak if p.ondo]
    lehena = next((p for p in emaitzak if not p.ondo), None)
    print(kol('=== Laburpena ===', '1'))
    print(f'{len(ondo)}/{len(emaitzak)} pauso osatuta.')
    if not o.ondo:
        print('Fitxategietan erroreak daude (ikus "0. Fitxategien egoera orokorra"). Odoo-k ezin du modulua kargatu horiek konpondu arte.')
    if lehena:
        print(f'Lehen pauso osatugabea: {lehena.kodea} ({lehena.izena}, {lehena.atala}).')
    elif o.ondo:
        print(kol('Pauso guztiak osatuta. Zorionak!', '32'))
    # Beti 0: bestela Docker-ek "What's next" iradokizunak erakusten ditu.
    return 0


def idatzi(p):
    egoera = OK if p.ondo else FALTA
    burua = f'{p.kodea}. {p.izena}' + (f' ({p.atala})' if p.atala else '')
    print(f'{egoera} {kol(burua, "1")}')
    if p.ondo and all(e == 'ok' for e, _, _ in p.emaitzak):
        print()
        return
    for e, testua, irad in p.emaitzak:
        if e == 'ok':
            continue
        marka = FALTA if e == 'falta' else ABISUA
        print(f'   {marka} {testua}')
        if irad:
            print(f'           -> {irad}')
    print()


if __name__ == '__main__':
    sys.exit(main())
