#include <ap_fixed.h>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
using fixed_t = ap_fixed<16,6>;

static bool dump_weights(const char* input, const char* output, size_t expected) {
 std::ifstream f(input); std::ofstream o(output,std::ios::binary);
 std::string line,token; if (!std::getline(f,line) || !o) return false;
 std::istringstream iss(line); size_t n=0;
 while (std::getline(iss,token,',')) {
   fixed_t value; std::istringstream(token) >> value;
   float v=float(value); o.write(reinterpret_cast<const char*>(&v),sizeof(v)); ++n;
 }
 return bool(o) && n==expected;
}
int main() {
 std::ifstream f("input_nchw.f32",std::ios::binary);
 std::ofstream o("actual_quant_input.f32",std::ios::binary);
 float v; size_t n=0;
 while (f.read(reinterpret_cast<char*>(&v),sizeof(v))) {
   fixed_t q=v; float t=float(q); o.write(reinterpret_cast<const char*>(&t),sizeof(t)); ++n;
 }
 if(n!=150528 || !o) return 1;
 if(!dump_weights("weights/w98.txt","actual_quant_weights.f32",9408)) return 2;
 if(!dump_weights("weights/b98.txt","actual_quant_bias.f32",64)) return 3;
 std::cout<<"quantized "<<n<<" input values and first-layer weights/bias\n";
}
