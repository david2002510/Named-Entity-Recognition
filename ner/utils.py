# utils.py
import re
import json

# ------------------------
# PARSERS
# ------------------------

def parse_classification(field_name: str, values: str):
    field_name = field_name.strip()
    if isinstance(values, str):
        values = [v.strip() for v in values.split(",") if v.strip()]
    elif isinstance(values, list):
        # solo asegurarse de que cada elemento es string y limpio
        values = [str(v).strip() for v in values if str(v).strip()]
    else:
        values = []
    return field_name, values

def _split_outside_brackets(s):
    result = []
    buf = ""
    bracket_level = 0
    for char in s:
        if char == "[":
            bracket_level += 1
        elif char == "]":
            bracket_level -= 1
        if char == "," and bracket_level == 0:
            result.append(buf.strip())
            buf = ""
        else:
            buf += char
    if buf:
        result.append(buf.strip())
    return result

def parse_structure(input_str):
    """
    Convierte un string tipo:
    "product_info,name,price,features,availability[in_stock,pre_order,sold_out]"
    en:
    nombre_estructura, lista_de_campos = ("product_info", [
        ("name", "str", None),
        ("price", "str", None),
        ("features", "list", None),
        ("availability", "str", ["in_stock","pre_order","sold_out"])
    ])
    """
    parts = _split_outside_brackets(input_str)
    if not parts:
        return None, []

    struct_name = parts[0]  # primer elemento = nombre de la estructura
    fields = []

    for field in parts[1:]:
        # Verificar si hay choices entre corchetes
        if "[" in field and field.endswith("]"):
            field_name, choices_str = field.split("[", 1)
            field_name = field_name.strip()
            choices = [c.strip() for c in choices_str[:-1].split(",")]
            dtype = "str"
        else:
            field_name = field
            # Inferir tipo básico: features → list, resto → str
            if "feature" in field_name.lower():
                dtype = "list"
            else:
                dtype = "str"
            choices = None

        fields.append((field_name, dtype, choices))

    return struct_name, fields

def structure_to_gliner_schema(struct_name, fields):
    struct_fields = {}
    for name, dtype, choices in fields:
        if choices:
            struct_fields[name] = {"dtype": dtype, "choices": choices}
        else:
            struct_fields[name] = dtype
    return {struct_name: struct_fields}

# ------------------------
# ESTADO
# ------------------------

def crear_estado():
    return {
        "entities": {},
        "classification": {},
        "relations": {},
        "structure": {}
    }

# ------------------------
# AGREGAR ITEMS
# ------------------------
def agregar_subkey(funcionalidad, subkey, estado_val, fields=None):
    """
    Solo añade la subkey / campo al estado_val para generar el JSON esqueleto.
    Para Structure, fields es una lista de campos que tendrá la estructura.
    """
    funcionalidad = funcionalidad.lower()

    if funcionalidad == "ner":
        if subkey:
            estado_val["entities"][subkey] = fields[0] if fields else f"Extract {subkey}"

    elif funcionalidad == "classification":
        if "classification" not in estado_val:
            estado_val["classification"] = {}
        if subkey not in estado_val["classification"]:
            estado_val["classification"].setdefault(subkey, [])
            if fields:
                estado_val["classification"][subkey] = fields

    elif funcionalidad == "relations":
        if "relations" not in estado_val or not isinstance(estado_val["relations"], list):
            estado_val["relations"] = []
        if subkey not in estado_val["relations"]:
            estado_val["relations"].append(subkey)

    elif funcionalidad == "structure":
        if "structure" not in estado_val:
                estado_val["structure"] = {}
        # Añadir la subkey / nombre de la estructura
        if subkey not in estado_val["structure"]:
            # Creamos un registro con todos los fields
            estructura = {f: "" for f in fields} if fields else {}
            estado_val["structure"][subkey] = [estructura]
        else:
            # Si ya existe, actualizar campos nuevos
            if fields:
                for f in fields:
                    if f not in estado_val["structure"][subkey][0]:
                        estado_val["structure"][subkey][0][f] = ""
    else:
        raise ValueError(f"Funcionalidad desconocida: {funcionalidad}")

    return estado_val
# ------------------------
# FINALIZAR
# ------------------------
def finalizar(funcionalidad, estado_val):
    """
    Genera JSON esqueleto según la funcionalidad y subkeys añadidas.
    """
    funcionalidad = funcionalidad.lower()
    output = {}

    if funcionalidad == "ner":
        output["entities"] = estado_val.get("entities", {})
    elif funcionalidad == "classification":
        output["classification"] = estado_val.get("classification", {})
    elif funcionalidad == "relations":
        output["relation"] = estado_val.get("relations", {})
    elif funcionalidad == "structure":
        output["structure"] = estado_val.get("structure", {}) 
    else:
        raise ValueError(f"Funcionalidad desconocida: {funcionalidad}")

    return json.dumps(output, ensure_ascii=False, indent=4) , estado_val