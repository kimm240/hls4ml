#include "Vlint_top.h"
#include "verilated.h"
#include <cstdint>
#include <cstdio>
#include <cstdlib>
int main(int argc,char** argv){
 Verilated::commandArgs(argc,argv); Vlint_top dut;
 dut.ap_clk=0;dut.ap_rst_n=0;dut.m_axis_0_tready=1;dut.s_axis_0_tdata=0;dut.s_axis_0_tvalid=0;dut.sim_finish=0;
 uint64_t timed=0;
 auto advance=[&](uint64_t delta){
  uint64_t target=Verilated::time()+delta;
  while(dut.eventsPending() && dut.nextTimeSlot()<=target){
   uint64_t next=dut.nextTimeSlot(), now=Verilated::time();
   if(next<now){std::fprintf(stderr,"event in past\n");std::exit(3);}
   Verilated::timeInc(next-now);dut.eval();++timed;
   if(timed>1000000){std::fprintf(stderr,"event watchdog\n");std::exit(4);}
  }
  Verilated::timeInc(target-Verilated::time());
 };
 for(int i=0;i<200;i++){
  if(i==40)dut.ap_rst_n=1;
  dut.ap_clk=0;dut.eval();advance(5000);dut.ap_clk=1;dut.eval();advance(5000);
 }
 dut.final();std::printf("SMOKE_PASS cycles=200 timed_events=%llu; no inference or equivalence claim\n",(unsigned long long)timed);return 0;
}
