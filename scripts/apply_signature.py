# Apply Signature — extensión para AUTOMATIC1111 / Forge / reForge / Forge Neo
#
# Replica el grupo "Apply Signature" del workflow de ComfyUI "AnimaAdvancedV7":
#   - Carga una imagen de firma/marca de agua con canal alfa (PNG transparente).
#   - La reescala a un porcentaje del ancho de la imagen generada, manteniendo proporción
#     (equivalente al nodo "Sign Width": ancho_firma = ancho_imagen / divisor).
#   - La posiciona en un grid de 3x3 (Izquierda/Centro/Derecha, Arriba/Medio/Abajo),
#     usando la misma fórmula de interpolación que los nodos "Sign PosX"/"Sign PosY":
#         pos = min(align, 2) * (destino - firma) * 0.5
#   - La compone sobre la imagen final respetando la transparencia (equivalente a
#     InvertMask + ImageCompositeMasked).
#   - Incluye un interruptor Activar/Desactivar (equivalente al nodo ImpactSwitch).
#
# Instalación: copiar esta carpeta completa dentro de la carpeta "extensions" de tu
# instalación de WebUI (AUTOMATIC1111, Forge, reForge o Forge Neo) y reiniciar.

import gradio as gr
from PIL import Image

import modules.scripts as scripts
from modules import script_callbacks  # noqa: F401  (import de cortesía, no usado directamente)


H_ALIGN_CHOICES = ["Izquierda", "Centro", "Derecha"]
V_ALIGN_CHOICES = ["Arriba", "Medio", "Abajo"]


def _align_factor(choice, choices):
    # Izquierda/Arriba -> 0, Centro/Medio -> 1, Derecha/Abajo -> 2
    return choices.index(choice)


def apply_signature(image: Image.Image, signature: Image.Image, size_pct: float,
                     h_align: str, v_align: str, margin: int) -> Image.Image:
    """Composita `signature` (con alfa) sobre `image`, replicando el grupo
    "Apply Signature" del workflow de ComfyUI."""

    if signature is None or size_pct <= 0:
        return image

    base = image.convert("RGBA")
    sig = signature.convert("RGBA")

    dest_w, dest_h = base.size

    # --- Sign Width: ancho de la firma = % del ancho de la imagen destino ---
    target_w = max(1, int(dest_w * (size_pct / 100.0)))
    ratio = target_w / sig.width
    target_h = max(1, int(round(sig.height * ratio)))
    sig_resized = sig.resize((target_w, target_h), Image.LANCZOS)

    # --- Sign PosX / Sign PosY ---
    # formula original: pos = min(align, 2) * (destino - firma) * 0.5, con mínimo 0
    hf = _align_factor(h_align, H_ALIGN_CHOICES)
    vf = _align_factor(v_align, V_ALIGN_CHOICES)

    x = max(0, int(min(hf, 2) * (dest_w - target_w) * 0.5))
    y = max(0, int(min(vf, 2) * (dest_h - target_h) * 0.5))

    # margen opcional (no existía en el workflow original, práctico para watermarking real)
    if hf == 0:
        x += margin
    elif hf == 2:
        x -= margin
    if vf == 0:
        y += margin
    elif vf == 2:
        y -= margin

    x = max(0, min(x, dest_w - target_w))
    y = max(0, min(y, dest_h - target_h))

    # --- ImageCompositeMasked (usa el propio canal alfa como máscara) ---
    result = base.copy()
    result.alpha_composite(sig_resized, (x, y))

    return result.convert("RGB") if image.mode != "RGBA" else result


class Script(scripts.Script):
    def title(self):
        return "Apply Signature"

    def show(self, is_img2img):
        return scripts.AlwaysVisible

    def ui(self, is_img2img):
        with gr.Accordion("Apply Signature", open=False):
            enabled = gr.Checkbox(label="Activar firma / marca de agua", value=False)
            signature_image = gr.Image(
                label="Imagen de firma (PNG con transparencia)",
                type="pil",
                image_mode="RGBA",
            )
            size_pct = gr.Slider(
                label="Tamaño (% del ancho de la imagen)",
                minimum=2, maximum=60, step=1, value=25,
            )
            with gr.Row():
                h_align = gr.Radio(
                    label="Posición horizontal",
                    choices=H_ALIGN_CHOICES, value="Derecha",
                )
                v_align = gr.Radio(
                    label="Posición vertical",
                    choices=V_ALIGN_CHOICES, value="Arriba",
                )
            margin = gr.Slider(
                label="Margen respecto al borde (px)",
                minimum=0, maximum=200, step=1, value=16,
            )

        return [enabled, signature_image, size_pct, h_align, v_align, margin]

    def postprocess_image(self, p, pp, enabled, signature_image, size_pct, h_align, v_align, margin):
        if not enabled or signature_image is None:
            return

        try:
            pp.image = apply_signature(
                pp.image, signature_image, size_pct, h_align, v_align, int(margin)
            )
        except Exception as e:
            print(f"[Apply Signature] Error al aplicar la firma: {e}")
