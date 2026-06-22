from odoo import exceptions
from ..models.electronic_tax_document import ElectronicTaxDocument
from ..external.infile.emisor import emisor
from ..external.infile.receptor import receptor
from ..external.infile import InfileFel
from . import ElectronicTaxDocumentRequestService
from . import infile_electronic_tax_document_response_service
import pytz
import datetime


class InfileElectronicTaxDocumentRequestService(ElectronicTaxDocumentRequestService):

    def __init__(self):
        self.__GUATEMALA_TIMEZONE = "America/Guatemala"
        self.__FEL_INVOICE_DATETIME_PATTERN = "%Y-%m-%dT%H:%M:%S%z"
        self.__FEL_INVOICE_DATE_PATTERN = "%Y-%m-%d"
        self.__DEFAULT_BRANCH_CODE = "1"
        self.__TAXABLE_UNIT_CODE = 1  # 1: IVA | 2: EXPORTATION
        self.__TAX_NAME = "IVA"
        self.__DEFAULT_PAYMENT_NUMBER = 1  # It means, quota number
        self.__GUATEMALA_UTC_TIMEZONE_OFFSET = "06:00"
        self.__EMPTY = ""
        self.electronic_tax_document_response_service = infile_electronic_tax_document_response_service.InfileElectronicTaxDocumentResponseService()

    def certificate(self, orm_context_model, electronic_tax_document):
        electronic_tax_document_configurations = electronic_tax_document.company.electronic_tax_document_configuration_ids

        if not electronic_tax_document_configurations:
            raise exceptions.ValidationErrorException("Es necesario agregar la configuración de la factura electrónica.")

        sender = self.__build_sender(electronic_tax_document)
        receiver = self.__build_receiver(electronic_tax_document)
        items = self.__build_items(electronic_tax_document)
        tax_totals = self.__build_tax_totals(electronic_tax_document)
        totals = self.__build_totals(electronic_tax_document, tax_totals)
        infile_electronic_tax_document = self.__build_electronic_tax_document(electronic_tax_document, sender, receiver, items, totals)

        # ------------------------------------
        # NIT required for amount >= 2500
        # ------------------------------------
        total_amount_bill = electronic_tax_document.amount_total
        if total_amount_bill >= 2500:
            tax_id = (electronic_tax_document.partner.vat if electronic_tax_document.partner.vat else "").strip().upper()
            if tax_id in ["", "CF", "C/F"]:
                raise exceptions.ValidationError("El monto máximo permitido a facturar para un nit CF es de Q. 2,500.00.")

        electronic_tax_document_response = self.__emit_electronic_tax_document(infile_electronic_tax_document, electronic_tax_document)

        return self.__process_response(orm_context_model, electronic_tax_document, electronic_tax_document_response)

    def __emit_electronic_tax_document(self, infile_electronic_tax_document, electronic_tax_document):
        # Cancellation
        if electronic_tax_document.is_cancellation:
            return infile_electronic_tax_document.anular(
                self.__convert_date_to_electronic_tax_document_date(electronic_tax_document.invoice_date, True),
                electronic_tax_document.company.vat,
                self.__convert_date_to_electronic_tax_document_date(electronic_tax_document.origin_invoice_date, True),
                electronic_tax_document.partner.vat,
                electronic_tax_document.origin_invoice.etd_certification_uuid,
                electronic_tax_document.reason
            )

        return infile_electronic_tax_document.certificar()

    def __process_response(self, orm_context_model, electronic_tax_document, electronic_tax_document_response):
        if not electronic_tax_document_response["resultado"]:
            error = self.electronic_tax_document_response_service.on_error(orm_context_model, electronic_tax_document_response)

            raise exceptions.ValidationError("{0}\n\n{1}".format(error["description"], "\n".join(error["details"])))

        return self.electronic_tax_document_response_service.on_ok(electronic_tax_document, electronic_tax_document_response)

    def __build_sender(self, electronic_tax_document):
        sender = emisor()

        sender_email = electronic_tax_document.company.email if electronic_tax_document.company.email else self.__EMPTY

        sender.set_direccion(electronic_tax_document.company.street, electronic_tax_document.company.zip, electronic_tax_document.company.city,
                             electronic_tax_document.company.state_id.name, electronic_tax_document.company.country_id.code)
        tax_regime = electronic_tax_document.company.electronic_tax_document_configuration_ids[0].tax_regime
        sender.set_datos_emisor(tax_regime, self.__DEFAULT_BRANCH_CODE, sender_email,
                                electronic_tax_document.company.vat, electronic_tax_document.company.commercial_name, electronic_tax_document.company.name)

        return sender

    def __build_receiver(self, electronic_tax_document):
        receiver = receptor()

        partner_email = electronic_tax_document.partner.email if electronic_tax_document.partner.email else self.__EMPTY

        receiver.set_direccion(electronic_tax_document.partner.street, electronic_tax_document.partner.zip, electronic_tax_document.partner.city,
                               electronic_tax_document.partner.state_id.name, electronic_tax_document.partner.country_id.code)
        receiver.set_datos_receptor(partner_email, electronic_tax_document.partner.vat,
                                    electronic_tax_document.partner.name, electronic_tax_document.partner.tax_identifier_category)

        return receiver

    def __build_items(self, electronic_tax_document):
        items = []

        for index, invoice_line in enumerate(electronic_tax_document.invoice_lines):
            item = InfileFel.item()
            item.set_numero_linea(index + 1)
            item.set_bien_o_servicio(invoice_line.product_id.product_sat_category)
            item.set_cantidad(invoice_line.quantity)
            item.set_unidad_medida(invoice_line.product_uom_id.name[0:3])
            item.set_descripcion(invoice_line.name)

            price = invoice_line.price_unit * invoice_line.quantity

            item.set_precio_unitario(invoice_line.price_unit)
            item.set_precio(self.__format_decimals(price))
            item.set_descuento(invoice_line.discount)
            item.set_total(invoice_line.price_total)

            item_taxes = invoice_line.tax_ids
            item_tax = InfileFel.impuesto()

            tax_amount = invoice_line.price_total - invoice_line.price_subtotal

            item_tax.set_monto_impuesto(self.__format_decimals(tax_amount))
            item_tax.set_monto_gravable(invoice_line.price_subtotal)
            item_tax.set_codigo_unidad_gravable(self.__TAXABLE_UNIT_CODE)
            item_tax.set_nombre_corto(item_taxes.electronic_tax_document_tax_type)

            item.set_impuesto(item_tax)

            items.append(item)

        return items

    def __build_tax_totals(self, electronic_tax_document):
        tax_totals = InfileFel.total_impuesto()
        tax_totals.set_nombre_corto(self.__TAX_NAME)
        tax_totals.set_total_monto_impuesto(self.__format_decimals(electronic_tax_document.amount_tax))

        return tax_totals

    def __build_totals(self, electronic_tax_document, tax_totals):
        total = InfileFel.totales()
        total.set_gran_total(electronic_tax_document.amount_total)
        total.set_total_impuestos(tax_totals)

        return total

    def __build_electronic_tax_document(self, electronic_tax_document, sender, receiver, items, totals):
        electronic_tax_document_configuration = electronic_tax_document.company.electronic_tax_document_configuration_ids[0]

        infile_electronic_tax_document = InfileFel.fel_dte(electronic_tax_document.company.vat, electronic_tax_document_configuration.username,
                                                           electronic_tax_document_configuration.alias, electronic_tax_document_configuration.signature_key, electronic_tax_document_configuration.certification_key)

        electronic_tax_document_invoice_date = self.__convert_date_to_electronic_tax_document_date(electronic_tax_document.invoice_date, True)

        currency = electronic_tax_document.currency
        currency = "GTQ" if currency == "QTQ" else currency

        infile_electronic_tax_document.set_datos_generales(currency, electronic_tax_document_invoice_date, electronic_tax_document.invoice_type.code)

        infile_electronic_tax_document.set_datos_emisor(sender)
        infile_electronic_tax_document.set_datos_receptor(receiver)
        infile_electronic_tax_document.agregar_totales(totals)

        # ------------------
        # Add items
        # ------------------
        [infile_electronic_tax_document.agregar_item(item) for item in items]

        # ---------------------
        # Add invoice phrases
        # ---------------------
        for electronic_tax_document_phrase_configuration in electronic_tax_document_configuration.electronic_tax_document_phrase_configuration_ids:
            phrase_type = electronic_tax_document_phrase_configuration.phrase_type_id[0]
            phrase_subtype = electronic_tax_document_phrase_configuration.phrase_subtype_id[0]
            infile_electronic_tax_document.frase_fel.set_frase(phrase_subtype.code, phrase_type.code)

        # ------------------------------
        # Add invoice complements
        # ------------------------------
        invoice_complement = self.__get_invoice_complement(electronic_tax_document)
        if invoice_complement:
            infile_electronic_tax_document.agregar_complemento(invoice_complement)

        return infile_electronic_tax_document

    def __get_invoice_complement(self, electronic_tax_document):
        if electronic_tax_document.invoice_type.code == "FCAM":
            return self.__get_exchange_invoice_complement(electronic_tax_document)

        if electronic_tax_document.invoice_type.code == "NCRE":
            return self.__get_credit_note_invoice_complement(electronic_tax_document)

        return None

    def __get_exchange_invoice_complement(self, electronic_tax_document):
        exchange_invoice_complement = InfileFel.complemento_cambiaria()
        exchange_invoice_complement.agregar(self.__DEFAULT_PAYMENT_NUMBER,
                                            self.__convert_date_to_electronic_tax_document_date(electronic_tax_document.invoice_date_due), electronic_tax_document.amount_total)

        return exchange_invoice_complement

    def __get_credit_note_invoice_complement(self, electronic_tax_document):
        credit_note_invoice_complement = InfileFel.complemento_notas()
        credit_note_invoice_complement.agregar(self.__EMPTY,
                                               electronic_tax_document.reason,
                                               self.__convert_date_to_electronic_tax_document_date(electronic_tax_document.origin_invoice_date),
                                               electronic_tax_document.origin_invoice.etd_certification_number,
                                               electronic_tax_document.origin_invoice.etd_certification_serie,
                                               electronic_tax_document.origin_invoice.etd_certification_uuid)

        return credit_note_invoice_complement

    def __convert_date_to_electronic_tax_document_date(self, date, is_timezoned=False):
        guatemala_timezone = pytz.timezone(self.__GUATEMALA_TIMEZONE)
        current_time = datetime.datetime.now(guatemala_timezone)
        hour = current_time.strftime("%H")
        minutes = current_time.strftime("%M")
        seconds = current_time.strftime("%S")

        datetime_invoice = date.replace(hour=int(hour), minute=int(minutes), second=int(seconds))

        if not is_timezoned:
            return datetime_invoice.strftime(self.__FEL_INVOICE_DATE_PATTERN)

        datetime_invoice = datetime_invoice.strftime(self.__FEL_INVOICE_DATETIME_PATTERN)

        return "{0}-{1}".format(datetime_invoice, self.__GUATEMALA_UTC_TIMEZONE_OFFSET)

    def __format_decimals(self, decimal):
        return "{0:.5f}".format(decimal)
