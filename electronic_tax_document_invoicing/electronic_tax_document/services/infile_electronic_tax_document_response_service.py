from . import ElectronicTaxDocumentResponseService


class InfileElectronicTaxDocumentResponseService(ElectronicTaxDocumentResponseService):

    def __init__(self):
        self.__INVOICE_URL = "https://report.feel.com.gt/ingfacereport/ingfacereport_documento?uuid="

    def on_ok(self, electronic_tax_document, electronic_tax_document_response):
        return {
            "certification_uuid": electronic_tax_document_response["uuid"],
            "certification_datetime": electronic_tax_document_response["fecha"],
            "certification_serie": electronic_tax_document_response["serie"],
            "certification_number": str(electronic_tax_document_response["numero"]),
            "certification_invoice_url": "{0}{1}".format(self.__INVOICE_URL, electronic_tax_document_response["uuid"]),
            "electronic_tax_document_phrases": self.__get_electronic_tax_document_configured_phrases(electronic_tax_document)
        }

    def on_error(self, orm_context_model, electronic_tax_document_response):
        new_cursor = orm_context_model.pool.cursor()
        new_cursor._cnx.autocommit = True

        orm_context_model = orm_context_model.with_env(orm_context_model.env(cr=new_cursor))

        error_description = electronic_tax_document_response["descripcion"]

        electronic_tax_document_infile_error_response = orm_context_model.sudo().env["electronic_tax_document.infile_error_response"].create({
            "description": error_description
        })

        error = {
            "description": error_description,
            "details": []
        }

        if "descripcion_errores" in electronic_tax_document_response:

            error_details = []

            for error_detail in electronic_tax_document_response["descripcion_errores"]:
                detailed_message = error_detail["mensaje_error"]
                error_details.append(detailed_message[(detailed_message.rindex("|") + 1):-1])

                electronic_tax_document_infile_error_detail_response = orm_context_model.sudo().env["electronic_tax_document.infile_error_detail_response"].create({
                    "electronic_tax_document_infile_error_response_id": electronic_tax_document_infile_error_response.id,
                    "source": error_detail["fuente"],
                    "message": detailed_message,
                    "category": error_detail["categoria"],
                    "numeral": error_detail["numeral"],
                    "valiation": error_detail["validacion"]
                })

            error["details"] = error_details

        new_cursor.close()

        return error

    def __get_electronic_tax_document_configured_phrases(self, electronic_tax_document):
        if not electronic_tax_document.is_reversal:
            electronic_tax_document_configuration = electronic_tax_document.company.electronic_tax_document_configuration_ids[0]

            phrases_configured = []
            
            for electronic_tax_document_phrase_configuration in electronic_tax_document_configuration.electronic_tax_document_phrase_configuration_ids:
                phrase_subtype = electronic_tax_document_phrase_configuration.phrase_subtype_id[0]
                phrases_configured.append(phrase_subtype.legend_on_invoice)

            return '||'.join(phrases_configured)

        return None
