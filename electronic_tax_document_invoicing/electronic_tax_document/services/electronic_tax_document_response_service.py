import abc


class ElectronicTaxDocumentResponseService(metaclass=abc.ABCMeta):

    @abc.abstractmethod
    def on_ok(self, invoice_id, electronic_tax_document_response):
        pass

    @abc.abstractmethod
    def on_error(self, orm_context_model, electronic_tax_document_response):
        pass
