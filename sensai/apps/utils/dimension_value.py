"""Classes necessary to make db consults.

Conexion to db.
"""
from sensai.apps.utils.utils import MongoConnectionSM


class DimensionValue():
    """Class to obtain dimension values.

    Get all dimension values for a given collection.
    """

    def __init__(self, collection):
        """Initialize class.

        Initialize class by collection.

        Arguments:
            collection {string} -- Collection from which to obtain
            all dimension values.
        """
        self.__collection = collection

    def get_dimension_values(self, dimension):
        """Get all dimension values.

        Gets all distinct dimension values for a given collection
        according to channel, source or device.

        Arguments:
            dimension {string} -- Dimension in db from which to obatained
            all its different dimension values.

        Returns:
            [list] -- List with all different dimension values.
        """
        d_values = list(
            MongoConnectionSM(db='').conn.company_data[self.__collection].find(
                {'dimension': dimension},
                {'dimension_value': 1, '_id': 0}))[0]['dimension_value']
        return d_values
