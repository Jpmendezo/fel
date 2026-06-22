from odoo import models, fields


class ElectronicTaxDocumentSatPhraseSubType(models.Model):

    _name = "electronic_tax_document.sat_phrase_subtype"
    _description = "Electronic tax document sat phrase subtype"

    electronic_tax_document_sat_phrase_type_id = fields.Many2one("electronic_tax_document.sat_phrase_type")
    code = fields.Char(size=16, required=True)
    name = fields.Text(required=True)
    legend_on_invoice = fields.Text(required=False)
    description = fields.Text()
    active = fields.Boolean(required=True, default=False)
