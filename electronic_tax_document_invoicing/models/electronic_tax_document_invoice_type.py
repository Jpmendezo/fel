from odoo import models, fields


class ElectronicTaxDocumentInvoiceType(models.Model):

    _name = "electronic_tax_document.invoice_type"
    _description = "Electronic tax document invoice type"

    code = fields.Char(size=16, required=True)
    name = fields.Text(required=True)
    description = fields.Text()
    is_reversal = fields.Boolean()
    active = fields.Boolean(required=True, default=False)
