from sensai.apps.summary.make_company_data import MakeCompanyData
from sensai.apps.base.models import Process
import logging


LOGGER = logging.getLogger("__init__")


class PreProcess:

    def pre_run_process(self, process_name, cases, company):
        for case in cases:
            verification = getattr(self, case)
            verification(process_name, company)

    def verify_orders_collection_exists(self, process_name, company):
        collections = MakeCompanyData(company).verify_collection_exists(
            db_reference=f"{company.database}_orders", db=company.database)

        if not f"{company.collection}_orders" in collections:
            failed_cause = f"collection orders don't exists for the company {company.id}"
            self.registry_failed_process(process_name, company, failed_cause)
            raise Exception(failed_cause)

        return collections

    def registry_failed_process(self, process_name, company, failed_cause):
        process = Process()
        process.start_process(process_name, company=company)
        process.end_process_unsuccessfully(
            error=failed_cause)
        LOGGER.info({"preprocess_fail_log":failed_cause})
