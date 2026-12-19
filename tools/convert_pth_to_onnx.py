"""Convierte realesr-general-x4v3.pth (SRVGGNetCompact) a ONNX sin necesitar PyTorch.

Lee el zip de PyTorch con un unpickler restringido (solo acepta tensores y OrderedDict),
reconstruye los pesos en NumPy y arma el grafo ONNX a mano:
  conv3x3(3->64) + PReLU, 32 x [conv3x3(64->64) + PReLU], conv3x3(64->48),
  PixelShuffle(4) (DepthToSpace CRD) + residual (entrada ampliada por vecino más cercano).
"""
import sys, zipfile, pickle, collections
import numpy as np
import onnx
from onnx import helper, TensorProto, numpy_helper

src, dst = sys.argv[1], sys.argv[2]
zf = zipfile.ZipFile(src)
prefix = zf.namelist()[0].split('/')[0]

DTYPES = {'FloatStorage': np.float32, 'HalfStorage': np.float16}


class StorageType:
    def __init__(self, name):
        self.name = name


def rebuild_tensor_v2(storage, offset, size, stride, *args):
    arr = storage
    count = int(np.prod(size)) if len(size) else 1
    flat = arr[offset:offset + count]
    # pesos contiguos: stride estándar C
    return flat.reshape(size).copy() if len(size) else flat[0]


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module == 'collections' and name == 'OrderedDict':
            return collections.OrderedDict
        if module == 'torch._utils' and name == '_rebuild_tensor_v2':
            return rebuild_tensor_v2
        if module == 'torch' and name in DTYPES:
            return StorageType(name)
        raise pickle.UnpicklingError(f'Global no permitido: {module}.{name}')

    def persistent_load(self, pid):
        _, stype, key, _loc, _numel = pid
        raw = zf.read(f'{prefix}/data/{key}')
        return np.frombuffer(raw, dtype=DTYPES[stype.name])


with zf.open(f'{prefix}/data.pkl') as f:
    ckpt = SafeUnpickler(f).load()

sd = ckpt.get('params_ema') or ckpt.get('params') or ckpt
keys = sorted({int(k.split('.')[1]) for k in sd}, key=int)
print('capas en body:', len(keys), 'max idx', max(keys))

nodes, inits = [], []
x = 'input'
idx = 0
layer_i = 0
body = sorted(keys)
for i in body:
    w = sd[f'body.{i}.weight']
    if w.ndim == 4:  # conv
        b = sd[f'body.{i}.bias']
        wn, bn = f'conv{i}_w', f'conv{i}_b'
        inits += [numpy_helper.from_array(w.astype(np.float32), wn),
                  numpy_helper.from_array(b.astype(np.float32), bn)]
        out = f'conv{i}'
        nodes.append(helper.make_node('Conv', [x, wn, bn], [out], kernel_shape=[3, 3], pads=[1, 1, 1, 1]))
        x = out
    else:  # PReLU
        sn = f'prelu{i}_s'
        inits.append(numpy_helper.from_array(w.astype(np.float32).reshape(-1, 1, 1), sn))
        # PReLU descompuesto (Relu/Sub/Mul/Add) porque el backend WebGPU de
        # onnxruntime-web no implementa PRelu y lo mandaría a CPU en cada capa.
        r, n, m, out = f'relu{i}', f'neg{i}', f'mul{i}', f'prelu{i}'
        nodes.append(helper.make_node('Relu', [x], [r]))
        nodes.append(helper.make_node('Sub', [x, r], [n]))      # min(x, 0)
        nodes.append(helper.make_node('Mul', [n, sn], [m]))     # pendiente * min(x, 0)
        nodes.append(helper.make_node('Add', [r, m], [out]))
        x = out

scale = 4
nodes.append(helper.make_node('DepthToSpace', [x], ['ps'], blocksize=scale, mode='CRD'))
inits.append(numpy_helper.from_array(np.array([1, 1, scale, scale], dtype=np.float32), 'up_scales'))
nodes.append(helper.make_node('Resize', ['input', '', 'up_scales'], ['base'], mode='nearest',
                              coordinate_transformation_mode='asymmetric', nearest_mode='floor'))
nodes.append(helper.make_node('Add', ['ps', 'base'], ['output']))

inp = helper.make_tensor_value_info('input', TensorProto.FLOAT, [1, 3, 'h', 'w'])
outp = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3, 'H', 'W'])
graph = helper.make_graph(nodes, 'realesr_general_x4v3', [inp], [outp], inits)
model = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 17)], producer_name='TileForge-Studio')
model.ir_version = 8
onnx.checker.check_model(model)
onnx.save(model, dst)
print('guardado', dst)
