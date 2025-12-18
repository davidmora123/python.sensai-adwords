class CompanyDataError(Exception):
    def __init__(self):
        Exception.__init__(self,"""No data found in company data""") 