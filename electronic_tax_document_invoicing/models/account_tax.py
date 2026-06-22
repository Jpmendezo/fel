from odoo import models, fields


class AccountTax(models.Model):

    _inherit = "account.tax"

    electronic_tax_document_tax_type = fields.Selection(selection=[("IVA", "Iva"),
                                                                   ("PETROLEO", "Petróleo"),
                                                                   ("TURISMO HOSPEDAJE", "Turismo Hospedaje"),
                                                                   ("TURISMO PASAJES", "Turismo Pasajes"),
                                                                   ("TIMBRE DE PRENSA", "timbre de prensa"),
                                                                   ("BOMBEROS", "Bomberos"),
                                                                   ("TASA MUNICIPAL", "Tasa Municipal"),
                                                                   ("BEBIDAS ALCOHOLICAS", "Bebidas Alcohólicas"),
                                                                   ("TABACO", "Tabaco"),
                                                                   ("CEMENTO", "Cemento"),
                                                                   ("BEBIDAS NO ALCOHOLICAS", "Bebidas no Alcohólicas"),
                                                                   ("TARIFA PORTUARIA", "Tarifa Portuaria")],
                                                        string="Tipo de impuesto",
                                                        required=True,
                                                        default="IVA")
