from dataclasses import dataclass

from .mongo_utils import MakeConsultSM

from .constants import DATABASE_PROPERTIES


@dataclass
class Data(MakeConsultSM):
    """
    db_reference : database name to reference some database (tracker/ shopify/ analytics)
    """

    db_reference: str

    @staticmethod
    def update_project(stage, add_fields):
        if '$project' in stage.keys():
            stage['$project'] = {**stage['$project'], **add_fields}
        return stage

    def db_propierties(self):
        """
        properties to obtain data 
        """
        db_properties = filter(
            lambda db: db['reference'] == self.db_reference, DATABASE_PROPERTIES)

        db_properties = next(db_properties)

        return db_properties

    def data(self, pipeline=None):
        """
        """
        db_propierties = self.db_propierties()

        data = self.aggregate(pipeline,
                              db_reference=db_propierties['db_reference'])
        return data
