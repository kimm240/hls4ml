from pathlib import Path
import json,os,time,traceback,datetime,hashlib,subprocess,re
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_dwc_fifo_backpressure_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Connected actual FINN ResNet50 8-to-4096 width converter and depth-2 FIFO with downstream backpressure using real intermediate input','limits':['two connected nodes only, not complete ResNet50 graph','one real image; deterministic stall pattern, not all possible schedules','XSim RTL, not FPGA or post-route timing','4 GiB per-process virtual memory cap'],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stages':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
tb=r"""module tb;
  reg clk=0; always #5 clk=~clk;
  reg rst_n=0;
  reg [7:0] data [0:25087];
  integer in_idx=0, out_idx=0, cycles=0, source_stalls=0, sink_stalls=0, i;
  wire s_valid=(in_idx<25088);
  wire [7:0] s_data=data[(in_idx<25088)?in_idx:0];
  wire s_ready;
  wire [4095:0] mid_data, out_data;
  wire mid_valid, mid_ready, out_valid;
  wire out_ready=(cycles>=10000) && ((cycles%17)<8);
  wire [31:0] count, maxcount;
  StreamingDataWidthConverter_rtl_39 dwc(.ap_clk(clk),.ap_rst_n(rst_n),.in0_V_TREADY(s_ready),.in0_V_TVALID(s_valid),.in0_V_TDATA(s_data),.out0_V_TREADY(mid_ready),.out0_V_TVALID(mid_valid),.out0_V_TDATA(mid_data));
  StreamingFIFO_rtl_231 fifo(.ap_clk(clk),.ap_rst_n(rst_n),.count(count),.maxcount(maxcount),.in0_V_TREADY(mid_ready),.in0_V_TVALID(mid_valid),.in0_V_TDATA(mid_data),.out0_V_TREADY(out_ready),.out0_V_TVALID(out_valid),.out0_V_TDATA(out_data));
  initial begin $readmemh("input.hex",data); repeat(5) @(negedge clk); rst_n=1; end
  always @(posedge clk) if(rst_n) begin
    cycles<=cycles+1;
    if(s_valid && s_ready) in_idx<=in_idx+1;
    if(s_valid && !s_ready) source_stalls<=source_stalls+1;
    if(out_valid && !out_ready) sink_stalls<=sink_stalls+1;
    if(out_valid && out_ready) begin
      for(i=0;i<512;i=i+1)
        if(out_data[8*i +: 8] !== data[out_idx*512+i])
          $fatal(1,"DATA_MISMATCH word=%0d byte=%0d got=%02h expected=%02h",out_idx,i,out_data[8*i +: 8],data[out_idx*512+i]);
      out_idx<=out_idx+1;
      if(out_idx==48) begin
        if(source_stalls==0 || sink_stalls==0) $fatal(1,"STALL_NOT_EXERCISED source=%0d sink=%0d",source_stalls,sink_stalls);
        $display("PASS outputs=25088 words=49 cycles=%0d source_stalls=%0d sink_stalls=%0d",cycles,source_stalls,sink_stalls);
        $finish;
      end
    end
    if(cycles>100000) $fatal(1,"TIMEOUT in=%0d out=%0d",in_idx,out_idx);
  end
endmodule
"""
t0=time.monotonic();save()
try:
 generic=ModelWrapper(str(root/'realcal_fifo_insertion_20261211/genericized.onnx'))
 n=next(n for n in generic.graph.node if n.name=='StreamingDataWidthConverter_rtl_39')
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x'][0:1]
 t=time.monotonic();ctx=execute_onnx(generic,{generic.graph.input[0].name:x.transpose(0,2,3,1)},return_full_exec_context=True)
 a=np.asarray(ctx[n.input[0]]).reshape(-1);assert a.size==25088 and np.isfinite(a).all() and np.all(a==np.rint(a)) and a.min()>=0 and a.max()<=255
 d['capture_seconds']=time.monotonic()-t;d['input_sha256']=meta['input_sha256'][0];d['intermediate_sha256']=hashlib.sha256(a.tobytes()).hexdigest()
 np.savetxt(p/'input.hex',a.astype(np.uint8),fmt='%02x');(p/'tb.sv').write_text(tb)
 base=Path('/home/user/ai-toolchain-benchmark-20261208/finn/finn-rtllib')
 gen=root/'realcal_link_rtl_codegen_20261211/work'
 dwc=next(gen.glob('code_gen_ipgen_StreamingDataWidthConverter_rtl_39_*/StreamingDataWidthConverter_rtl_39.v'))
 fifo=next(gen.glob('code_gen_ipgen_StreamingFIFO_rtl_231_*/StreamingFIFO_rtl_231.v'))
 files=[base/'dwc/hdl/vpc.sv',base/'dwc/hdl/dwc_axi.sv',dwc,base/'fifo/hdl/fifo.sv',fifo,p/'tb.sv']
 commands=[['xvlog','--sv']+[str(v) for v in files],['xelab','tb','-s','tb_snapshot'],['xsim','tb_snapshot','-runall']]
 for index,cmd in enumerate(commands):
  name=['compile','elaborate','simulate'][index];d.update(state=name);save();t=time.monotonic()
  run=subprocess.run(cmd,cwd=p,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  (p/(name+'.log')).write_text(run.stdout);entry={'name':name,'seconds':time.monotonic()-t,'returncode':run.returncode};d['stages'].append(entry);save()
  if run.returncode!=0:raise RuntimeError(name+' failed; see '+str(p/(name+'.log')))
  if name=='simulate':
   match=re.search(r'PASS outputs=(\d+) words=(\d+) cycles=(\d+) source_stalls=(\d+) sink_stalls=(\d+)',run.stdout)
   if not match:raise RuntimeError('Missing PASS marker; see simulate.log')
   vals=list(map(int,match.groups()));d['result']=dict(zip(['elements','words','cycles','source_stalls','sink_stalls'],vals))
   assert vals[0]==25088 and vals[1]==49 and vals[3]>0 and vals[4]>0
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
