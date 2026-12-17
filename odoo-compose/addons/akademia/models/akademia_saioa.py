from odoo import api, fields, models


class Saioa(models.Model):
    _name = 'akademia.saioa'
    _description = 'Saioa'

    name = fields.Char(string="Izena", required=True)
    hasiera_data = fields.Date(string="Hasiera data", default=fields.Date.today)
    iraupena = fields.Float(
        string="Iraupena", digits=(6, 2),
        help="Iraupena egunetan")
    ikasleak = fields.Integer(string="Ikasle kopurua")

    irakaslea_id = fields.Many2one(
        'res.partner', string="Irakaslea",
        domain=['|', ('irakaslea', '=', True),
                ('category_id.name', 'ilike', "Monitorea")])
    ikastaroa_id = fields.Many2one(
        'akademia.ikastaroa', string="Ikastaroa",
        ondelete='cascade', required=True)
    ikasle_idak = fields.Many2many('res.partner', string="Ikasleak")

    bertaratutako_ikasleak = fields.Float(
        string="Bertaratutako ikasleak (%)",
        compute='_compute_bertaratutako_ikasleak')

    aktibo = fields.Boolean(string="Aktibo", default=True)

    state = fields.Selection([
        ('zirriborroa', "Zirriborroa"),
        ('baieztatuta', "Baieztatuta"),
        ('eginda', "Eginda"),
    ], string="Egoera", default='zirriborroa')

    @api.depends('ikasleak', 'ikasle_idak')
    def _compute_bertaratutako_ikasleak(self):
        for saioa in self:
            if not saioa.ikasleak:
                saioa.bertaratutako_ikasleak = 0.0
            else:
                saioa.bertaratutako_ikasleak = (
                    100.0 * len(saioa.ikasle_idak) / saioa.ikasleak)

    def action_baieztatu(self):
        for saioa in self:
            saioa.state = 'baieztatuta'

    def action_eginda(self):
        for saioa in self:
            saioa.state = 'eginda'

    def action_zirriborroa(self):
        for saioa in self:
            saioa.state = 'zirriborroa'
