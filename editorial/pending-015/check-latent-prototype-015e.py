"""Numerical derivative and one-sequence fit diagnostic on an explicit program."""
from pathlib import Path
import argparse,importlib.util,json,hashlib
import numpy as np
p=argparse.ArgumentParser();p.add_argument('program',type=Path);p.add_argument('report',type=Path);a=p.parse_args();assert not a.report.exists()
s=importlib.util.spec_from_file_location('latent_probe',a.program);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
w=m.init(0);sample=(0,[0,0,1],[0.,1.,0.],[.9,1.,0.,0.],[[1.,0.],[1.,0.],None,None])
loss,grads=m.loss_grad(w,sample);errors=[]
for key in w:
 for index in np.ndindex(w[key].shape):
  old=w[key][index];eps=1e-6
  w[key][index]=old+eps;plus=m.loss_grad(w,sample)[0]
  w[key][index]=old-eps;minus=m.loss_grad(w,sample)[0]
  w[key][index]=old
  errors.append(abs((plus-minus)/(2*eps)-grads[key][index]))
assert max(errors)<1e-7
history=[]
for step in range(1001):
 loss,g=m.loss_grad(w,sample)
 if step in (0,100,500,1000):history.append(dict(step=step,loss=loss))
 if step<1000:
  for key in w:w[key]-=.05*g[key]
r=dict(program=str(a.program),programSHA256=hashlib.sha256(a.program.read_bytes()).hexdigest(),parametersChecked=len(errors),maximumDerivativeError=max(errors),oneSequenceFit=history,scope='Original finite-difference test and one-sequence optimization; not full training acceptance.')
a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
