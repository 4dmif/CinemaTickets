import csv
import json
import xml.etree.ElementTree as ET

import yaml

from .connection import ROOT


def flatten(record, prefix=""):
    fields = {}
    for name, value in record.items():
        key = prefix + name
        if isinstance(value, dict):
            fields.update(flatten(value, key + "_"))
        else:
            fields[key] = value
    return fields


def xml_fields(parent, record):
    for name, value in record.items():
        node = ET.SubElement(parent, name)
        if isinstance(value, dict):
            xml_fields(node, value)
        else:
            node.text = str(value)


def export_tickets(repo, folder=ROOT / "out"):
    records = []
    for row in repo.ticket_rows():
        records.append(dict(id=row["id"], seat=row["seat"], paid=row["paid"],
                            returned=row["returned"], buyer=row["login"],
                            show=dict(id=row["show_id"], starts=row["starts"],
                                      movie=row["title"], hall=row["hall"])))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "data.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    (folder / "data.yaml").write_text(yaml.safe_dump(records, allow_unicode=True, sort_keys=False), encoding="utf-8")
    rows = [flatten(record) for record in records]
    headers = list(rows[0]) if rows else "id seat paid returned buyer show_id show_starts show_movie show_hall".split()
    with (folder / "data.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    root = ET.Element("tickets")
    for record in records:
        xml_fields(ET.SubElement(root, "ticket"), record)
    ET.indent(root)
    ET.ElementTree(root).write(folder / "data.xml", encoding="utf-8", xml_declaration=True)
    return folder
