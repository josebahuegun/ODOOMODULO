from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    irakaslea = fields.Boolean(string="Irakaslea", default=False)
    saio_idak = fields.Many2many(
        'akademia.saioa', string="Bertaratutako saioak", readonly=True)
