import requests
import xml.etree.ElementTree as ET
import urllib3

# Disable SSL warnings (since verify=False is used)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Define variables
auth_url = "https://ubuntu-atscale.atscaledomain.com:10500/default/auth"
ssas_url = "https://ubuntu-atscale.atscaledomain.com:10502/xmla/default"
username = "admin"
password = "password"  # Replace with actual password

# Step 1: Get JWT Token
auth_response = requests.get(auth_url, auth=(username, password), verify=False)
print("Retrieved JWT Token:", auth_response)

# Validate authentication response
if auth_response.status_code != 200:
    print(f"Authentication failed! Status Code: {auth_response.status_code}")
    print("Response:", auth_response.text)
    exit()

# Extract JWT Token
jwt_token = auth_response.text.strip()
print("Retrieved JWT Token:", jwt_token)

# Step 2: Define XML Payload for Query
xml_payload = """<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
    <soap:Body>
        <Execute xmlns="urn:schemas-microsoft-com:xml-analysis">
            <Command>
                <Statement>SELECT [CATALOG_NAME], [CATALOG_GUID], [ROLES], [DESCRIPTION], [DATE_MODIFIED],
                [COMPATIBILITY_LEVEL], [TYPE], [VERSION], [DATABASE_ID], [DATE_QUERIED], [CURRENTLY_USED] 
                FROM $system.DBSCHEMA_CATALOGS</Statement>
            </Command>
            <Properties>
                <PropertyList>
                    <Catalog>Sales Insights - Postgres</Catalog>
                </PropertyList>
            </Properties>
        </Execute>
    </soap:Body>
</soap:Envelope>"""

# Step 3: Send the XMLA request with the retrieved JWT
headers = {
    "Authorization": f"Bearer {jwt_token}",
    "Content-Type": "application/xml"
}

response = requests.post(ssas_url, headers=headers, data=xml_payload, verify=False)

# Step 4: Debugging output
print("Response Status Code:", response.status_code)
print("Response Content:", response.text)

# Ensure response is not empty before parsing
if response.status_code == 200 and response.text.strip():
    try:
        root = ET.fromstring(response.content)

        # Extract rows dynamically
        namespace = "{urn:schemas-microsoft-com:xml-analysis:rowset}"
        rows = root.findall(f".//{namespace}row")

        # Dynamically extract column names and values
        if rows:
            print("\nExtracted Data:")
            for row in rows:
                row_data = {}
                for column in row:
                    col_name = column.tag.split("}")[-1]  # Extract field name
                    row_data[col_name] = column.text if column.text is not None else "NULL"

                print(row_data)  # Print each row as a dictionary
        else:
            print("No rows found in the response.")
    
    except ET.ParseError:
        print("Error: Unable to parse XML response.")
else:
    print("Error: Response is empty or unsuccessful.")
