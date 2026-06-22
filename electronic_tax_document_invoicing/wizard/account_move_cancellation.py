from odoo import models, fields


class AccountMoveCancellation(models.TransientModel):

    _name = "electronic_tax_document.account.move.cancellation"
    _description = "Account move cancellation"

    reason = fields.Char(size=128,
                         string="Razón de la anulación")

    def button_cancel_invoice(self):
        account_move_id = self.env.context.get('active_id')

        if account_move_id:
            self.env.context = dict(self.env.context)
            self.env.context.update({
                "cancellation_reason": self.reason,
            })

            account_move = self.env['account.move'].browse(account_move_id)
            account_move.cancel_invoice()

        return {'type': 'ir.actions.act_window_close'}
