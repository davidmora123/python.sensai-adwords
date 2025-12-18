from sensai.apps.base.models import Process
import logging

LOGGER = logging.getLogger('sensai')


class UtilsDecorator:

    @classmethod
    def open_close_process_for_endpoint(cls, decorated):
        """
        This is applicable only for triggering processes through endpoint calls.
        """
        def process_wrapper(*args):
            company = args[1]
            process_name = decorated.__name__
            process = Process()
            process.start_process(name=process_name, company=company)
            try:
                decorated(*args)
                process.end_process_successfully()
                LOGGER.info(f"Process {process_name} ends with success for the company {company.collection}")
            except Exception as error:
                LOGGER.error('Process %s  failed for company %s, error: %s',
                             process_name, company.collection, error, exc_info=True)
                process.end_process_unsuccessfully()
        return process_wrapper
