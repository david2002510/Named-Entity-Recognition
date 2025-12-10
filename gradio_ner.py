import gradio as gr
from ner.model import GLINER
from ner.utils import *



def procesar_texto(text_input, funcionalidad, labels_input) -> str:
    schema = extractor.create_schema()

    funcionalidad = funcionalidad.strip().lower()

    labels_input = labels_input.lower()

    if funcionalidad == "ner":
        labels = {}
        for item in labels_input.split(","):
            if ":" in item:
                key, desc = item.split(":", 1)
                labels[key.strip()] = desc.strip()
            else:
                key = item.strip()
                labels[key] = f"Extract {key}"
        schema = schema.entities(labels)

    elif funcionalidad == "relations":
        if labels_input.strip():
            rel_list = [r.strip() for r in labels_input.split(",")]
            schema = schema.relations(rel_list)

    elif funcionalidad == "classification":
        category,choices = parse_classification(labels_input)
        schema = schema.classification(category,choices)

    elif funcionalidad == "structure":
        struct_name, fields = parse_structure(labels_input)
        struct = schema.structure(struct_name)
        for name, dtype, choices in fields:
            if choices:
                struct = struct.field(name, dtype=dtype, choices=choices)
            else:
                struct = struct.field(name, dtype=dtype)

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
            lines=10,  
            max_lines=50,           
            placeholder="Introduce aquí el texto…"
        )

        labels_input = gr.Textbox(
            label="Etiquetas / Relaciones / Clasificaciones / Campos",
            placeholder="Introduce valores separados por comas",
            lines=10,  
            max_lines=50 
        )

    boton = gr.Button("Procesar")


    with gr.Row():
        output_text = gr.Textbox(
            label="Resultado",
            lines=20
        )

        boton.click(
            fn=procesar_texto,
            inputs=[input_text,funcionalidad,labels_input],
            outputs=output_text
        )



# Lanzar la app
if __name__ == '__main__':
    model = GLINER(model_str = "fastino/gliner2-base-v1",model_path = "ner/models/gliner2-base-v1")
    extractor = model.load()
    interface.launch()