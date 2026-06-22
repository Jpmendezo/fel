from odoo import models, fields


class Company(models.Model):

    _inherit = "res.company"

    electronic_tax_document_configuration_ids = fields.One2many("electronic_tax_document.configuration",
                                                                "company_id")
    commercial_name = fields.Char(size=128,
                                  string="Nombre Comercial",
                                  required=True,
                                  index=True)
