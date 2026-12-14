#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <vector>

#include "firmware/myproject.h"
#include "firmware/nnet_utils/nnet_helpers.h"

// hls-fpga-machine-learning insert bram

#define CHECKPOINT 5000

namespace nnet {
bool trace_enabled = true;
std::map<std::string, void *> *trace_outputs = NULL;
size_t trace_type_size = sizeof(double);
} // namespace nnet

int main(int argc, char **argv) {

    // hls-fpga-machine-learning insert load weights

    // load input data from text file
    std::ifstream fin("tb_data/tb_input_features.dat");
    // load predictions from text file
    std::ifstream fpr("tb_data/tb_output_predictions.dat");

#ifdef RTL_SIM
    std::string RESULTS_LOG = "tb_data/rtl_cosim_results.log";
#else
    std::string RESULTS_LOG = "tb_data/csim_results.log";
#endif
    std::ofstream fout(RESULTS_LOG);

    std::string iline;
    std::string pline;
    int e = 0;

    if (fin.is_open() && fpr.is_open()) {
        while (true) {
            const bool have_input = bool(std::getline(fin, iline));
            const bool have_reference = bool(std::getline(fpr, pline));
            if (!have_input && !have_reference) break;
            if (have_input != have_reference) {
                std::cerr << "Fixture row counts differ" << std::endl;
                return 4;
            }
            if (e % CHECKPOINT == 0)
                std::cout << "Processing input " << e << std::endl;
            char *cstr = const_cast<char *>(iline.c_str());
            char *current;
            std::vector<float> in;
            current = strtok(cstr, " ");
            while (current != NULL) {
                in.push_back(atof(current));
                current = strtok(NULL, " ");
            }
            cstr = const_cast<char *>(pline.c_str());
            std::vector<float> pr;
            current = strtok(cstr, " ");
            while (current != NULL) {
                pr.push_back(atof(current));
                current = strtok(NULL, " ");
            }

            if (in.size() != 3*640*640 || pr.size() != 255*(80*80 + 40*40 + 20*20)) {
                std::cerr << "Invalid fixture dimensions" << std::endl;
                return 2;
            }

            // hls-fpga-machine-learning insert data
      hls::stream<input_t> global_in("global_in");
      nnet::copy_data<float, input_t, 0, 3*640*640>(in, global_in);
      hls::stream<layer322_t> layer322_out("layer322_out");
      hls::stream<layer350_t> layer350_out("layer350_out");
      hls::stream<layer377_t> layer377_out("layer377_out");

            // hls-fpga-machine-learning insert top-level-function
            myproject(global_in,layer322_out,layer350_out,layer377_out);

            if (e % CHECKPOINT == 0) {
                std::cout << "Predictions" << std::endl;
                // hls-fpga-machine-learning insert predictions
                for(int i = 0; i < 255*80*80; i++) {
                  std::cout << pr[i] << " ";
                }
                std::cout << std::endl;
                for(int i = 0; i < 255*40*40; i++) {
                  std::cout << pr[255*80*80+i] << " ";
                }
                std::cout << std::endl;
                for(int i = 0; i < 255*20*20; i++) {
                  std::cout << pr[255*(80*80+40*40)+i] << " ";
                }
                std::cout << std::endl;
                std::cout << "Quantized predictions" << std::endl;
                // hls-fpga-machine-learning insert quantized
                nnet::print_result<layer322_t, 255*80*80>(layer322_out, std::cout, true);
                nnet::print_result<layer350_t, 255*40*40>(layer350_out, std::cout, true);
                nnet::print_result<layer377_t, 255*20*20>(layer377_out, std::cout, true);
            }
            e++;

            // hls-fpga-machine-learning insert tb-output
            nnet::print_result<layer322_t, 255*80*80>(layer322_out, fout);
            nnet::print_result<layer350_t, 255*40*40>(layer350_out, fout);
            nnet::print_result<layer377_t, 255*20*20>(layer377_out, fout);
        }
        if (e == 0) {
            std::cerr << "Empty fixture" << std::endl;
            return 5;
        }
        fin.close();
        fpr.close();
    } else {
        std::cerr << "Missing input or reference fixture" << std::endl;
        return 3;
    }

    fout.close();
    std::cout << "INFO: Saved inference results to file: " << RESULTS_LOG << std::endl;

    return 0;
}
