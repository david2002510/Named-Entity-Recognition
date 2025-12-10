def parse_classification(input_str):
    """
    Convierte un string tipo:
    "category, [technology, business, finance, healthcare]"
    en:
    ("category", ["technology", "business", "finance", "healthcare"])
    """
    if "," not in input_str:
        return None, None

    name_part, list_part = input_str.split(",", 1)
    name = name_part.strip()

    # Limpiar los corchetes y separar por comas
    list_part = list_part.strip()
    if list_part.startswith("[") and list_part.endswith("]"):
        list_part = list_part[1:-1]  # quitar corchetes
        choices = [x.strip() for x in list_part.split(",")]
    else:
        choices = [x.strip() for x in list_part.split(",")]

    return name, choices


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


    
