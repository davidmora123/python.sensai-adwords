from sensai.apps.base.models import Company, Process


class ProcessRepository:
    @staticmethod
    def process_with_unfinish_status(company_id: int, name: str) -> bool:
        return bool(Process.objects.filter(status_id__in=[1, 2], company_id=company_id, name=name))
