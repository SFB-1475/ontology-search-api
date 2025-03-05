from threading import Thread
from flask_app import run_flask_app
#from app_b import main as main_b
import numpy as np

from wordnet_collector import Wordnet_collector
from request_module import Request_module

wordnet = Wordnet_collector()
wordnet.collect_queries()
request_mo = Request_module()
request_mo.queries = wordnet.queries
print(len(request_mo.queries))
#print(request_mo.queries)
request_mo.send_quries()
print(np.mean(request_mo.values))
#thread_b = Thread(target=main_b)

