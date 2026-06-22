from odoo import models, fields


class Product(models.Model):
    _inherit = "product.product"

    product_sat_category = fields.Selection(selection=[("B", "Bien"),
                                                       ("S", "Servicio")],
                                            string="Categoría del producto",
                                            required=True,
                                            default="B")
