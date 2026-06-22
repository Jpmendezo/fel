

class ElectronicTaxDocument:

    def __init__(self):
        self.company = None
        self.partner = None
        self.invoice_id = None
        self.invoice_type = None
        self.invoice_lines = None
        self.amount_tax = None
        self.amount_total = None
        self.currency = None
        self.invoice_date = None
        self.invoice_invoice_date_due = None
        self.is_cancellation = False
        self.is_reversal = False
        self.origin_invoice = None
        self.origin_invoice_date = None
        self.reason = None

class ElectronicTaxDocumentBuilder:

    def __init__(self):
        self.electronic_tax_document = ElectronicTaxDocument()

    
    def company(self, company):
        self.electronic_tax_document.company = company

        return self

    def partner(self, partner):
        self.electronic_tax_document.partner = partner

        return self

    def invoice_id(self, invoice_id):
        self.electronic_tax_document.invoice_id = invoice_id

        return self

    def invoice_type(self, invoice_type):
        self.electronic_tax_document.invoice_type = invoice_type

        return self

    def invoice_lines(self, invoice_lines):
        self.electronic_tax_document.invoice_lines = invoice_lines

        return self

    def amount_tax(self, amount_tax):
        self.electronic_tax_document.amount_tax = amount_tax

        return self

    def amount_total(self, amount_total):
        self.electronic_tax_document.amount_total = amount_total

        return self

    def currency(self, currency):
        self.electronic_tax_document.currency = currency

        return self

    def invoice_date(self, invoice_date):
        self.electronic_tax_document.invoice_date = invoice_date

        return self

    def invoice_date_due(self, invoice_date_due):
        self.electronic_tax_document.invoice_invoice_date_due = invoice_date_due

        return self

    def is_cancellation(self, is_cancellation):
        self.electronic_tax_document.is_cancellation = is_cancellation

        return self

    def is_reversal(self, is_reversal):
        self.electronic_tax_document.is_reversal = is_reversal

        return self

    def origin_invoice(self, origin_invoice):
        self.electronic_tax_document.origin_invoice = origin_invoice

        return self

    def origin_invoice_date(self, origin_invoice_date):
        self.electronic_tax_document.origin_invoice_date = origin_invoice_date

        return self

    def reason(self, reason):
        self.electronic_tax_document.reason = reason

        return self

    def build(self):
        return self.electronic_tax_document
