from odoo import api, models, fields


class ElectronicTaxDocumentPhraseConfiguration(models.Model):

    _name = "electronic_tax_document.phrase_configuration"
    _description = "Electronic tax document phrase configuration"

    electronic_tax_document_configuration_id = fields.Many2one(
        "electronic_tax_document.configuration",
        string="Configuración de Impuesto",
        required=True)
    phrase_type_id = fields.Many2one("electronic_tax_document.sat_phrase_type",
                                     string="Tipo de frase",
                                     domain=[("active", "=", True)],
                                     required=True)
    phrase_subtype_id = fields.Many2one(
        "electronic_tax_document.sat_phrase_subtype",
        string="Subtipo de frase",
        required=True)

    @api.onchange("phrase_type_id")
    def onchange_phrase_type_id(self):
        resource = {
            "domain": {
                "phrase_subtype_id": [
                    "&",
                    ("electronic_tax_document_sat_phrase_type_id", "=",
                     self.phrase_type_id.id), ("active", "=", True)
                ],
            }
        }

        return resource
