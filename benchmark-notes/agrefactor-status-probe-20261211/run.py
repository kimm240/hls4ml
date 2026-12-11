import ast,json,os,tempfile,time,types,datetime
from pathlib import Path
base=Path('/home/user/ai-toolchain-benchmark-20261208')
src=base/'engines/agrefactor-20261211/flow/tools/csynth.py'
tree=ast.parse(src.read_text())
fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='run_csynth')
ns={'ContextVariables':dict,'os':os,'CSYNTH_TIMEOUT':300,'CSYNTH_CMD':'unused','make_csynth_script':lambda *a:None,'get_error_msg':lambda x:'','tools':types.SimpleNamespace(general=types.SimpleNamespace(run_cmd=lambda *a:{'returncode':1,'timeout':False,'stderr':'simulated synthesis failure'}))}
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(src),'exec'),ns)
t=time.monotonic()
with tempfile.TemporaryDirectory() as td:
 root=Path(td);p=root/'csynth/solution';p.mkdir(parents=True)
 cv={'new_kernel_name':'test','curr_code':'unused'}
 without=ns['run_csynth'](td,cv)[0]
 (p/'solution.log').write_text('Finished Checking Synthesizability:\nERROR: simulated later synthesis failure\n')
 with_check=ns['run_csynth'](td,cv)[0]
 assert without=='csynth_failed' and with_check=='succeeded'
 assert not (p/'syn/report/test_csynth.rpt').exists()
result={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'isolated mock of AgRefactor run_csynth status classification, no external LLM or HLS invocation','source_commit':'e3cb81b4ed53eec60fbf2cf5092267bda3882e82','fake_returncode':1,'report_exists':False,'without_check_log':without,'with_check_log':with_check,'elapsed_seconds':time.monotonic()-t,'limitations':['mocked failure, not an observed actual Vitis flow failure','does not establish correctness of other AgRefactor stages','no agent execution or generated HLS','repository has no identified license file in clone root']}
out=base/'engines/agrefactor-status-probe-20261211';out.mkdir(exist_ok=True)
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
