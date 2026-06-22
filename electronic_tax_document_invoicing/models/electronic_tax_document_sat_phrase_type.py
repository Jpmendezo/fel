from odoo import models, fields


class ElectronicTaxDocumentSatPhraseType(models.Model):

    _name = "electronic_tax_document.sat_phrase_type"
    _description = "Electronic tax document sat phrase type"

    electronic_tax_document_sat_phrase_subtype_ids = fields.One2many("electronic_tax_document.sat_phrase_subtype",
                                                                     "electronic_tax_document_sat_phrase_type_id")
    code = fields.Char(size=16, required=True)
    name = fields.Text(required=True)
    description = fields.Text()
    active = fields.Boolean(required=True, default=False)
