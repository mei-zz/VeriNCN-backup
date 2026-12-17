"""Additional attribute-realizable transport witness; training source unchanged."""
from pathlib import Path
import json,numpy as np
from search import transport
L=np.eye(2,dtype=np.float64)
RA=np.array([[1.,0],[1,0],[1,0],[0,1]])
RB=np.array([[1.,0],[1,0],[0,1],[0,1]])
A=L@RA.T;B=L@RB.T
def chamfer(x):return .5*(x.max(1).mean()+x.max(0).mean())
av,ae=transport(A);bv,be=transport(B)
assert A.shape==B.shape and A.mean()==B.mean() and chamfer(A)==chamfer(B)
assert bv-av>.1 and max(ae,be)<1e-7
obj={'state':'PASS','source':'unit-normalized raw attribute vectors','left_attributes':L.tolist(),'right_A':RA.tolist(),'right_B':RB.tolist(),'same_endpoint_degrees':[2,4],'mean_A':float(A.mean()),'mean_B':float(B.mean()),'chamfer_A':float(chamfer(A)),'chamfer_B':float(chamfer(B)),'transport_A':av,'transport_B':bv,'difference':bv-av,'maximum_marginal_error':max(ae,be),'scope':'Distinction from scalar mean/Chamfer controls, not a complete NCNC expressivity separation. Original generic matrix toy is supplemented by this realizable cosine example.'}
Path(__file__).with_name('ATTRIBUTE_REALIZABLE_WITNESS.json').write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
print(json.dumps(obj))
