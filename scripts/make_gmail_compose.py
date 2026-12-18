import sys
import urllib.parse

SUBJECT = "Open dataset suggestion for your data guides (US furniture dimensions, CC BY 4.0)"

BODY = """Hello,

I maintain ReeWii Open Data, a small CC BY 4.0 dataset of U.S. furniture dimensions and room clearances (24 CSV tables, 275 rows). It covers mattress and bed sizes, dining and desk ergonomics, kitchen island aisle widths, sofa and rug sizing, and doorway clearances.

DOI: 10.5281/zenodo.25290889
Landing page: https://reewii.com/pages/open-data

If your open data, consumer economics, or interior design guides include freely reusable reference datasets, I would be grateful if you would consider adding it. I can send a short annotation or a ready-to-paste description if that helps.

Thank you for your time.

Best regards,
ReeWii Open Data
TREELEN INTERNATIONAL LIMITED
https://reewii.com
"""

for to in sys.argv[1:]:
    url = "https://mail.google.com/mail/u/0/?view=cm&fs=1&to={}&su={}&body={}".format(
        urllib.parse.quote(to, safe=""),
        urllib.parse.quote(SUBJECT, safe=""),
        urllib.parse.quote(BODY, safe=""),
    )
    print(to)
    print(url)
    print()
