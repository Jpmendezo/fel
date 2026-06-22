from odoo import models, fields


class Partner(models.Model):

    _inherit = "res.partner"

    tax_identifier_category = fields.Selection(selection=[("NIT", "NIT"), ("CUI", "CUI"),
                                                          ("EXT", "Extranjero")],
                                               string="Categoría del identificador tributario",
                                               required=True)
