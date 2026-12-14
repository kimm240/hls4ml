#include "Vlint_top.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <chrono>
int main(int argc,char** argv) {
 if(argc!=5){std::fprintf(stderr,"usage: driver INPUT_HEX OUTPUT_HEX EXPECTED_OUTPUT_WORDS IDLE_WATCHDOG_CYCLES\n");return 2;}
 Verilated::commandArgs(argc,argv);
 std::ifstream in(argv[1]); std::vector<uint32_t> words; uint32_t w;
 while(in >> std::hex >> w)words.push_back(w);
 if(!in.eof() || words.empty()){std::fprintf(stderr,"bad or empty input\n");return 2;}
 std::ofstream out(argv[2],std::ios::trunc);
 if(!out){std::fprintf(stderr,"cannot open output\n");return 2;}
 uint64_t expected=std::strtoull(argv[3],nullptr,10), limit=std::strtoull(argv[4],nullptr,10);
 if(!expected || !limit){std::fprintf(stderr,"invalid output count or watchdog\n");return 2;}
 Vlint_top dut;dut.ap_clk=0;dut.ap_rst_n=0;dut.m_axis_0_tready=1;dut.s_axis_0_tvalid=0;dut.s_axis_0_tdata=0;dut.sim_finish=0;
 uint64_t timed_events=0;
 auto advance=[&](uint64_t delta){
  uint64_t target=Verilated::time()+delta, iterations=0;
  while(dut.eventsPending() && dut.nextTimeSlot()<=target){
   uint64_t next=dut.nextTimeSlot(), now=Verilated::time();
   if(next<now){std::fprintf(stderr,"event in past\n");std::exit(6);}
   Verilated::timeInc(next-now);dut.eval();++timed_events;
   if(++iterations>100000){std::fprintf(stderr,"event watchdog\n");std::exit(7);}
  }
  Verilated::timeInc(target-Verilated::time());
 };
 auto tick=[&](){dut.ap_clk=0;dut.eval();advance(5000);dut.ap_clk=1;dut.eval();advance(5000);};
 for(int i=0;i<40;++i)tick(); dut.ap_rst_n=1;
 uint64_t cycles=0,sent=0,received=0,idle=0;auto start=std::chrono::steady_clock::now();
 while(received<expected){
  dut.ap_clk=0;dut.s_axis_0_tvalid=(sent<words.size());dut.s_axis_0_tdata=sent<words.size()?words[sent]:0;dut.eval();
  bool ti=dut.s_axis_0_tvalid && dut.s_axis_0_tready;
  bool to=dut.m_axis_0_tvalid && dut.m_axis_0_tready;
  uint32_t val=dut.m_axis_0_tdata;
  advance(5000);dut.ap_clk=1;dut.eval();advance(5000);
  if(ti)++sent;
  if(to){char buf[16];std::snprintf(buf,sizeof buf,"%08x\n",val);out<<buf;++received;}
  ++cycles;idle=(ti||to)?0:idle+1;
  if(cycles%1000000==0){double s=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();std::fprintf(stderr,"progress cycles=%llu input=%llu/%zu output=%llu/%llu wall=%.3f\n",(unsigned long long)cycles,(unsigned long long)sent,words.size(),(unsigned long long)received,(unsigned long long)expected,s);std::fflush(stderr);}
  if(idle>=limit){std::fprintf(stderr,"WATCHDOG cycles=%llu input=%llu output=%llu\n",(unsigned long long)cycles,(unsigned long long)sent,(unsigned long long)received);return 3;}
 }
 out.flush();if(!out){std::fprintf(stderr,"output write failed\n");return 4;}
 if(sent!=words.size()){std::fprintf(stderr,"output finished before all inputs accepted: %llu/%zu\n",(unsigned long long)sent,words.size());return 5;}
 double s=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();dut.final();
 std::printf("DRIVER_PASS cycles=%llu input=%llu output=%llu wall=%.6f\n",(unsigned long long)cycles,(unsigned long long)sent,(unsigned long long)received,s);
 return 0;
}
