import os
from dotenv import load_dotenv
load_dotenv()
def get_settings():
    return {'api_keys':[x.strip() for x in os.getenv('API_KEYS','local-dev-key').split(',') if x.strip()],
            'allowed_origins':['http://localhost:3000','http://localhost:5500'],'max_message_length':2000}
