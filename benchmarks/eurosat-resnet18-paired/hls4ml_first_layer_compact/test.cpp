#include "defines.h"
#include "parameters_min.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

template <typename T> bool read_exact(const char *path, std::vector<T> &v) {
 std::ifstream f(path,std::ios::binary);
 return bool(f.read(reinterpret_cast<char*>(v.data()),v.size()*sizeof(T))) &&
        f.peek()==std::ifstream::traits_type::eof();
}
int main() {
 std::vector<float> x(3*224*224), expected(112*112*64);
 if (!read_exact("input_nchw.f32",x) || !read_exact("expected_nhwc.f32",expected)) {
  std::cerr<<"fixture read failed\n"; return 1;
 }
 std::vector<input_t> input(x.size());
 std::vector<layer44_t> transposed(x.size());
 std::vector<Conv2D_Conv_0_result_t> out(expected.size());
 for(size_t i=0;i<x.size();++i) input[i]=x[i];
 nnet::load_weights_from_txt<model_default_t,9408>(w98,"w98.txt");
 nnet::load_weights_from_txt<model_default_t,64>(b98,"b98.txt");
 nnet::transpose<input_t,layer44_t,config44>(input.data(),transposed.data());
 nnet::conv_2d_cl<layer44_t,Conv2D_Conv_0_result_t,config98>(transposed.data(),out.data(),w98,b98);
 std::ofstream f("actual_nhwc.f32",std::ios::binary);
 for(auto &v:out) { float value=float(v); f.write(reinterpret_cast<const char*>(&value),sizeof(value)); }
 std::cout<<"wrote "<<out.size()<<" values\n";
 return f ? 0 : 1;
}
