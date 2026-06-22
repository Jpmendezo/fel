from odoo import api, models, fields, exceptions
from ..electronic_tax_document.models.electronic_tax_document import ElectronicTaxDocumentBuilder
from ..electronic_tax_document.services.infile_electronic_tax_document_request_service import InfileElectronicTaxDocumentRequestService
import datetime
import json
from collections import namedtuple


class AccountMove(models.Model):

    _inherit = "account.move"

    INVOICE_DATE_PATTERN = "%Y-%m-%d"
    REVERSAL_TYPE_REFUND = "refund"
    REVERSAL_TYPE_CANCEL = "cancel"
    REVERSAL_TYPE_MODIFY = "modify"
    NOT_ALLOW_ELECTRONIC_DOCUMENT_IN = ["in_invoice", "in_refund"]

    def _compute_toggle_emit_electronic_tax_document_form_button(self):
        self._do_toggle_emit_etd_form_button()

    def _compute_toggle_form_buttons(self):
        self._do_compute_toggle_form_buttons()

    def _compute_is_cancelled(self):
        invoice_reversed = self.env["account.move"].search([("reversed_entry_id", "=", self.id)])
        self.is_cancelled = False or self.is_cancellation if not invoice_reversed else invoice_reversed.is_cancellation or self.is_cancellation

    partner_id_vat = fields.Char(related="partner_id.vat")
    electronic_tax_document_invoice_type_id = fields.Many2one(comodel_name="electronic_tax_document.invoice_type",
                                                              string="Tipo de documento fiscal",
                                                              readonly=True,
                                                              index=True)
    electronic_tax_document_configuration_id = fields.Many2one("electronic_tax_document.configuration",
                                                               index=True)
    etd_certification_uuid = fields.Char(size=128,
                                         string="Código de autorización",
                                         readonly=True,
                                         index=True)
    etd_certification_datetime = fields.Char(size=128,
                                             string="Fecha de autorización",
                                             readonly=True,
                                             index=True)
    etd_certification_serie = fields.Char(size=128,
                                          string="Serie certificación",
                                          readonly=True,
                                          index=True)
    etd_certification_number = fields.Char(size=128,
                                           string="Número certificación",
                                           readonly=True,
                                           index=True)
    etd_additional_certification_uuid = fields.Char(size=128,
                                                    string="Código de autorización adicional",
                                                    readonly=True,
                                                    index=True)
    etd_additional_certification_datetime = fields.Date(string="Fecha de certificación adicional",
                                                        readonly=True,
                                                        index=True)
    etd_additional_certification_serie = fields.Char(size=128,
                                                     string="Serie certificación adicional",
                                                     readonly=True,
                                                     index=True)
    etd_additional_certification_number = fields.Char(size=128,
                                                      string="Número certificación adicional",
                                                      readonly=True,
                                                      index=True)
    etd_certification_uuid_type = fields.Selection([("origin", "Indica que el código UUID adicional hace referencia a una factura origen"),
                                                    ("reversal", "Indica que el código UUID adicional hace referencia a una reversa")],
                                                   index=True,
                                                   string="Tipo de código de autorización")
    is_etd = fields.Boolean(string="Es documento fiscal electrónico?",
                            readonly=True,
                            default=True)
    is_cancellation = fields.Boolean(string="Es anulación?",
                                     readonly=True,
                                     default=False)
    is_reversal = fields.Boolean(default=False)
    reversal_type = fields.Selection([("refund", "Create a draft credit note"),
                                      ("cancel", "Cancel: create credit note and reconcile"),
                                      ("modify", "Modify: create credit note, reconcile and create a new draft invoice")],
                                     index=True,
                                     string="Refund method")
    is_etd_generated = fields.Boolean(default=False)
    hide_emit_etd_form_button = fields.Boolean(compute="_compute_toggle_emit_electronic_tax_document_form_button",
                                               store=False,
                                               default=True)
    hide_form_buttons = fields.Boolean(compute="_compute_toggle_form_buttons",
                                       store=False,
                                       default=True)
    is_cancelled = fields.Boolean(compute="_compute_is_cancelled",
                                  store=False,
                                  string="Anulada?",
                                  default=False)
    electronic_tax_document_phrases = fields.Text(string="Frases en la Factura",
                                                  readonly=True)

    def action_post(self):
        super(AccountMove, self).action_post()

        if self.move_type not in self.NOT_ALLOW_ELECTRONIC_DOCUMENT_IN:
            self._process_electronic_tax_document()

    def _reverse_moves(self, default_values_list=None, cancel=False):
        new_refund_invoices = super(AccountMove, self)._reverse_moves(default_values_list, cancel)

        if self.move_type and self.move_type not in self.NOT_ALLOW_ELECTRONIC_DOCUMENT_IN:
            self._process_electronic_tax_document()

        if self.move_type and self.move_type not in self.NOT_ALLOW_ELECTRONIC_DOCUMENT_IN:
            self._post_reversal(new_refund_invoices)

        return new_refund_invoices

    @api.onchange("move_type")
    @api.depends("move_type", "electronic_tax_document_invoice_type_id", "is_reversal")
    def on_change_move_type(self):
        is_reversal = self._is_reversal()

        self.is_reversal = is_reversal

        domain = [
            ("is_reversal", "=", is_reversal),
            ("active", "=", True)
        ]

        electronic_tax_document_invoice_type_id = self.env['electronic_tax_document.invoice_type'].search(domain, limit=1)

        self.electronic_tax_document_invoice_type_id = electronic_tax_document_invoice_type_id

    def button_emit_electronic_tax_document(self):
        self.ensure_one()

        origin_invoice = self._invoice_from_invoice_payments_widget()

        if not origin_invoice.etd_certification_uuid:
            raise exceptions.ValidationError("Se require asignar una factura electrónica a la nota de crédito para poder validarla de forma electrónica.")

        self.is_cancellation = True if self.electronic_tax_document_invoice_type_id.code == "ANUL" else self.is_cancellation

        self._process_electronic_tax_document_reversal_request(self.reversal_type, self.is_cancellation)

    @api.onchange("is_etd")
    @api.depends("is_etd")
    def on_change_is_etd(self):
        self._do_toggle_emit_etd_form_button()
        self._do_compute_toggle_form_buttons()

    def button_show_cancel_invoice_view(self):
        return self.env["ir.actions.actions"]._for_xml_id("electronic_tax_document_invoicing.action_view_etd_account_move_cancellation_form")

    def cancel_invoice(self):
        super(AccountMove, self).button_draft()
        super(AccountMove, self).button_cancel()

        self.is_cancellation = True

        if self.is_etd:
            self._process_electronic_tax_document()

    @api.model
    def get_invoice_origin(self, etd_additional_certification_uuid):
        return self.env['account.move'].search([('etd_certification_uuid', '=', etd_additional_certification_uuid)], limit=1)

    def _post_reversal(self, new_reversal_invoices):
        if not self.is_etd:
            return

        self.env.context = dict(self.env.context)
        self.env.context.update({"new_reversal_invoices": new_reversal_invoices})

        return new_reversal_invoices

    def _process_electronic_tax_document(self):
        is_etd = self._context.get("is_etd", True)
        is_credit_note_from_form_popup = self._context.get("is_credit_note_from_form_popup")

        if not (self.is_etd and is_etd):
            return

        if self._is_entry():
            return

        if self.is_cancellation:
            self._process_electronic_tax_document_reversal_request(self.REVERSAL_TYPE_CANCEL, True)

            return

        if self._is_reversal():
            refund_type = self.reversal_type

            if refund_type and refund_type == self.REVERSAL_TYPE_REFUND:
                self._process_electronic_tax_document_reversal_request(refund_type)

            # A credit note created from scratch [credit note form]
            return

        if self.state != 'draft' and not is_credit_note_from_form_popup:
            self._process_electronic_tax_document_invoice_request()

    def _process_electronic_tax_document_reversal_request(self, reversal_type, is_cancellation=False):
        electronic_tax_document = self._build_refund_request(reversal_type, is_cancellation)

        self._process_electronic_tax_document_request_service(electronic_tax_document, True)

    def _process_electronic_tax_document_invoice_request(self):
        electronic_tax_document = self._build_invoice_request()

        self._process_electronic_tax_document_request_service(electronic_tax_document)

    def _is_reversal(self):
        return self.move_type.find("refund") >= 0

    def _is_entry(self):
        return self.move_type.find("entry") >= 0

    def _get_data_origin_invoice(self, reversal_type):
        if reversal_type == self.REVERSAL_TYPE_CANCEL:
            invoice_dictionary = self.env["account.move"].search_read([('id', '=', self.id)], limit=1)

            if not invoice_dictionary:
                raise exceptions.ValidationError("Se require asignar una factura electrónica a la anulación para poder validarla de forma electrónica.")

            invoice_model = namedtuple('InvoiceModel', invoice_dictionary[0].keys())

            invoice = invoice_model(**invoice_dictionary[0])

            return invoice

        # A credit note created from scratch [credit note form]
        if not reversal_type:
            return self._invoice_from_invoice_payments_widget()

        if reversal_type == self.REVERSAL_TYPE_REFUND:
            return self.reversed_entry_id

        return self.env["account.move"].browse(self._context.get("active_id"))

    def _set_electronic_tax_document_invoice_type_id(self, invoice_type):
        sql = """
            SELECT id
            FROM electronic_tax_document_invoice_type
            WHERE code = '%s'
                AND active = true
        """

        self._cr.execute(sql % (invoice_type))
        electronic_tax_document_invoice_type = self._cr.fetchone()

        electronic_tax_document_invoice_type_model = self.env["electronic_tax_document.invoice_type"]
        self.electronic_tax_document_invoice_type_id = electronic_tax_document_invoice_type_model.browse(electronic_tax_document_invoice_type)

    def _build_invoice_request(self):
        electronic_tax_document_builder = self._build_electronic_tax_document_builder(self.company_id,
                                                                                      self.partner_id,
                                                                                      self.id,
                                                                                      self.electronic_tax_document_invoice_type_id,
                                                                                      self.invoice_line_ids,
                                                                                      self.amount_tax,
                                                                                      self.amount_total,
                                                                                      self.currency_id.display_name,
                                                                                      datetime.datetime.strptime(datetime.datetime.strftime(
                                                                                          self.invoice_date, self.INVOICE_DATE_PATTERN), self.INVOICE_DATE_PATTERN),
                                                                                      datetime.datetime.strptime(datetime.datetime.strftime(self.invoice_date_due, self.INVOICE_DATE_PATTERN), self.INVOICE_DATE_PATTERN))

        return electronic_tax_document_builder.build()

    def _build_refund_request(self, reversal_type, is_cancellation):
        origin_invoice = self._get_data_origin_invoice(reversal_type)

        # Set default credit note type NCRE if the document created doesn't have anyone assigned yet
        if not self.electronic_tax_document_invoice_type_id:
            self._set_electronic_tax_document_invoice_type_id("NCRE")

        reason = self._context.get(
            "cancellation_reason") if reversal_type == self.REVERSAL_TYPE_CANCEL else self._context.get("credit_note_reason")

        electronic_tax_document_builder = self._build_electronic_tax_document_builder(
            self.company_id, self.partner_id, self.id,
            self.electronic_tax_document_invoice_type_id,
            self.invoice_line_ids, self.amount_tax, self.amount_total,
            self.currency_id.display_name,
            datetime.datetime.strptime(datetime.datetime.strftime(self.invoice_date,
                                                                  self.INVOICE_DATE_PATTERN),
                                       self.INVOICE_DATE_PATTERN),
            None)

        electronic_tax_document_refund_builder = self._append_reversal_data_to_electronic_tax_document_builder(electronic_tax_document_builder,
                                                                                                               is_cancellation,
                                                                                                               True,
                                                                                                               origin_invoice,
                                                                                                               datetime.datetime.strptime(datetime.datetime.strftime(
                                                                                                                   origin_invoice.invoice_date, self.INVOICE_DATE_PATTERN), self.INVOICE_DATE_PATTERN),
                                                                                                               reason)

        return electronic_tax_document_refund_builder.build()

    def _process_electronic_tax_document_request_service(self, electronic_tax_document, is_reversal=False):
        electronic_tax_document_request_service = InfileElectronicTaxDocumentRequestService()

        electronic_tax_document_service_response = electronic_tax_document_request_service.certificate(self, electronic_tax_document)

        self.electronic_tax_document_configuration_id = self.company_id.electronic_tax_document_configuration_ids[0].id
        self.is_etd_generated = True

        self._store_electronic_tax_document_service_response(electronic_tax_document_service_response, electronic_tax_document)

    def _store_electronic_tax_document_service_response(self, electronic_tax_document_service_response, electronic_tax_document):
        etd_certification_uuid = electronic_tax_document_service_response["certification_uuid"]
        etd_certification_datetime = electronic_tax_document_service_response["certification_datetime"]
        etd_certification_serie = electronic_tax_document_service_response["certification_serie"]
        etd_certification_number = electronic_tax_document_service_response["certification_number"]
        electronic_tax_document_phrases = electronic_tax_document_service_response["electronic_tax_document_phrases"]

        if self.is_cancellation:
            self.etd_additional_certification_uuid = etd_certification_uuid
            self.etd_additional_certification_datetime = etd_certification_datetime
            self.etd_additional_certification_serie = etd_certification_serie
            self.etd_additional_certification_number = etd_certification_number

            reason = self._context.get("cancellation_reason")
            self.ref = '{} {}, {}'.format('Cancellation of:', electronic_tax_document.origin_invoice.name, reason)

            return

        if self.is_reversal:
            self.etd_additional_certification_uuid = electronic_tax_document.origin_invoice.etd_certification_uuid

        self.etd_certification_uuid = etd_certification_uuid
        self.etd_certification_datetime = etd_certification_datetime
        self.etd_certification_serie = etd_certification_serie
        self.etd_certification_number = etd_certification_number
        self.electronic_tax_document_phrases = electronic_tax_document_phrases

    def _build_electronic_tax_document_builder(self, company, partner,
                                               invoice_id, invoice_type,
                                               invoice_lines, amount_tax,
                                               amount_total, currency,
                                               date_invoice, date_due):

        electronic_tax_document_builder = ElectronicTaxDocumentBuilder()

        return (
            electronic_tax_document_builder
                .company(company)
                .partner(partner)
                .invoice_id(invoice_id)
                .invoice_type(invoice_type)
                .invoice_lines(invoice_lines)
                .amount_tax(amount_tax)
                .amount_total(amount_total)
                .currency(currency)
                .invoice_date(date_invoice)
                .invoice_date_due(date_due)
        )

    def _append_reversal_data_to_electronic_tax_document_builder(self, electronic_tax_document_builder, is_cancellation, is_reversal,
                                                                 origin_invoice, origin_invoice_date,
                                                                 reason):

        return (
            electronic_tax_document_builder
                .is_cancellation(is_cancellation)
                .is_reversal(is_reversal)
                .origin_invoice(origin_invoice)
                .origin_invoice_date(origin_invoice_date)
                .reason(reason)
        )

    def _do_toggle_emit_etd_form_button(self):
        toggle = True
        if self.is_etd:
            toggle = (self.is_reversal and self.is_etd_generated and self.payment_state in ['paid']) or (
                self.is_reversal and self.is_etd_generated == False and self.state in ['draft']) or (
                not self.is_reversal)

        self.hide_emit_etd_form_button = toggle

    def _do_compute_toggle_form_buttons(self):
        toggle = self.is_move_sent or self.move_type not in ["out_invoice", "out_refund"] or self.state != "posted"
        if self.is_etd:
            toggle = (self.is_reversal and self.is_etd_generated == False and self.state in ["posted"])

        self.hide_form_buttons = toggle

    def _invoice_from_invoice_payments_widget(self):
        if not self.invoice_payments_widget:
            raise exceptions.ValidationError("Se require asignar una factura a la nota de crédito para poder validarla de forma electrónica.")

        invoice_payments_widget_content = self.invoice_payments_widget['content']
        origin_invoice_move_id = invoice_payments_widget_content[0]['move_id']
        origin_invoice = self.env["account.move"].browse(origin_invoice_move_id)

        return origin_invoice
