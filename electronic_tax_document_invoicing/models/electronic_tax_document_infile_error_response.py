from odoo import models, fields


class ElectronicTaxDocumentInfileErrorResponse(models.Model):

    _name = "electronic_tax_document.infile_error_response"
    _description = "Infile error response"

    electronic_tax_document_infile_error_detail_response_ids = fields.One2many("electronic_tax_document.infile_error_detail_response",
                                                                               "electronic_tax_document_infile_error_response_id",
                                                                               "Electronic tax document infile error details")
    description = fields.Text(required=True)
