#include <algorithm>
#include "ap_int.h"
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#include "project/firmware/nnet_utils/nnet_multithreshold.h"

template<int Bias> struct config {
 static const unsigned channels=1, spatial=1, threshold_channels=1, steps=255;
 static const int out_bias=Bias;
 using threshold_t=ap_int<32>;
};

template<int Bias>
bool test(const std::vector<int32_t>& values, uint64_t& cases) {
 if(values.size()!=255 || !std::is_sorted(values.begin(),values.end())) return false;
 std::set<int64_t> xs={-(1<<18),(1<<18)-1};
 for(int32_t t:values) for(int delta=-1;delta<=1;++delta) xs.insert(int64_t(t)+delta);
 ap_int<32> weights[255];
 for(int i=0;i<255;++i) weights[i]=values[i];
 for(int64_t x:xs) {
  if(x < -(1<<18) || x >= (1<<18)) continue;
  ap_int<19> input[1]={x};
  ap_int<32> output[1]={0};
  nnet::multithreshold<ap_int<19>,ap_int<32>,config<Bias>>(input,output,weights);
  int expected=Bias;
  for(auto t:values) expected+=x>=t;
  if(output[0]!=expected) {
   std::cerr << "mismatch " << x << " " << output[0] << " " << expected << std::endl;
   return false;
  }
  ++cases;
 }
 return true;
}
int main() {
 struct entry {const char* file; int channels; int bias;};
 const entry arrays[]={{"th20",8,0},{"th22",1,0},{"th25",8,0},{"th29",8,-128},
                       {"th31",1,0},{"th33",1,0},{"th36",8,0},{"th40",8,-128},{"th42",1,0}};
 uint64_t cases=0,channels=0;
 for(const auto& a:arrays) {
  std::ifstream file(std::string("project/firmware/weights/")+a.file+".txt");
  if(!file) return 2;
  std::string raw((std::istreambuf_iterator<char>(file)),std::istreambuf_iterator<char>());
  std::replace(raw.begin(),raw.end(),',',' ');
  std::istringstream reader(raw);
  for(int c=0;c<a.channels;++c) {
   std::vector<int32_t> ts(255);
   for(auto& v:ts) if(!(reader>>v)) return 3;
   if(!(a.bias==0 ? test<0>(ts,cases) : test<-128>(ts,cases))) return 4;
   ++channels;
  }
  int32_t extra;
  if(reader>>extra) return 5;
 }
 std::cout << "THRESHOLD_CPP_PASS channels=" << channels << " cases=" << cases << std::endl;
 return cases>0 ? 0 : 6;
}
