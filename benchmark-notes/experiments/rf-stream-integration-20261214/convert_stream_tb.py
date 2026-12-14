from pathlib import Path
import hashlib,json
p=Path(__file__).parent
f=p/"rf_square_test.cpp";s=f.read_text()
old="""  input_t x[256]; result_t y[11];
  for(int i=0;i<256;i++)x[i]=inputs[t][i];
  rf_square(x,y);
"""
new="""  static_assert(input_t::size == 2, "unexpected input stream packing");
  static_assert(result_t::size == 11, "unexpected output stream packing");
  hls::stream<input_t> x("x");
  hls::stream<result_t> y("y");
  for(int i=0;i<128;i++) {
    input_t packet;
    for(int j=0;j<2;j++) packet[j]=inputs[t][i*2+j];
    x.write(packet);
  }
  rf_square(x,y);
  result_t packet_out=y.read();
"""
if s.count(old)!=1:raise RuntimeError("unexpected original testbench")
s=s.replace(old,new).replace("float got=y[j],delta=","float got=packet_out[j],delta=")
f.write_text(s)
m=json.loads((p/"manifest.json").read_text())
m["scope"]="same first 3 frames, NHWC; stream packing 2 inputs and 11 outputs"
m["testbench_sha256"]=hashlib.sha256(f.read_bytes()).hexdigest()
(p/"manifest.json").write_text(json.dumps(m,indent=2)+chr(10))
