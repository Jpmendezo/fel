from odoo import models


class AccountInvoiceReversal(models.TransientModel):

    _inherit = "account.move.reversal"
    _description = "Account move reversal"

    def refund_moves(self):
        reversal_type = 'refund'

        self._pre_invoice_reversal(reversal_type)

        refund_moves = super(AccountInvoiceReversal, self).refund_moves()

        self._post_invoice_reversal(reversal_type)

        return refund_moves

    def modify_moves(self):
        reversal_type = 'modify'

        self._pre_invoice_reversal(reversal_type)

        modify_moves = super(AccountInvoiceReversal, self).modify_moves()

        self._post_invoice_reversal(reversal_type)

        return modify_moves

    def _pre_invoice_reversal(self, reversal_type):
        origin_invoice_id = self._context.get("active_id")
        is_etd = True

        if origin_invoice_id:
            origin_invoice = self.env["account.move"].browse(origin_invoice_id)
            is_etd = origin_invoice.is_etd

        self.env.context = dict(self.env.context)
        self.env.context.update({
            "is_etd": is_etd,
            "credit_note_reason": self.reason,
            "reversal_type": reversal_type,
            "is_credit_note_from_form_popup": True
        })

    def _post_invoice_reversal(self, reversal_type):
        invoice_reversed = self._context.get("new_reversal_invoices")

        # Not electronic tax document
        if not invoice_reversed:
            return

        electronic_tax_document_invoice_type_code = "NCRE"

        electronic_tax_document_invoice_type = self.env["electronic_tax_document.invoice_type"].search(
            [("code", "=", electronic_tax_document_invoice_type_code)])

        invoice_reversed.write({
            "electronic_tax_document_invoice_type_id": electronic_tax_document_invoice_type.id,
            "reversal_type": reversal_type,
            "is_reversal": True
        })
