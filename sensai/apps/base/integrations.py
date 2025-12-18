"""
    Module for integration related tasks
"""

import logging
import datetime
import dateutil.parser
import pymongo
from pymongo import MongoClient
from django.conf import settings
from sensai.apps.base.models import Process

HOST = settings.MONGO_DB['HOST']
PORT = settings.MONGO_DB['PORT']
USER = settings.MONGO_DB['USER']
PASSWORD = settings.MONGO_DB['PASS']

LOGGER = logging.getLogger('sensai')

class Data():
    """
    Class for handling integration data retrieval
    """

    def __init__(self, company=None, user_id=0):
        """
            :param user:User
        """
        self.company = company
        self.collection = company.collection
        self.user_id = user_id
        self.database = None
        self.retrieve_process_name = None
        self.process = None
        self.collection_suffixes = ['_orders', '_products', '_summary']

    def update_data(self):
        """
            Check if user already has a process running, if true it returns
        """
        if self.has_retrieve_process():
            last_process = self.get_last_retrieve_process()
            if last_process.status.status == 'in_process':
                return

    def mongo_insert(self, data, collection_name):
        """
            Insert data in mongo db
        """
        mongo_client = MongoClient('mongodb://%s:%s@%s:%s' % (USER, PASSWORD, HOST, PORT))
        database = mongo_client[self.database]
        mongo_collection = database[collection_name]
        mongo_collection.insert(data)

        mongo_client.close()

    def mongo_remove_collection(self, collection_name):
        """
            Removes collection in mongo db
        """
        mongo_client = MongoClient('mongodb://%s:%s@%s:%s' % (USER, PASSWORD, HOST, PORT))
        database = mongo_client[self.database]
        database.drop_collection(collection_name)

        mongo_client.close()

    def remove_mongo_data(self):
        """ Remove collections based on collection suffixes """
        for suffix in self.collection_suffixes:
            self.mongo_remove_collection(self.collection+suffix)

    def mongo_rollback(self):
        """
            Removes collection in mongo db
        """
        LOGGER.error("Rollback skipped for company id: %i, database: %s",
                     self.company.id,
                     self.database)
        # self.remove_mongo_data()

    def get_last_date(self, option, date_field='created_at'):
        """
            Looks for the last order date
        """
        mongo_client = MongoClient('mongodb://%s:%s@%s:%s' % (USER, PASSWORD, HOST, PORT))
        database = mongo_client[self.database]
        mongo_collection = database[self.collection+'_'+option]
        data = mongo_collection.find({}).sort([(date_field, pymongo.DESCENDING)]).limit(1)

        if data.count() > 0:
            date = dateutil.parser.parse(data[0][date_field])
            # We add one second to prevent pulling repeated orders
            new_date = date + datetime.timedelta(seconds=1)
            return new_date.isoformat()
        return None

    def get_last_id(self, option, id_field='id'):
        """
            Looks for the latest id
        """
        mongo_client = MongoClient('mongodb://%s:%s@%s:%s' % (USER, PASSWORD, HOST, PORT))
        database = mongo_client[self.database]
        mongo_collection = database[self.collection+'_'+option]
        data = mongo_collection.find({}).sort([(id_field, pymongo.DESCENDING)]).limit(1)

        return data[0][id_field]

    def has_retrieve_process(self):
        """
            Check if there's another retrieve process
        """
        return Process.objects.filter(name=self.retrieve_process_name,
                                      company_id=self.company.id).exists()

    def get_last_retrieve_process(self):
        """
            Check if last calculation has retrieve process
        """
        last_process = Process.objects.filter(
            name=self.retrieve_process_name, company_id=self.company.id).latest('updated_at')
        return last_process

    def start_process(self, process_name=None):
        """
            Register clv_calculation process
        """
        process = Process()
        if process_name is None:
            process_name = self.retrieve_process_name
        process.start_process(process_name,
                              company=self.company,
                              user_id=self.user_id)
        self.process = process
        return process.id

