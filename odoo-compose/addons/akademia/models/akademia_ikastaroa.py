from odoo import fields, models


class Ikastaroa(models.Model):
    _name = 'akademia.ikastaroa'
    _description = 'Ikastaroa'

    name = fields.Char(string="Izena", required=True)
    deskribapena = fields.Text(string="Deskribapena")
    arduradun_id = fields.Many2one(
        'res.users', string="Arduraduna", ondelete='set null', index=True)
    saio_idak = fields.One2many(
        'akademia.saioa', 'ikastaroa_id', string="Saioak")
