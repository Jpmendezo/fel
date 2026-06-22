from odoo import models, fields


class ElectronicTaxDocumentConfiguration(models.Model):

    _sql_constraints = [("company_partner_unique", "UNIQUE (company_id, partner_id)",
                         "The company and partner configuration must be unique!")]

    _name = "electronic_tax_document.configuration"
    _description = "Electronic tax document configuration"

    company_id = fields.Many2one(comodel_name="res.company", string="Empresa", required=True)
    partner_id = fields.Many2one(comodel_name="electronic_tax_document.partner",
                                 domain=[("active", "=", True)],
                                 string="Proveedor",
                                 required=True)
    tax_regime = fields.Selection(selection=[("GEN", "General"), ("PEQ", "Pequeño Contribuyente"),
                                             ("PEE", "Pequeño Contribuyente Electrónico"), ("AGR", "Agropecuario"),
                                             ("AGE", "Agropecuario Electrónico")],
                                  string="Régimen del impuesto",
                                  required=True,
                                  default="GEN")
    username = fields.Char(size=64, string="Usuario", required=True)
    alias = fields.Char(size=64, string="Alias", required=True)
    signature_key = fields.Char(size=64, string="Llave de firma para conectarse al certificador", required=True)
    certification_key = fields.Char(size=64,
                                    string="Llave de certificación para conectarse al certificador",
                                    required=True)
    electronic_tax_document_phrase_configuration_ids = fields.One2many("electronic_tax_document.phrase_configuration",
                                                                       "electronic_tax_document_configuration_id",
                                                                       string="Configuración de Frases",
                                                                       required=True)
