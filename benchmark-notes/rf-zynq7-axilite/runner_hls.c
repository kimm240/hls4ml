#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define BASE 0x40000000u
#define INPUT ((volatile int8_t *)0x00018000u)
#define OUTPUT ((volatile int32_t *)0x00020000u)
#define STATUS ((volatile uint32_t *)0x00023000u)
static inline void barrier(void) { __asm__ volatile("dsb sy" ::: "memory"); }
/* Cortex-A9 PMU cycle counter, run in the existing bare-metal privileged mode.
   Counts wrap modulo 2^32 and exclude host JTAG transfer. */
static inline uint32_t cpu_cycles(void) {
    uint32_t value;
    __asm__ volatile("isb\n\tmrc p15, 0, %0, c9, c13, 0" : "=r"(value) :: "memory");
    return value;
}
static inline void enable_cpu_cycles(void) {
    uint32_t ctrl, enable = 0x80000000u;
    __asm__ volatile("mrc p15, 0, %0, c9, c12, 0" : "=r"(ctrl));
    ctrl = (ctrl | 5u) & ~8u; /* enable PMU, reset cycle count, no 1/64 divider */
    __asm__ volatile("mcr p15, 0, %0, c9, c12, 0\n\t"
                     "mcr p15, 0, %1, c9, c12, 1\n\tisb"
                     :: "r"(ctrl), "r"(enable) : "memory");
}
int main(void) {
    unsigned n = STATUS[1];
    STATUS[0] = 0;
    if (!n || n > 128) { STATUS[0] = 0xbad00001; barrier(); return 1; }
    enable_cpu_cycles();
    uint32_t sctlr, pmcr;
    __asm__ volatile("mrc p15, 0, %0, c1, c0, 0" : "=r"(sctlr));
    __asm__ volatile("mrc p15, 0, %0, c9, c12, 0" : "=r"(pmcr));
    STATUS[3] = sctlr;
    STATUS[4] = pmcr;
    for (unsigned k = 0; k < n; ++k) {
        uint32_t begin = cpu_cycles();
        for (unsigned i = 0; i < 64; ++i) {
            uint32_t word = 0;
            for (unsigned j = 0; j < 4; ++j)
                word |= (uint32_t)(uint8_t)INPUT[k*256+4*i+j] << (8*j);
            REG(BASE + 0x100 + 4*i) = word;
        }
        barrier();
        uint32_t after_input = cpu_cycles();
        REG(BASE) = 1; barrier();
        unsigned tries = 0;
        while (!(REG(BASE) & 2)) {
            if (++tries == 10000000) {
                STATUS[2] = k; STATUS[0] = 0xbad00002; barrier(); return 1;
            }
        }
        barrier();
        uint32_t after_compute = cpu_cycles();
        for (unsigned j = 0; j < 11; ++j)
            OUTPUT[k*15+j] = (int32_t)REG(BASE+0x040+4*j);
        OUTPUT[k*15+11] = 0; /* HLS IP exposes no runtime cycle register. */
        barrier();
        uint32_t after_output = cpu_cycles();
        OUTPUT[k*15+12] = (int32_t)(after_input - begin);
        OUTPUT[k*15+13] = (int32_t)(after_compute - after_input);
        OUTPUT[k*15+14] = (int32_t)(after_output - after_compute);
    }
    barrier(); STATUS[0] = 0x5246444e; barrier(); return 0;
}
