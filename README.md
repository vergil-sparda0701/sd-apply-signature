# Apply Signature

Extensión para **AUTOMATIC1111**, **Forge**, **reForge** y **Forge Neo** que replica el
grupo de nodos **"Apply Signature"** del workflow de ComfyUI `AnimaAdvancedV7`.

Estampa automáticamente una firma / marca de agua (imagen PNG con transparencia) sobre
cada imagen generada, con tamaño relativo al ancho de la imagen y posicionamiento en un
grid de 3x3, exactamente igual a como lo hacía el grupo original en ComfyUI:

- **Load Signature** → subida de la imagen de firma (PNG con canal alfa).
- **Sign Width** (`ancho_imagen / divisor`) → control deslizante "Tamaño (% del ancho)".
- **Sign PosX / Sign PosY** (interpolación 0/1/2) → radios "Posición horizontal" /
  "Posición vertical" (Izquierda/Centro/Derecha, Arriba/Medio/Abajo).
- **InvertMask + ImageCompositeMasked** → composición con transparencia real (alpha
  compositing).
- **ImpactSwitch** → casilla "Activar firma / marca de agua".

Se añadió además un control de **margen** (px) respecto al borde, que no existía en el
workflow original pero es útil para un watermark real (evita que la firma quede pegada
al borde exacto de la imagen).

## Instalación

1. Copia la carpeta `sd-apply-signature` completa dentro de la carpeta `extensions/` de
   tu instalación (funciona igual en AUTOMATIC1111, Forge, reForge y Forge Neo, ya que
   todas comparten la misma API `modules.scripts.Script`).
2. Reinicia la interfaz web (o usa "Reload UI").
3. En la pestaña **txt2img** o **img2img**, abre el acordeón **"Apply Signature"** en la
   zona de scripts, activa la casilla y sube tu imagen de firma.

## Notas técnicas

- Usa el hook `postprocess_image(p, pp, ...)`, disponible en A1111 y en todos sus forks
  (Forge, reForge, Forge Neo), que se ejecuta sobre cada imagen justo antes de guardarla,
  por lo que funciona con lotes, hires-fix, ADetailer, etc.
- La imagen de firma se reescala manteniendo su proporción original (igual que
  `ImageResizeKJv2` en modo "resize" con solo el ancho fijado).
- La composición respeta el canal alfa del PNG de la firma (equivalente al par
  `InvertMask` + `ImageCompositeMasked` del workflow).
- Si necesitas que el divisor por defecto coincida exactamente con el workflow original
  (25% del ancho = divisor 4), el valor por defecto del slider ya está en 25%.
