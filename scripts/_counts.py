# -*- utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
d = gql("""query { productsCount { count } collectionsCount { count } }""", {})
print(d)
