import gradio as gr
from ner.model import GLINER
from ner.utils import *
import json

def update_fields_visibility(choice):
    if choice.lower() == "structure" or choice.lower() == "classification" or choice.lower() == "ner":
        # Devuelve un componente Textbox nuevo, con visible=True
        return gr.Textbox(
            label="Subcampos o Descripcion",
            placeholder="name, price, features, availability, [positive,negative]",
            visible=True
        )
    else:
        # Devuelve un “vacío” que oculta el Textbox
        return gr.Textbox(visible=False)


def procesar_texto(text_input, funcionalidad, labels_json) -> str:
    """
    Construye el esquema GLiNER2 a partir del JSON esqueleto y procesa el texto.
    labels_json: JSON generado con subkeys, por ejemplo desde finalizar().
    """
    # Cargar esquema desde JSON
    try:
        schema_dict = json.loads(labels_json)
    except Exception as e:
        return f"Error al cargar JSON: {str(e)}"

    schema = extractor.create_schema()
    funcionalidad = funcionalidad.strip().lower()

    if funcionalidad == "ner":
        for key in schema_dict.get("entities", {}):
            schema = schema.entities({key: f"Extract {key}"})

    elif funcionalidad == "classification":
        for field_name, values_str in schema_dict.get("classification", []).items():
            field, choices = parse_classification(field_name, values_str)
            schema = schema.classification(field, choices)

    elif funcionalidad == "relations":
        for key in schema_dict.get("relations", {}):
            schema = schema.relations([key])

    elif funcionalidad == "structure":
        for struct_name, records in schema_dict.get("structure", {}).items():
                if not records:
                    continue
                record_str = ",".join(records[0].keys())  # "name,price,features"
                struct_name_parsed, fields = parse_structure(f"{struct_name},{record_str}")
                struct = schema.structure(struct_name_parsed)
                # Añadir campos usando el parser
                for field_name, dtype, choices in fields:
                    struct = struct.field(field_name, dtype=dtype, choices=choices)

    else:
        return "Funcionalidad no soportada."

    # Ejecutar extracción
    results = extractor.extract(text_input, schema)
    return str(results)
    

with gr.Blocks() as interface:
    gr.Markdown("## GLiNER2 Multi-Task Extraction")


    funcionalidad = gr.Dropdown(
        label="Funcionalidad",
        choices=["NER", "Relations", "Classification", "Structure"],
        value="NER"
    )

    with gr.Row():
        input_text = gr.Textbox(
            label="Texto Input",
            lines=24,
            max_lines=50,
            placeholder="Introduce aquí el texto…"
        )

        with gr.Column():

            labels_input = gr.Textbox(
                label="JSON de Esqueleto",
                lines=15,
                interactive=False,  # solo mostrar el JSON generado
                placeholder="El JSON esqueleto aparecerá aquí"
            )

            btn_add = gr.Button("Agregar Campo")
            btn_fin = gr.Button("Generar JSON")
            btn_clear = gr.Button("Limpiar JSON")


    with gr.Row():

        estado = gr.State(crear_estado())

        subkey_input = gr.Textbox(
            label="Campo",
            placeholder="Ej: person, sentiment, works_for, product_info"
        )
        # Esta definición se reemplaza dinámicamente
        fields_input = gr.Textbox(
            label="Sub-CamposCampos",
            placeholder="name, price, features, availability",
            visible=True
        )

        # Cuando cambia el dropdown, se actualiza la definición de fields_input
        funcionalidad.change(
            fn=update_fields_visibility,
            inputs=[funcionalidad],
            outputs=[fields_input]
        )

        # --- Agregar subkey ---
        def add_subkey_gui(subkey_val, fields_val, funcionalidad_val,estado):
            fields = [f.strip() for f in fields_val.split(",")] if fields_val else None
            estado = agregar_subkey(funcionalidad_val, subkey_val.strip(), estado, fields)
            return "", "",estado  # limpiar inputs

        btn_add.click(
            add_subkey_gui,
            inputs=[subkey_input, fields_input, funcionalidad,estado],
            outputs=[subkey_input, fields_input,estado]
        )

        # --- Generar JSON esqueleto ---
        def generate_json_gui(funcionalidad_val,estado):
            return finalizar(funcionalidad_val, estado)

        btn_fin.click(
            generate_json_gui,
            inputs=[funcionalidad,estado],
            outputs=[labels_input,estado]
        )

        #--- Limpiar el JSON---
        def clear_json_gui(estado):
            estado = crear_estado()
            return estado

        # Botón para limpiar
        btn_clear.click(
            fn=clear_json_gui,
            inputs=[estado],
            outputs=[estado]  # actualizar gr.State
        )
    # ------------------------
    # Botón de procesamiento final
    # ------------------------
    boton = gr.Button("Procesar")

    output_text = gr.Textbox(
        label="Resultado",
        lines=20
    )

    boton.click(
        fn=procesar_texto,
        inputs=[input_text, funcionalidad, labels_input],
        outputs=output_text
    )


# Lanzar la app
if __name__ == '__main__':
    model = GLINER(model_str = "fastino/gliner2-base-v1",model_path = "ner/models/gliner2-base-v1")
    extractor = model.load()
    interface.launch()