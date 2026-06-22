from odoo import models, fields


class ElectronicTaxDocumentPartner(models.Model):

    _name = "electronic_tax_document.partner"
    _description = "Electronic tax document partner configuration"

    name = fields.Char(size=64, required=True)
    nit  = fields.Char(size=15, required=True)
    active = fields.Boolean(required=True, default=False)
