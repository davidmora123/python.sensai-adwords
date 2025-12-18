from sensai.apps.base.models import Company
from typing import List


class CompanyRepository:
    @staticmethod
    def get_by_id(id: int) -> Company:
        return Company.objects.filter(id=id).first()

    @staticmethod
    def get_with_db_excluded() -> List[Company]:
        return Company.objects.exclude(credentials="").exclude(database=None)

    @staticmethod
    def get_with_company_status_cancelled_excluded() -> List[Company]:
        return (
            Company.objects.exclude(credentials="")
            .exclude(database=None)
            .exclude(status="cancelled")
        )
    
    @staticmethod
    def get_shopify_companies() -> List[Company]:
        return Company.objects.filter(platform="shopify")
