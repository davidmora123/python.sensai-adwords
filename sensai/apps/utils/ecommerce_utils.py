from .mongo_utils import MakeConsultSM

def check_has_enhanced_ecommerce(company):

    connection = MakeConsultSM(company)

    filter_sm = {'dimension': 'has_enhanced'}

    project = {'dimension_value': 1}

    response = connection.find(filter_sm,
                               project,
                               db_reference='company_data',
                               output_format='cursor')

    try:
        response_ = next(response)['dimension_value']
    
    except StopIteration:

        response_ = False
        
    return response_