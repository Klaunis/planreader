"""Google's small DeepLabV3+ (MobileNetEdgeTPUV2-XS, ADE20K, 32 classes, Apache 2.0) -> ../model/eye.json + eye.bin, for src/eye.js.
Get deeplabv3plus_mobilenet_edgetpuv2_xs_fused_quant.tflite from https://huggingface.co/nxp/deeplabv3-ade20k-imx, then python export_eye.py FILE"""
import json, sys, numpy as np, tflite
b = open(sys.argv[1], "rb").read(); m = tflite.Model.GetRootAsModel(b, 0); g = m.Subgraphs(0); names = {v: k for k, v in vars(tflite.BuiltinOperator).items() if isinstance(v, int)}; blob, ops, L = b"", [], []
def tensor(i, t):
    T = g.Tensors(i); a = np.frombuffer(m.Buffers(T.Buffer()).DataAsNumpy().tobytes(), t).reshape(T.ShapeAsNumpy()); return a, T.Quantization().ScaleAsNumpy()
for k in range(96):
    o = g.Operators(k); c = m.OperatorCodes(o.OpcodeIndex()); n = names[max(c.BuiltinCode(), c.DeprecatedBuiltinCode())]; I, O = [int(v) for v in o.InputsAsNumpy()], [int(v) for v in o.OutputsAsNumpy()]; q = o.BuiltinOptions()
    if n in ("CONV_2D", "DEPTHWISE_CONV_2D"):
        d = n[0] == "D"; e = tflite.DepthwiseConv2DOptions() if d else tflite.Conv2DOptions(); e.Init(q.Bytes, q.Pos); w, s = tensor(I[1], np.int8); z, zs = tensor(I[2], np.int32); w = w.transpose(3, 0, 1, 2) if d else w.transpose(0, 3, 1, 2)
        if len(s) == 1: s = np.repeat(s, w.shape[0])
        zs = np.repeat(zs, len(z)) if len(zs) == 1 else zs; ops.append(["c", I[0], O[0], len(L), e.StrideW(), e.DilationWFactor(), int(e.FusedActivationFunction() == 1)])
        L.append(dict(o=w.shape[0], i=1 if d else w.shape[1], k=w.shape[2], d=int(d), n=int(w.size), at=len(blob), s=[float(f"{v:.6g}") for v in s], b=[float(f"{v:.6g}") for v in z * zs])); blob += w.tobytes()
    elif n == "SPLIT": ops.append(["s", I[1], O])
    elif n == "CONCATENATION": ops.append(["j", I, O[0]])
    elif n == "ADD": ops.append(["a", I, O[0]])
    elif n == "AVERAGE_POOL_2D": ops.append(["m", I[0], O[0]])
    elif n == "RESIZE_BILINEAR": ops.append(["r", I[0], O[0], int(g.Tensors(O[0]).ShapeAsNumpy()[1])])
    else: raise SystemExit(n)
    out = O[0]
open("../model/eye.bin", "wb").write(blob); json.dump({"ops": ops, "out": out, "layers": L}, open("../model/eye.json", "w"), separators=(",", ":")); print(len(blob), "bytes,", len(L), "layers, answer in", out)
