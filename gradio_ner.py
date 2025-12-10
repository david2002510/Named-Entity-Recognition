import gradio as gr
from ner.model import GLINER



def procesar_texto(text:str,labels_text = str) -> str:
    labels = [lbl.strip() for lbl in labels_text.split(",") if lbl.strip()]
    result  = extactor.extract_entities(text,labels)
    print(result)
    return result
    

with gr.Blocks() as interface:
    gr.Markdown("## NER: Named Entity Recognition")
    with gr.Row():
        input_text = gr.Textbox(
            label="Texto transcrito",
            lines=5,
            placeholder="Introduce aquí el texto…"
        )
        text_label = gr.Textbox(
            label = "Etiquetas Texto",
            lines = 2,
            placeholder = "Introduce las etiquetas que quieras"
        )
    with gr.Row():
        boton = gr.Button("Procesar")
    with gr.Row():
        output_text = gr.Textbox(
            label="Resultado",
            lines=5
        )
    boton.click(
        fn=procesar_texto,
        inputs=[input_text,text_label],
        outputs=output_text
    )

# Lanzar la app
if __name__ == '__main__':
    model = GLINER(model_str = "fastino/gliner2-base-v1",model_path = "ner/models/gliner2-base-v1")
    extactor = model.load()
    interface.launch()