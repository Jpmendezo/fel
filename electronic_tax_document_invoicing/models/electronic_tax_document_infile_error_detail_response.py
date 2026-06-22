from odoo import models, fields


class ElectronicTaxDocumentInfileErrorDetailResponse(models.Model):

    _name = "electronic_tax_document.infile_error_detail_response"
    _description = "Infile error detail response"

    electronic_tax_document_infile_error_response_id = fields.Many2one("electronic_tax_document.infile_error_response")
    source = fields.Text(required=True)
    message = fields.Text(required=True)
    category = fields.Text(required=True)
    numeral = fields.Text(required=True)
    valiation = fields.Text(required=True)
