import sys, importlib
print('python', sys.version)
for m in ['numpy','scipy','sklearn','pandas','numba','ogb','torch_sparse','torch_scatter','torch_geometric']:
    try:
        x=importlib.import_module(m); print(m, getattr(x,'__version__','OK'))
    except Exception as e:
        print(m, 'MISSING', type(e).__name__, str(e)[:120])
import torch
print('torch', torch.__version__, 'cuda', torch.cuda.is_available())
if torch.cuda.is_available():
    a=torch.randn(1024,1024,device='cuda'); b=a@a; torch.cuda.synchronize(); print('P100 matmul OK', float(b.sum()))
