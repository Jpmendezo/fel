import abc


class ElectronicTaxDocumentRequestService(metaclass=abc.ABCMeta):

    @abc.abstractmethod
    def certificate(self, orm_context_model, electronic_tax_document):
        pass
