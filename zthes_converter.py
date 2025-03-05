from lxml import etree 
import pandas as pd
file = "export.xml"
tree = etree.parse(file)
root = tree.getroot()
url_template = "https://w3id.org/MoRe-SFB1475/CT/concepts/"
urls = []
labels = []
broader_urls = []
broader_labels = []
scopeNotes = []
definitions = []

print(root.tag)
for term in root.findall(".//term"):
    id = term.find("./termId").text
    url = f"{url_template}{id}"
    label = term.find("./termName").text
    relation = term.find("./relation")
    scopeNote = term.find("./termNote[@label='scopeNote']")
    definition = term.find("./termNote[@label='definition']")
    broader_label = None
    broader_url = None
    for relation in term.findall("./relation"):
        if relation.find("./relationType").text == "BT":
            broader_url = f"{url_template}{relation.find('./termId').text}" 
            broader_label = relation.find("./termName").text
            break
    urls.append(url)
    labels.append(label)
    broader_urls.append(broader_url)
    broader_labels.append(broader_label)
    scopeNotes.append(scopeNote)
    definitions.append(definition)




dict = {'domains': labels, "broader_url":broader_urls, "skosmos_url":urls, 
        "descriptions":definitions, "variants":scopeNotes, "broader_label":broader_labels} 
df = pd.DataFrame(dict)
df.to_csv("new_semdom.csv", index=False)


        
            
        


    