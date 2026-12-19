# Modelo de IA de TileForge Studio

`realesr-general-x4v3.onnx` es el modelo **Real-ESRGAN general x4 v3** (arquitectura SRVGGNetCompact, ≈1.2 M de parámetros, ≈4.9 MB) convertido a ONNX para ejecutarse en el navegador con [ONNX Runtime Web](https://onnxruntime.ai/).

- Origen de los pesos: [xinntao/Real-ESRGAN, release v0.2.5.0](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) (`realesr-general-x4v3.pth`).
- Licencia de Real-ESRGAN: BSD 3-Clause, © 2021 Xintao Wang.
- Conversión: `tools/convert_pth_to_onnx.py` (no necesita PyTorch). El PReLU se descompone en `Relu/Sub/Mul/Add` porque el backend WebGPU de ONNX Runtime Web no implementa `PRelu`; el resultado es numéricamente idéntico.

Entrada: `input` float32 `[1, 3, h, w]` en RGB 0–1. Salida: `output` float32 `[1, 3, 4h, 4w]`.

Para regenerarlo:

```bash
pip install onnx numpy
python tools/convert_pth_to_onnx.py realesr-general-x4v3.pth models/realesr-general-x4v3.onnx
```
