import pandas as pd
from rdflib import Graph, Namespace, RDF, Literal, XSD
from rdflib.namespace import RDFS

INPUT_FILE = "../data/sampled_flows.csv"
OUTPUT_FILE = "../ontology/ontology.ttl"


# RDF NAMESPACE
NTW = Namespace("http://example.org/network-ontology#")


g = Graph()
g.bind("ntw", NTW)
g.bind("rdfs", RDFS)

# SINIF TANIMLARI
classes = [
    "Flow", "FlowStatistics", "Service",
    "Category", "Protocol", "TcpFlag"
]

for cls in classes:
    g.add((NTW[cls], RDF.type, RDFS.Class))

# PROPERTY TANIMLARI
object_properties = [
    "hasStatistics", "hasService",
    "usesProtocol", "hasTcpFlag",
    "belongsToCategory"
]

datatype_properties = [
    "bytes", "bytesRev",
    "packets", "packetsRev",
    "duration",
    "serviceName",
    "categoryName",
    "protocolName",
    "flagName"
]

for prop in object_properties:
    g.add((NTW[prop], RDF.type, RDF.Property))

for prop in datatype_properties:
    g.add((NTW[prop], RDF.type, RDF.Property))


# DOMAIN ve RANGE TANIMLARI

# Object Properties
g.add((NTW.hasStatistics, RDFS.domain, NTW.Flow))
g.add((NTW.hasStatistics, RDFS.range, NTW.FlowStatistics))

g.add((NTW.hasService, RDFS.domain, NTW.Flow))
g.add((NTW.hasService, RDFS.range, NTW.Service))

g.add((NTW.usesProtocol, RDFS.domain, NTW.Flow))
g.add((NTW.usesProtocol, RDFS.range, NTW.Protocol))

g.add((NTW.hasTcpFlag, RDFS.domain, NTW.Flow))
g.add((NTW.hasTcpFlag, RDFS.range, NTW.TcpFlag))

g.add((NTW.belongsToCategory, RDFS.domain, NTW.Service))
g.add((NTW.belongsToCategory, RDFS.range, NTW.Category))

# Data Properties
g.add((NTW.bytes, RDFS.domain, NTW.FlowStatistics))
g.add((NTW.bytes, RDFS.range, XSD.integer))

g.add((NTW.bytesRev, RDFS.domain, NTW.FlowStatistics))
g.add((NTW.bytesRev, RDFS.range, XSD.integer))

g.add((NTW.packets, RDFS.domain, NTW.FlowStatistics))
g.add((NTW.packets, RDFS.range, XSD.integer))

g.add((NTW.packetsRev, RDFS.domain, NTW.FlowStatistics))
g.add((NTW.packetsRev, RDFS.range, XSD.integer))

g.add((NTW.duration, RDFS.domain, NTW.FlowStatistics))
g.add((NTW.duration, RDFS.range, XSD.float))

g.add((NTW.serviceName, RDFS.domain, NTW.Service))
g.add((NTW.serviceName, RDFS.range, XSD.string))

g.add((NTW.categoryName, RDFS.domain, NTW.Category))
g.add((NTW.categoryName, RDFS.range, XSD.string))

g.add((NTW.protocolName, RDFS.domain, NTW.Protocol))
g.add((NTW.protocolName, RDFS.range, XSD.string))

g.add((NTW.flagName, RDFS.domain, NTW.TcpFlag))
g.add((NTW.flagName, RDFS.range, XSD.string))

# SABİT PROTOCOL BİREYİ

protocol_tcp = NTW["Protocol_TCP"]
g.add((protocol_tcp, RDF.type, NTW.Protocol))
g.add((protocol_tcp, NTW.protocolName, Literal("TCP")))


df = pd.read_csv(INPUT_FILE)

services = {}
categories = {}
flags = {}

print("Ontolojiye dönüştürme başlıyor...")

for _, row in df.iterrows():
    flow_id = str(row["ID"])

    # Flow
    flow = NTW[f"Flow_{flow_id}"]
    g.add((flow, RDF.type, NTW.Flow))

    # FlowStatistics
    stats = NTW[f"FlowStatistics_{flow_id}"]
    g.add((stats, RDF.type, NTW.FlowStatistics))

    g.add((stats, NTW.bytes, Literal(int(row["BYTES"]), datatype=XSD.integer)))
    g.add((stats, NTW.bytesRev, Literal(int(row["BYTES_REV"]), datatype=XSD.integer)))
    g.add((stats, NTW.packets, Literal(int(row["PACKETS"]), datatype=XSD.integer)))
    g.add((stats, NTW.packetsRev, Literal(int(row["PACKETS_REV"]), datatype=XSD.integer)))
    g.add((stats, NTW.duration, Literal(float(row["DURATION"]), datatype=XSD.float)))

    g.add((flow, NTW.hasStatistics, stats))

    # Service
    service_name = row["APP"].strip().replace(" ", "_")
    if service_name not in services:
        service = NTW[f"Service_{service_name}"]
        g.add((service, RDF.type, NTW.Service))
        g.add((service, NTW.serviceName, Literal(row["APP"])))
        services[service_name] = service
    else:
        service = services[service_name]

    g.add((flow, NTW.hasService, service))

    # Category
    category_name = row["CATEGORY"].strip().replace(" ", "_")
    if category_name not in categories:
        category = NTW[f"Category_{category_name}"]
        g.add((category, RDF.type, NTW.Category))
        g.add((category, NTW.categoryName, Literal(row["CATEGORY"])))
        categories[category_name] = category
    else:
        category = categories[category_name]

    g.add((service, NTW.belongsToCategory, category))

    # Protocol
    g.add((flow, NTW.usesProtocol, protocol_tcp))

    # TCP Flags
    for flag in ["ACK", "SYN", "FIN", "RST", "PSH", "URG", "ECE", "CWR"]:
        col = f"FLAG_{flag}"
        if col in df.columns and int(row[col]) == 1:
            if flag not in flags:
                flag_ind = NTW[f"TcpFlag_{flag}"]
                g.add((flag_ind, RDF.type, NTW.TcpFlag))
                g.add((flag_ind, NTW.flagName, Literal(flag)))
                flags[flag] = flag_ind
            else:
                flag_ind = flags[flag]

            g.add((flow, NTW.hasTcpFlag, flag_ind))

print("RDF oluşturuluyor")

g.serialize(destination=OUTPUT_FILE, format="turtle")

print("Bitti.")
print("Çıktı:", OUTPUT_FILE)
