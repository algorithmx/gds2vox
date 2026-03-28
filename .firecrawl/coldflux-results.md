# Results From the ColdFlux Superconductor Integrated Circuit Design Tool Project

Coenrad Fourie, Kyle Jackman, Johannes Delport, Lieze Schindler, Tessa Hall, Pascal Febvre, Lucas Iwanikow, Olivia Chen, Christopher Ayala, Nobuyuki Yoshikawa, et al.

# To cite this version:

Coenrad Fourie, Kyle Jackman, Johannes Delport, Lieze Schindler, Tessa Hall, et al.. Results From the ColdFlux Superconductor Integrated Circuit Design Tool Project. IEEE Transactions on Applied Superconductivity, 2023, 33 (8), pp.1-26. ff10.1109/TASC.2023.3306381ff. ffhal-04872216ff

# HAL Id: hal-04872216

# [https://cnrs.hal.science/hal-04872216v1](https://cnrs.hal.science/hal-04872216v1)

Submitted on 7 Jan 2025

HAL is a multi-disciplinary open access archive for the deposit and dissemination of scientific research documents, whether they are published or not. The documents may come from teaching and research institutions in France or abroad, or from public or private research centers.

L’archive ouverte pluridisciplinaire HAL, est destinée au dépôt et à la diffusion de documents scientifiques de niveau recherche, publiés ou non, émanant des établissements d’enseignement et de recherche français ou étrangers, des laboratoires publics ou privés.

# Results from the ColdFlux Superconductor Integrated Circuit Design Tool Project

Coenrad J. Fourie, Senior Member, IEEE, Kyle Jackman, Member, IEEE, Johannes Delport, Member, IEEE, Lieze Schindler, Member, IEEE, Tessa Hall, Pascal Febvre, Senior Member, IEEE, Lucas Iwanikow, Olivia Chen, Senior Member, IEEE, Christopher L. Ayala, Senior Member, IEEE,

Nobuyuki Yoshikawa, Senior Member, IEEE, Mark Law, Fellow, IEEE, Thomas A. Weingartner, Yanzhi Wang,

Peter Beerel, Sandeep Gupta, Haipeng Zha, Sasan Razmkhah, Mustafa Altay Karamuftuoglu, Arash Fayyazi, Mingye Li, Murali Annavaram, Shahin Nazarian, and Massoud Pedram, Fellow, IEEE

Abstract—In five and a half years, the ColdFlux project under the IARPA SuperTools program pushed the boundaries of digital and analog superconductor electronic design automation (S-EDA) tools. The SuperTools program demanded significant beyondstate-of-the-art deliverables in four main areas: RTL synthesis, architectures, and verification; analog design and layout synthesis; physical design and test; and technology CAD and cell library design. Through the work of academic groups scattered over four continents, the ColdFlux effort forged into a powerful set of open-source and commercial S-EDA tools unlike any before, rivaled only by a commercial toolchain from Synopsys under the same SuperTools umbrella. We present an overview of the tools from where we started to the eventual project deliverables. These include powerful simulation and extraction engines, magnetic field and flux trapping analysis, advanced clocking methods, multi-chip interface extraction and verification, unified multilayer design-rule compliant track blocks for automated place and route of both rapid single flux quantum (RSFQ) and adiabatic quantum-flux-parametron (AQFP) cells, models and tools for validation and test, multi-bit single flux quantum (SFQ) cells, architecture innovations for full CPU designs and more. Comprehensive cell libraries and a process design kit (PDK) were developed with the ColdFlux tools. The AQFP cell library features a logically rich collection of ${ \\bf 8 0 + }$ cells, including 3- and 5-input logic gates, signal-driving boosters, and refined RSFQ-toAQFP interfaces, while the RSFQ library has $\\mathbf { 3 0 + }$ cells. Finally,

The research is based upon work supported by the Office of the Director of National Intelligence (ODNI), Intelligence Advanced Research Projects Activity (IARPA), SuperTools Program, via the U.S. Army Research Office grant W911NF-17-1-0120.

CJ Fourie, K Jackman, J Delport, L Schindler, and T Hall are with Stellenbosch University, Stellenbosch, South Africa ( email: coenrad $@$ sun.ac.za, kjackman $@$ sun.ac.za, [jdelport@sun.ac.za](mailto:jdelport@sun.ac.za), [liezeschindler@gmail.com](mailto:liezeschindler@gmail.com), 19775539 $@$ sun.ac.za) L Schindler, CL Ayala, and N Yoshikawa are with the Institute of Advanced Sciences, Yokohama National University, Yokohama, Japan (e-mail: [schindler-lieze-rk@ynu.ac.jp](mailto:schindler-lieze-rk@ynu.ac.jp), [ayala-christopher-pz@ynu.ac.jp](mailto:ayala-christopher-pz@ynu.ac.jp), [yoshikawa-nobuyuki-gt@ynu.ac.jp](mailto:yoshikawa-nobuyuki-gt@ynu.ac.jp)) P Febvre, and L Iwanikow are with University Savoie Mont Blanc, IMEP-LAHC (CNRS UMR5130), Le Bourget du Lac, France (e-mail: [Pascal.Febvre@univ-smb.fr](mailto:Pascal.Febvre@univ-smb.fr), [Lucas.Iwanikow@univ-smb.fr](mailto:Lucas.Iwanikow@univ-smb.fr)) O Chen is with the Department of Computer Science, Tokyo City University, Tokyo, Japan (e-mail: [oliviac@g.tcu.ac.jp](mailto:oliviac@g.tcu.ac.jp)) M Law, and TA Weingartner are with the University of Florida, Gainsville, Florida, USA (e-mail: law $@$ ece.ufl.edu, t.weingartner $@$ ufl.edu) Y Wang is with the Department of Electrical and Computer Engineering, Northeastern University, Boston, Massachusetts, USA (e-mail: yanzhiwang $@$ northeastern.edu) P Beerel, S Gupta, H Zha, S Razmkhah, MA Karamuftuoglu, and M Pedram are with the Ming Hsieh Department of Electrical Engineering, University of Southern California, Los Angeles, California, USA (e-mail: pabeerel $@$ usc.edu, sandeep $@$ usc.edu, [hzha@usc.edu](mailto:hzha@usc.edu), [razmkhah@usc.edu](mailto:razmkhah@usc.edu), karamuft $@$ usc.edu, [pedram@usc.edu](mailto:pedram@usc.edu))

we discuss how the full toolchain enables and enhances the superconductor IC design process.

Index Terms—Compact model, electronic design automation tools, flux trapping, moats, inductance extraction, superconductor electronics.

# I. INTRODUCTION

HE ColdFlux project, which ran in parallel with a development project by Synopsys, Inc., under the IARPA SuperTools program \[1\], was focused on the development of both front-end and back-end superconducting electronic design automation (S-EDA) and technology computer-aided design (TCAD). SuperTools was initiated after many papers and technology assessments over the years identified critical shortcomings in the software toolchain used for superconductor digital integrated circuit design and verification \[2\], \[3\], and hardware development projects such as the IARPA Cryogenic Computing Complexity Program (C3) \[4\] exposed the limits of large scale superconductor circuit design without dedicated tools.

The SuperTools program set very ambitious goals. A set of tools had to be developed to enable very large-scale integration (VLSI) design and verification of superconductor electronics (SCE) as a step toward developing energy-efficient, scalable high-performance computers. As a proof-of-concept demonstration, the ColdFlux team would undertake the design of a 64-bit reduced instruction set computer (RISC) microprocessor with the tools and cell libraries developed under the project. Four technical focus areas were mandated, augmented by fabrication and testing, as illustrated in Fig. 1.

In the absence of commercially-driven development that powered semiconductor design tool development, SuperTools provided access to vast resources in terms of physicists, engineers and applied mathematicians in applied superconductivity, as well as fabrication runs to test concepts and tools. The SuperTools program enabled research on the most effective design methods and allowed us to convert these to software tools that mesh together to form an effective toolchain, can function outside of the laboratory, can be maintained and expanded, and can adapt to evolving technologies.

To keep this paper to a reasonable length, we mainly focus on results here, referencing all the relevant research outputs that stemmed from ColdFlux to allow further reading.

![](https://cnrs.hal.science/hal-04872216v1/file/images/ae7ace30a71f21e1f26130019477fca69900fc3df64454da9ce97cf496060782.jpg)

Fig. 1. The SuperTools focus areas and process flow.

A spirit of friendly competition existed between ColdFlux and the parallel projected headed by Synopsys, with sharing of ideas leading to better progress. The Synopsys project also delivered a rich set of results and publications, and the reader is advised to explore that, starting with results on a full arithmetic logic unit \[5\].

The paper concludes with directions for future S-EDA development from the ColdFlux tool suite.

# II. COLDFLUX STRUCTURE

# A. Performers

Tool development for the ColdFlux project was managed over four continents, six groups initially (seven later), more than fifty postgraduate students and tens of research and development personnel. The project was split into:

• A “front-end” under the University of Southern California with the participation of Northeastern University and Yokohama National University for all high-level synthesis, placement, routing, clocking, timing verification, and other system-level design tools.

• A “back-end” under Stellenbosch University, for all physical level tools from TCAD (performed by the University of Florida) and Josephson junction modeling (performed by the University of Savoie Mont Blanc) as illustrated in Fig. 2 to electrical simulation, cell characterization and optimization, layout extraction, layout-versus-schematic verification, parameterized cell layout and compact simulation model extraction as illustrated in Fig. 3.

• Cell library development by Stellenbosch University (RSFQ), Yokohama National University, and Tokyo City University (AQFP).

Nearly all tools and libraries are available upon request at the ColdFlux repository \[6\] as finalized within the SuperTools program. Further updates may be found at appropriate GitHub repositories referenced appropriately in the subsequent text.

![](https://cnrs.hal.science/hal-04872216v1/file/images/55dca562fc0671730482fc5bdbd6cca964a86d50e74e79506ee097c3c2a5e7d6.jpg)

Fig. 2. ColdFlux tool flow diagram at the device (TCAD) level.

# B. Test and Evaluation

A team at the National Institute of Standards and Technology (NIST) tested chips fabricated under ColdFlux to find RSFQ cell operating margins, verified transmission over different lengths of passive transmission line interconnect, and gathered large data sets to verify flux trapping analysis and compact simulation model fidelity.

A team at Lawrence Berkeley National Laboratory (LBNL) produced high-quality artifacts to test ColdFlux tools: a RISCV RV32 (Sodor) core and memory, a RISC-V RV64 (Rocket) core, and multithreaded/time-skewed parameterized RISC-V core.

Teams at NIST and MIT Lincoln Laboratory (MITLL) tested circuit simulation and parameter extraction tools. MITLL also provided data on flux trapping events in relation to moat placement.

# III. DEVELOPMENT DECISIONS AND CODE PRACTICE

# A. Development Decisions

To meet budget and time constraints and accommodate the ColdFlux team’s academic nature, some decisions were taken at the start of the project. ColdFlux results are predominantly open-source, so many of these design decisions were influenced by the availability of open-source modules.

• Development would have a strong research component to allow post-graduate student development and to uncover the answers to open questions, such as how to model trapped fluxons in a circuit simulation.

• The cell libraries would be limited to RSFQ as a dcbiased logic family and AQFP as an ac-biased logic family.

• Hardware description language modeling (HDL) would be in Verilog.

Cells would be developed for row-based placement \[7\], with a “standard” cell that supports direct connection to an abutted cell through inductors, complemeted by a “PTL” cell with integrated passive transmission line (PTL) drivers and receivers to enable routing over large distances for automated routing.

It was evident from the results of a preceding seedling project \[7\] that ColdFlux could not simply adapt tools for semiconductor integrated circuit (IC) design but that many new concepts would have to be researched, developed and evaluated.

![](https://cnrs.hal.science/hal-04872216v1/file/images/85e4730730a2eec61449799b8a114cf6ce6e4ba5af2e855a8d9a3e9b8e3799f6.jpg)

Fig. 3. ColdFlux tool flow diagram at the circuit (physical) level.

A more detailed description of the design decisions and the uncertainties facing the development team at the start of the project is given in \[8\].

# B. Code Practice

Management of a project to develop software modules over four continents in an academic environment where postgraduate students commit to two or three years of research and development aligned with a tangible output in terms of a postgraduate thesis, is complex.

We opted for a strategy where tools would be developed as standalone modules, with most tool modules reduced in function to enable one or two developers to develop, code, debug and maintain a module. At the physical level, modules are all compiled as binary files that take inputs as files and command line parameters and write outputs to files. In this way, interfacing modules with each other reduced the complexity of correctly translating input/output files.

Open-source modules are available on platforms such as GitHub, with user manuals and examples supplied for all modules. Internal development notes and reports were kept to document tool development decisions.

Most proof-of-concept modules were developed in Python due to wide familiarity with the language under postgraduate students and the relative ease of implementation. At the physical level, all modules that are resource intensive were coded in $\\mathrm { C } { + } { + }$ or Pascal.

# C. Platforms

The SuperTools program mandated support for the CentOS 7 Linux operating system, so that a modular approach worked well. CentOS 7 and the Linux Kernel 3.10 aged badly towards the end of the program, which complicated tool and library maintenance. The tools work well when compiled on Red Hat Enterprise Linux 8 and 9 or any recent Ubuntu Linux release. It is recommended that open source tools are compiled from source under the most recent version of Ubuntu Linux (22.10 at the time of writing).

The commercial tools developed under ColdFlux are precompiled for Linux (from Kernel 3 and up), Windows 10 and up, and macOS (11 and up, at the time of writing).

# D. Execution

At the start of the project, tools and cell libraries were developed in parallel, so that cells were designed with archaic tools or by hand.

As new tools were phased into the ColdFlux design chain, these were immediately applied to cell library development to allow intra-group feedback and debugging. Towards the end of the project, all tools outside of the project were removed from the cell design process, with the exception of the layout tool KLayout \[9\].

Fabrication runs provided by SuperTools were used to:

• Verify library cell operation and compare against tool predictions.

• Test extraction precision and improve modeling fidelity and tool calibration. • Verify flux trapping analysis assumptions and methods.

The long turnaround time for fabrication runs, along with tight deadlines for the various phases, few chip slots and a project stipulation that fabrication should be used to verify device parameters rather than large scale digital circuits, meant that the completed tool chain could not be applied to a full digital circuit and fabrication cycle. Even so, many digital logic cells, initially designed without the benefit of the ColdFlux tool chain, were included on various chips through the course of the project. Operating margins and other measured parameters provided feedback for future designs and tool development. Without the benefit of data from the fabrication runs, the ColdFlux tool chain would have been considerably less capable.

# IV. RTL SYNTHESIS, ARCHITECTURES AND VERIFICATION

# A. qPALACE Tool Suite Integration and PDK

qPALACE (Physical and Logical Aware Compiler Engine for SFQ logic \[10\]) is a tool suite that receives a high-level design in Verilog HDL (Hardware Description Language) or Berkeley Logic Interchange Format (BLIF) formats and maps it to an SFQ chip. The mapping process is composed of different steps, e.g. synthesis (behavioral and logic synthesis, followed by technology mapping), placement (global and detailed), clock tree synthesis, and routing. In addition, other processes are required within the design flow, e.g. timing characterization, post placement and routing (P&R) timing analysis, design for test (DFT), automatic test pattern generation (ATPG), power analysis, and format converters. Fig. 4 shows the flow of the qPALACE Tool Suite.

The design tools can be implemented independently of each other, each referred to as qTools in this document. The functionality of qPALACE is to connect and incorporate different qTools within a flow. Therefore, given an SFQ technology, qPALACE enables the designer to have a simple and reliable process of mapping an input description to a final SFQ chip, and to generate the required reports, while reserving access to the configuration inputs and generated outputs of each qTool. The list of qTools in the final version of qPALACE released under ColdFlux, with short descriptions, is provided in Table I.

The qPALACE Tool Suite is accompanied by a PDK \[6\], the purpose of which is to provide the most up-to-date information about installation and an extensive user manual for each of the qTools. Moreover, it includes the relation of the qTools to the overall design process and in each section the description of a set of process-related configuration files and examples of how to use each within the appropriate toolset.

# B. High-level and Register Transfer Level (RTL) Synthesis

1. RSFQ: Synthesis and translation of the high-level architecture definition to the gate level are done by qSyn. It consists of two main tools, qYosys and qABC. The qYosys tool is a framework for RSFQ Verilog RTL synthesis. qABC is responsible for gate-level translation and path balancing.

![](https://cnrs.hal.science/hal-04872216v1/file/images/0ef9575d5b4e9f7b3bacaed67980653c3d9b81b1f305c0ea59928c319d58d438.jpg)

Fig. 4. ColdFlux tool flow diagram at system level.

TABLE I NAME AND DESCRIPTION OF EACH QTOOL IN THE QPALACE TOOL SUITE

|     |     |
| --- | --- |
| qTool | Description |
| qLib | Generates the required formats from the input technology library provided by the manufacturer through translation and simulation |
| qYosys | Parses high-level Verilog/BLIF descriptions and behav- ioral synthesis |
| qABC | SFQ specific logic synthesis, mapping and verification |
| converters | blif2bookshelf: converts the BLIF format to the book- shelf, and bookshelf2def: converting the bookshelf format to the Design Exchange Format (DEF). |
| qPlace | Placement and clock-tree synthesis |
| qGDR | Global and detailed routing |
| qSSTA | Statistical static timing analysis |
| qVSim | Post-routing simulation |
| qHold | Fixes hold time violations considering process variation |
| qTV | Timing validation for post routing netlists |
| qPA | Power analysis |
| qFSIM | Fault simulation and test pattern generation |
| qDFT | Fast fault simulation for BIST performance evaluation |

![](https://cnrs.hal.science/hal-04872216v1/file/images/7f84970f9eb8089c927618a49109bcc1bd1f5109b0952b5c6fa6df017c1adec5.jpg)

Fig. 5. The qSyn tool includes several sub-tools such as qYosys and qABC.

The flow for the qSyn tool with its inputs and outputs and associated format is shown in Fig. 5.

The first tool developed for synthesis was SFQmap \[11\]. This novel technology mapping tool provides optimization methods first to minimize the circuit depth and path balancing overhead and then minimize the worst-case stage delay of mapped SFQ circuits. Compared with the state-of-theart technology mappers, the SFQmap reduces the depth and path balancing overhead by an average of $14 %$ and $31 %$ respectively.

We then developed a path balancing technology mapping algorithm \[12\], a new algorithm for generating a mapping solution for a given Boolean network such that the average logic level difference among inputs of each gate in the network is minimized. Path balancing technology mapping is required in SFQ circuits to guarantee the correctness of the operation, and it is beneficial in CMOS circuits to reduce hazard issues. We developed an algorithm for path balancing technology mapping based on dynamic programming that generates optimal solutions for RSFQ circuits with tree structure and acts as an effective heuristic for circuits with general directed acyclic graph structure. Experimental results show that our path balancing technology mapper reduces the balancing overhead by up to 2.7 times and with an average of $21 %$ compared to the state-of-the-art academic technology mappers.

Next, we developed balanced factorization and rewriting algorithms to reduce the path balancing overhead \[13\]. Experimental results on a set of 15 benchmark circuits show that a combination of balanced factorization and rewriting algorithms reduces the path balancing overhead by an average of $63 %$ and area by up to $23 %$ compared to state-of-the-art logic synthesis tools. Solutions were improved by designing a new dynamic programming-based algorithm for technology mapping, where our proposed method decreased the total area, static power consumption, and path balancing overhead of SFQ circuits by large factors \[14\]. Experimental results showed that this algorithm can reduce the circuit area by up to $111 %$ and by $2 6 . 3 %$ on average when compared to state-of-the-art technology mappers. The synthesis output for some of our larger test benches is demonstrated in Table II.

The first column of Table II shows the name of the testbench. The definition file is parsed with $\\mathrm { q Y O S Y S }$ , and then qABC uses the defined technology library to generate a cell level logic, with the total number of logic cells shown in the second column. All our SFQ logic cells are clocked; therefore, a clock tree branch is needed for each logic cell. D flip-flops (DFFs) are used for path balancing to assure that inputs come at the right clock cycle to the clocked gates. The number of DFFs is shown in third column. The numbers of pulse splitters for the data and clock paths are shown in fifth and sixth columns. The seventh column shows the number of Josephson junctions (JJs) needed for circuit design and the last column shows the circuit depth in logic levels. While not affecting the throughput, the circuit depth is important for the latency. If we assume that the number of logic cells are N, the number of path balancing DFFs are P, and the circuit depth is D, by curve fitting, we can conclude,

• Sequential: $\\mathrm { P } = 1 8 8 . 6 \\substack { + 2 . 8 1 2 \\times \\mathrm { N } - 4 5 . 8 2 \\times \\mathrm { D } } .$ ,

• Combinational: $\\mathbf { P } = 1 3 2 . 4 \\substack { + 4 \\times \\mathbf { N } - 6 0 \\times \\mathbf { D } - 0 . 2 8 9 \\times \\mathbf { N } \\times \\mathbf { D } }$ $+ 4 . 6 3 \\times \\mathrm { D } ^ { 2 }$ ,

• Clock Path Splitters $= \\mathrm { N } { + } \\mathrm { P } { - } 1$ ;

It is evident that as depth increases, the number of path balancing DFFs drops at the cost of higher latency.

2. AQFP: Earlier work on developing an AQFP RTLto-GDS top-down flow to assist in the implementation of adiabatic microprocessors is described in \[15\]. It is based on a customized Cadence environment using a 4-phase AQFP cell library implemented in the Japanese high-speed standard process (HSTP) available at the National Institute of Advanced Industrial Science and Technology (AIST) \[16\]. The design environment is composed of HDL gate-level models with dynamic timing verification \[17\], rudimentary combinational logic synthesis flow based on Yosys \[18\], and a physical synthesis flow using a genetic algorithm-based place and route \[19\], \[20\]. The largest successfully operating circuit using a mix of both manual design and the aforementioned tools was a 4-bit adiabatic superconductor microprocessor comprising over $2 0 \\mathrm { k }$ JJs with execution components operating up to $2 . 5 \\mathrm { G H z }$ \[21\]. To move beyond this scale and achieve a more automated flow, improvement to the design environment was necessary.

In the SuperTools program, the logic synthesis flow has been improved to take advantage of majority logic and the optimization of buffer and splitter insertion \[22\], \[23\]. This was a key improvement as AQFP logic natively operates on majority logic primitives, and it has been shown that circuits expressed in majority logic can yield better qualityof-results, particularly for arithmetic circuits \[24\]. Majority optimization alone has resulted in up to $60 %$ improvement in circuit area and delay in many benchmarks including the ISCAS’85 benchmarks.

Further, the genetic algorithm-based place and route flows developed before SuperTools were generally extremely slow and had very limited circuit scale capacity. This has been much improved using more analytical approaches in \[25\], \[26\] as part of the SuperTools program. Circuit benchmarks that would typically need more than a day to complete are now able to converge to a better quality of results in a matter of a few to several minutes. The timing-aware placement done at both the global-level and detailed level by taking into account the clock skew accumulated along the meandering powerclock networks has been shown to increase the maximum operating frequencies by up to $40 %$ with a negligible increase in wirelength $( 1 % )$ \[26\].

TABLE II QPALACE GATE-LEVEL SYNTHESIS RESULTS

|     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Circuit Name | Logic Cells | DFFs | Latches | Logic Splitters | Clock Splitters | Total Cells | JJs | Max Depth |
| KSA-32bit | 526 | 455 | 0 | 489 | 980 | 2,450 | 18,278 | 11 |
| CGRA2Core | 165,666 | 6,768 | 53,787 | 231,675 | 517,138 | 3,611,307 | 24 |  |
| Counter128 | 1171 | 2350 | 128 | 1133 | 3,648 | 8,430 | 59,925 | 13 |
| Integer\_divider8 | 3,679 | 4,137 | 0 | 3,221 | 7,815 | 18,852 | 136,923 | 41 |
| EPFL\_Log2 | 62,995 | 230,818 | 0 53,617 | 293,812 | 641,242 | 4,391,301 | 212 |  |
| EPFL\_Mult | 78,827 | 136,587 | 0 | 66,256 | 215,413 | 497,083 | 3,496,507 | 99 |
| EPFL\_Divider | 148,230 | 671,999 | 0 | 125,276 | 820,228 | 1,765,733 | 12,027,387 | 631 |
| C6288 | 28,993 | 32,981 | 0 | 25,136 | 87,109 | 149,083 | 1,079,909 | 64 |
| C7552 | 1,822 | 3,179 | 0 | 1,433 | 5,000 | 11,444 | 80,922 | 21 |
| Mult-16bit | 2936 | 4,556 | 0 | 2445 | 7,491 | 17428 | 122,811 | 39 |
| RISCV-32bit1 | 126,931 | 253,406 | 9,644 | 114,308 | 389,980 | 894,269 | 6,341,284 | 25 |
| RISCV-32bit2 | 57,919 | 179,826 | 2,732 | 49,678 | 240,476 | 530,631 | 3,669,260 | 52 |
| RISCV-32bit-Sodor3 | 49,515 | 108,950 | 2,503 | 41,558 | 159,825 | 361,209 | 2,537,923 | 35 |
| RISCV-64bit-Rocket4 | 145,707 | 463,234 | 4,562 | 125,698 | 613,502 | 1,352,703 | 9,338,053 | 62 |

1Synthesized for depth efficiency from Py RTL python library with memory masked (black boxed). 2Synthesized for area efficiency from Py RTL python library with memory masked (black boxed). 3The 32-bit Sodor core RISCV CPU. 4The 64-bit Rocket core RISCV CPU.

Lastly, the AQFP synthesis approaches before SuperTools only considered the realization of combinational logic. In the SuperTools program, we developed a sequential logic synthesis methodology based on the development of the quantum-fluxparametron latch (QFPL) which can be used as an NDRO (non-destructive-read-out) to serve as the architectural state registers of any given sequential logic circuit from finite-state machines (FSMs) to pipelined datapaths \[27\]. The methodology has been successfully applied to N-bit counters (up to 32-bit) as well as a 16-bit MIPS microprocessor and has been integrated into the ColdFlux suite of AQFP top-down tools. It has also revealed further directions in buffer reduction by as much as $7 5 %$ by taking advantage of the operating principles of the NDRO.

# C. RTL Simulation and Verification

Design verification is a critical part of the chip design process. The main purpose of design verification is to ensure the final design meets all the functional and performance requirements as stated in the system specifications. Complementary metal-oxide-semiconductor (CMOS) technologies have a robust set of tools and technologies for the verification of CMOS circuits. Before SuperTools, the SFQ design process lacked the verification frameworks necessary for it to grow into a viable alternative to CMOS technology \[28\]–\[31\].

Under the ColdFlux project we developed and delivered a suite of verification frameworks for SFQ technology, namely qEC, qMC, VeriSFQ, and ${ \\displaystyle { \\mathrm { q V S I M } } }$ . These frameworks rely on simulation, formal, and semi-formal verification methodologies. More precisely, qEC is a logical equivalence checking (LEC) framework for SCE \[28\], \[32\]. Our LEC framework is compatible with existing CMOS technologies as well as able to check unique features of SCE.

qMC is based on model checking (MC) using formal properties defined for SFQ design functionality \[33\]. qMC constructs a SystemVerilog testbench using formal assertions to verify the SFQ-specific properties of a circuit. It then produces system correctness results using model checking. qMC is built on top of the already established back-end verification engines for MC of CMOS circuits, namely Yosys-SMTBMC and EBMC.

VeriSFQ is a semi-formal verification framework for SFQ circuits based on the Universal Verification Methodology (UVM) \[29\]. VeriSFQ is a tool for SFQ logic circuit and gatelevel characteristics such as fanout, path balancing, gate-level pipeline, and input-to-output delay verification. Following that, we introduced qCG, our machine learning-based UVMcompliant coverage-directed test generation (CDG) verification engine. qCG’s verification engine learns to improve the quality of results by reducing verification time and increasing coverage. To ensure the pulse integrity of clock signals, SFQ fanout, and path balancing features, embedded datapath, and coverage meters are integrated into $\\mathsf { q C G }$ .

Lastly, ${ \\displaystyle { \\mathrm { q V S I M } } }$ is a simulation-based post-layout verification framework utilizing a test pattern generation engine. It creates valid test benches by sampling millions of points drawn from a large valid space generated from a satisfiability modulo theory (SMT) formula. $\\mathsf { q V S I M }$ estimates a suitable frequency for circuit operation by deploying a static timing analyzer and produces golden results for the evaluation of circuit operation.

# D. Datapath Synthesis and Architectural Optimization

We designed the register file, HiPerRF \[34\], based on the High Capacity Destructive ReadOut (HC-DRO) cells \[35\]. While using the DRO-based design, we still keep the nondestructive property of the register file. We also implemented a RISC-V simulator to evaluate our design under the micro-architectural scope while considering the gate-level pipeline. Although HC-DRO has a different data representation, HiPerRF has corresponding translation circuits so that it can be used in any traditional CPU design without modification. HiPerRF reduced the $\\mathrm { J J }$ count by $5 6 . 1 %$ and the static power consumption by $4 6 . 2 %$ compared with an NDRO-based register file design.

# V. ANALOG DESIGN AND LAYOUT SYNTHESIS

# A. Electrical Simulation Engine

1. Existing simulation engines: Electrical simulation engines were arguably the most mature tools for SCE circuit analysis at the start of SuperTools. Where standard SPICE (Simulation Program with Integrated Circuit Emphasis) engines lack support for the Josephson junction (JJ), a number of JJ-capable simulators exist. Some of these, such as COMPASS \[36\], \[37\] are not available anymore. PSCAN \[38\], \[39\] has been available since 1991 and uses a modified nodal phase method. It supports the microscopic tunneling model as one option for JJ simulation. PSCAN only supported inductive coupling in two-inductor transformers and could thus not model inductors coupled to multiple other inductors – an essential requirement for the analysis of circuits such as AQFP gates. This shortcoming was addressed when PSCAN was rewritten in Python and released as open-source software PSCAN2 \[40\]. Although PSCAN2 is a powerful simulation engine that runs more than an order of magnitude faster than PSCAN, it is not widely used, probably because of the lack of user manuals or example sets, and it uses dimensionless units which slightly complicates the mapping of parameter values.

The most popular electrical simulators for SCE electronics have intrinsic support for the resistively and capacitively shunted junction (RCSJ) model of the Josephson junction \[41\], \[42\]. JSPICE3 \[43\] and its direct successor, WRspice \[44\], use an intrinsic RCSJ model. WRspice supports a standard piecewise-linear model, an analytic exponentially derived approximation, and a fifth-order polynomial expansion model for quasiparticle resistance. WRspice was a commercial simulator but was released as open-source software when its creator, Dr Stephen Whiteley, joined Synopsys under the SuperTools program where he helped transfer JJ model support to the powerful Hspice simulation engine.

JSIM \[45\] is a lightweight voltage-based simulator for both analog and digital SCE simulation. It was designed to operate on systems without large random access memory, which limits efficiency. It is also limited to passive circuit elements and the Josephson junction (through to the RCSJ model) with a piecewise-linear quasiparticle resistance. A modified version that includes limited thermal noise analysis support was released as JSIM n \[46\], but requires a script running under Linux to convert a noiseless simulation deck into one with Johnson (thermal) noise included.

2. JoSIM: The Josephson simulator (JoSIM) \[47\], \[48\] was conceived under the ColdFlux project as a simulation engine that would exploit modern coding methods for improved speed and larger circuit support (with an initial aim of one million circuit components) than existing superconductor circuit simulators.

At its core, JoSIM is set apart from other simulators by the provision for two analysis modes for the solution of linear circuit equations: a modified nodal voltage analysis (MNVA) mode, such as that used in traditional SPICE engines, and a modified nodal phase analysis (MNPA) mode. The two modes require different modified nodal analysis (MNA) stamps.

JoSIM includes intrinsic support for noise and has an Application Programming Interface (API) through which tool modules such as margin analyzers and optimizers can access JoSIM functionality.

With a $\\mathrm { C } { + } { + }$ implementation, JoSIM runs on Windows, Linux and macOS and exceeds the SuperTools goal for simulation size by an order of magnitude: at the time of writing it easily handles 100 million components – the typical component count for a circuit with 10 million JJs – on a desktop computer with $1 2 8 \ \\mathrm { G B }$ of RAM.

Finally, the support of phase sources in phase mode allows a circuit designer to model flux trapping in compact simulation models of SCE circuits, something that was not possible with any known tools at the start of the SuperTools programme.

We have used JoSIM to do bit-error rate analysis \[49\], while SuperTools Test and Evaluation teams have used JoSIM to analyze SQUID arrays \[50\].

The final JoSIM version produced for the SuperTools program is available on GitHub \[51\].

# B. Layout Synthesis

Layout synthesis methods were developed to define circuit layouts as scripts with the aid of Python-based parameterized cells (PCells), with layout-versus-schematic (LVS) verification baked into the synthesis process. The tool, SPiRA \[52\], which is available as open-source software \[53\], was developed in Python. For version 2.1 of the ColdFlux RSFQ cell library, every cell was described as a Python script for SPiRA so that it could be synthesized directly from the script for a given set of layout parameters without the need to ship a layout artwork file such as GDS.

Layout synthesis became less important as a stronger LVS tool, InductEx-LVS, matured towards the end of ColdFlux.

# C. JOINUS: JOsephson INterface Utility Software

We developed JOINUS \[54\] as a Graphic User Interface to integrate the simulation engines and the layout synthesis environment. JOINUS can read circuit netlists, simulate them with several engines, add noise, draw I-V curves, calculate bit error rate for bias, temperature, and frequency and embed different add-ons. It was designed to embed some software that are needed to perform SFQ simulations in a single tool, mostly for beginners with circuits of limited complexity in a first step. JOINUS integrates a netlist editor with highlighting features and syntax analysis to recognize a range of usual errors. It has its own margin and yield simulation routines that rely on algorithms calling engines like JoSIM to assess when digital circuits work or not. It can also automatically add thermal noise to resistive elements for simulations. It has its own integrated plotting tool that can show the time domain, frequency domain, and margin analysis. It is also possible to call InductEx \[55\]–\[58\] to extract netlist parameters once the routine loads the corresponding layout and technology files and to back-annotate netlists once extraction is done and edit the GDS file by calling KLayout software. By integrating all the most used tools during a design sequence, JOINUS simplifies the learning curve for new entrants into the field of superconductor digital electronics.

# D. Process Design Kit (PDK)

A process design kit was developed that contains the ColdFlux RSFQ and AQFP cell libraries and the setup files for all the tools that operate on the MITLL SFQ5ee process.

A comprehensive single volume document \[6\] was compiled (and kept updated) to form part of the PDK. It serves as a manual to guide the design and operation of the ColdFlux PDK for the MITLL SFQ5ee process. The manual is divided into sections that describe each tool within the overall PDK superstructure. It provides the current information about these tools and their relation to the overall design process. In addition, this manual provides in each section a set of process-related configuration files and examples of how to use each within the appropriate toolset.

The tools included are InductEx (and its engines), JoSIM, WRSpice and Xic (used in the design chain before JoSIM and the KLayout environment were ready), AQFPTX, qPALACE, and SPiRA, qIDE, qSynthesizer, and FLOOXS. Each section begins with an introduction section, configuration files, prerequisite libraries or packages, and program execution instructions. Some sections include examples of command line instructions, synthesized and mapped circuits, and waveforms for correct functionality of the circuits.

# VI. PHYSICAL DESIGN AND TEST

# A. Place-and-Route and Clock Tree Synthesis and Routing

Conventional place-and-route algorithms and tools matured over the years for CMOS technology, cannot be deployed directly for SFQ circuits. Besides general similarities between the placement process for CMOS and SFQ technologies, new tools are required that use algorithms that take into account specific constraints of superconductor digital circuits \[59\]. We developed such tools under ColdFlux.

To target splitter delays, we first designed a novel clock tree synthesis algorithm that results in a fully-balanced clock tree structure, i.e. a placement solution with an identical number of clock splitters from the clock source to all the sink nodes. Moreover, overlaps among the clock splitters and placement blockages are removed by deploying a mixed integer linear programming (MILP) based algorithm that minimizes the clock skew simultaneously. To address the imbalanced topologies, a new version of the clock tree synthesis algorithm was presented that reduces the clock skew and the number of clock splitters in the clock network by $56 %$ and $37 %$ , respectively, compared with a fully balanced clock tree solution \[59\].

We extended the clock tree synthesis algorithm and developed a low-cost, timing uncertainty-aware synchronous clock tree topology generation algorithm for SFQ logic circuits \[60\]. The proposed method considers the criticality of the data paths in terms of timing slacks as well as the total wirelength of the clock tree and generates a (height) balanced binary clock tree using a bottom-up approach and an integer linear programming (ILP) formulation. The statistical timing analysis results for ten benchmark circuits show that the proposed method improves the total wirelength and the total negative hold slack by $4 . 2 %$ and $6 4 . 6 %$ , respectively, on average, compared with a state-of-the-art wirelength-driven balanced topology generation approach.

We developed a novel clustering-based placement algorithm for the SFQ logic circuits \[7\], \[61\], following a balanced topology generation approach. In these circuits, nearly all cells receive a clock signal, and a placement algorithm that ignores the clock routing cost will not produce high-quality solutions. Our approach addresses this issue by minimizing the signal nets’ total wirelength and the clock routing area overhead simultaneously. Furthermore, constructing a perfect H-tree in SFQ logic circuits is not a viable solution due to the resulting very high routing overhead and the infeasibility of building exact zero-skew clock routing trees. Instead, a hybrid clock tree must be used whereby higher levels of the clock tree (i.e., those closer to the clock source) are based on Htree construction whereas lower levels of the clock tree follow a linear (i.e., chain-like) structure. Our approach can reduce the overall half-perimeter wirelength by $15 %$ and area by $8 %$ compared with state-of-the-art techniques.

We also presented a dual-clock architecture for realizing RSFQ circuits that removes all path balancing DFFs, resulting in a huge reduction in total area, node and Josephson junction count, and power consumption. This type of architecture is called dual clock architecture since it requires two types of clock. One is called the slow clock. It resets the state of the control cells. The other is the fast clock for cell operation. We insert two levels of cells in the original circuit as control cells: one level (called the repeat band) uses NDRO cells to capture the input signal every slow clock and to repeat that signal during the slow clock period; the other level (called mask band) uses AND cells to capture the output signal when the slow clock signal arrives. By repeating the input signal, we can remove all the path balancing DFFs in the circuit. The drawback is a degradation of the peak throughput of the circuit, which can be overcome by performing partial path balancing in the circuit \[62\]. The post placement and routing result of qPALACE is shown in Table III.

Furthermore we extended the dual clock method in the synthesis of sequential circuit. Except for the primary inputs, we also insert mask and repeat bands in the state output and input of the sequential loop. We also designed another architecture called multi-threading architecture to capture the input signal and release the output signal in parallel. It contains a scheduler to apply parallel input signal into the circuit in serial and another scheduler to capture output sequence and release them in parallel \[63\].

Furthermore, we developed TDP-ADMM \[64\], a novel timing-driven global placement approach utilizing the alternating direction method of multipliers (ADMM) targeting superconductor electronic circuits. TDP-ADMM models the placement problem as an optimization problem with constraints on the maximum wirelength delay of timing-critical paths and employs the ADMM algorithm to decompose the problem into two sub-problems, one minimizing the total wirelength of the circuit and the other minimizing the delay of timing-critical paths of the circuit. An iterative process generates a placement solution that simultaneously minimizes the total wirelength and satisfies the setup time constraints. Compared to a state-of-the-art academic global placement tool, TDP-ADMM improves the worst and total negative slack for seven SFQ benchmark circuits by an average of $26 %$ and $44 %$ , respectively, with an average overhead of $1 . 9 8 %$ in terms of total wirelength.

TABLE IIIQPALACE POST PLACEMENT AND ROUTING RESULTS

|     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
| Circuit Name | Number of Logic Cells | Number of Splitters | Circuit Depth | Clock Period (ps) | Power Consumption (mW) | Area (mm2) |
| C432 | 1,395 | 2,644 | 18 | 160 | 15.0 | 48.6 |
| C499 | 586 | 1,262 | 10 | 120 | 6.7 | 22.2 |
| Counter64 | 401 | 2,448 | 23 | 163 | 14.5 | 50.1 |
| Divider4 | 479 | 754 | 11 | 103 | 4.8 | 17.8 |
| Divider8 | 7,832 | 11,412 | 41 | 252.9 | 73.5 | 245.7 |
| KSA32 | 981 | 1,512 | 11 | 148 | 9.7 | 37.6 |
| Mult8 | 1,438 | 2,485 | 39 | 115 | 14.3 | 47.5 |
| S526 | 451 | 697 | 26 | 81 | 4.4 | 15.7 |
| Wallace\_tree Mult\_32bits | 17,074 | 41,790 | 41 | 377 | 213.5 | 550.4 |

1. Advanced clocking: We also developed an advanced multi-phase clocking methodology for reducing the number of required path balancing buffers, while enabling multi-threaded computation \[65\]. Gate-level clock-phase assignments can exploit the differing arrival times of different clock phases to remove the necessity of some path balancing buffers in designs. Our developed ILP searches for the optimal clock phase assignment to each gate for a given number of clock phases. Compared to fully path balanced approaches, our method on average reduces path balancing buffer insertion by $5 5 . 5 %$ for two clock phases and up to $9 5 . 5 %$ for ten clock phases. Post clock tree synthesis, and place-and-route results show that the decrease in registers yields a decrease in total gate area by $4 0 . 6 %$ and clock tree wire length by $5 4 . 9 %$ with two clock phases, and by $6 9 . 6 %$ and $6 9 . 8 %$ with ten clock phases, respectively. In addition to having lower overhead, a key benefit of our approach is that it requires no fast clock. In particular, the clock frequency of the proposed multi-phased clocks is the same as the throughput of the circuit, avoiding the need to synthesize and route a high-speed clock.

2. Clocking AQFP: AQFP circuits are generally clocked by a 4-phase clock network distributed in a meandering structure comprising 2 ac lines and a dc line \[16\]. The 2 ac lines provide 2 sinusoidal excitation currents in quadrature and when combined with the dc offset provided from the dc line, 4 distinct clock phases are generated to provide a powerclock to all AQFP logic cells. One of the key limitations of this clocking approach is that data propagation is limited to only 4 levels of logic per clock cycle (1 logic gate per phase). This ultimately results in very large latencies in terms of clock cycles for deep levels of logic. To overcome this limitation, recent efforts on low-latency clocking methods have been developed, namely: delay-line clocking \[66\] and powerdividing clocking \[67\]. Both approaches exploit the fact that the AQFP is intrinsically a relatively fast switching primitive with a propagation delay on the order of a few picoseconds, which is very short compared to the much longer excitation clock phase period of $5 0 \\mathrm { p s }$ in conventional 4-phase clocking at $5 \\operatorname { G H z }$ . In low-latency clocking, the effective clock phases operate closer to the intrinsic delay of the AQFP. These shorter clock phases are generated through microwave delay lines inserted between logic rows \[66\] or provided directly from onchip power dividers \[67\]. In principle, the AQFP circuits using these approaches still benefit from the same extremely lowenergy switching dissipation because the operating frequency still remains the same.


Reduction of buffering by the aforementioned low-latency clocking approaches was also investigated \[68\]. Because these approaches effectively create many (more than four) phases per clock cycle, for a given data launching clock phase there are a number of suitable data capturing clock phases. It is thus not necessary to buffer data along every phase. We investigated latency and buffer reduction for a number of benchmark circuits including adders, multipliers, decoders, and shifterrotators of varying data word sizes up to 64-bit. We compared the latency, buffer usage, and JJ usage for these benchmarks for clock networks with 4, 8, 12, 16 and 20 phases. When the number of clock phases in a single cycle increases $x$ times, we saw that both the latency and buffer usage decrease by about $x$ times in sufficiently large circuits.

Moving forward, it would be necessary to conduct a detailed timing analysis combined with accurate modeling of data signal propagation. Such a timing analysis would allow designers to determine what is the maximum number of clock phases per cycle that can be applied to a given circuit. Additionally, more investigation is needed to physically realize the low-latency clocking approaches at chip scale. Initial work on a global microwave H-tree clock distribution network with delay-line clocking applied to the local circuits has been done in \[69\], but has yet to be shown operating for large circuits.

Recent progress in routing optimization has also been made outside of SuperTools \[70\].

# B. Power Analysis Tool

Under ColdFlux we developed a simulation-based power analysis tool that caters to both RSFQ and AQFP circuits. The tool’s workflow commences with a cell power characterization stage, wherein we measure the power behavior of each logic cell, buffer, and splitter under various applied input patterns using JoSim, our circuit simulator of choice. The resulting power data is then stored in a comprehensive power characterization table, encompassing both dynamic and static power consumption values for each input pattern. Next, for a given SFQ circuit, we estimate the circuit’s power consumption utilizing a Monte-Carlo method as proposed in \[71\]. In each iteration, we generate a random primary input pattern and perform logic simulations to derive corresponding input patterns for each cell within the circuit. By referring to the power characterization table, we can determine the power consumption value for each cell and sum up the individual power consumption of all cells in the netlist, including logic cells, buffers, and splitters. The power consumption data for the circuit in this iteration is collected in a list. For subsequent iterations, we generate new test patterns, updating the power consumption data set. During these iterations, we keep track of the mean and standard deviation of the circuit’s power consumption based on the applied input patterns. The iteration process continues until the power consumption data set converges, signifying that further iterations are no longer necessary. Once convergence is achieved, the process terminates, and we report the circuit’s power consumption as the final result. This simulation-based power analysis tool provides an efficient and reliable means to estimate the power consumption of both RSFQ and AQFP circuits, significantly enhancing our understanding and enabling the optimization of SFQ circuits’ energy efficiency.

# C. Fault Simulation, Test Pattern Generation and Built-InSelf-Test-Tools

We developed a new clean-slate method to derive fault models from many simulation results \[72\]. We first select each logic cell in the given cell library logic cells – AND, XOR, DFF, INV (NOT), OR – as the cell under study (CUS). For each CUS, we create many netlists by using each logic cell in the library as the driver of a CUS input and each logic cell in the library as the load on the CUS output. Further, for each netlist obtained above, which we call a CUT, we also consider another version where we insert a splitter between the driver cell and the CUS. Since we worked with five logic cells, this approach creates a total of 250 CUT netlists.

For each CUT netlist described above, Monte Carlo sampling is performed to apply process variations to the critical current of JJ, resistance, and inductance, to obtain many versions of each CUT. This approach yields a total of 100,000 versions of CUT netlists. Each CUT is then simulated for a comprehensive set of patterns to identify the netlists where one or more logic errors are observed at the CUS output.

We developed and used Inductive Fault Model Extraction (IFME), an inductive method that analyzes a small number of failing CUTs to analyze the logic errors and identify the root cause. The method identifies all other CUT netlists that exhibit identical combinations of logic errors and root causes and catalog the associate failure as a fault type. For RSFQ cells, our method catalogs fault models for more than $9 9 %$ of failing cases and develops completely new fault models – overflow, pulse-escape, and pattern-sensitive – in addition to the more usual stuck-at faults \[72\].

Cells are then characterized under process variations to identify delay excitation conditions, sensitization conditions, and conditions for propagation of the logic errors caused by process variations. We addressed several radically new phenomena in RSFQ technology, especially the existence of single-pattern delay tests and the need to propagate delayed values via multiple pipeline stages \[73\], \[74\]. For this we developed a completely new ATPG paradigm that utilizes these new phenomena to select target delay sub-paths and generate test patterns that are guaranteed to excite the worst-case delay along each target delay sub-path.

Setup time was defined based on the probability of causing a logic error and develop a new timing analysis method that allows larger increases in clock-to-Q delay, i.e., timing bleed, whenever the data input arrives late \[75\], \[76\]. Conventional setup time was defined as where the increment in clock-to-Q delay is lower than $10 %$ , so that there is low probability that a logic error happens in the node under test. We also defined the soft setup time as the point where the cell starts to experience a larger than normal clock-to-Q delay, while hard setup time was defined as the point where the cell generates a logic error and the circuit has a high probability of failure. Taking timing bleed into consideration, we developed a method for selecting path delay faults by identifying the subset of paths for which the delay can exceed the clock period under the main cause of delay faults for RSFQ, namely extreme process variations. We showed that this dramatically reduces the number of delay tests required due to the characteristics of gate-level pipelined design, a necessary requirement for RSFQ. We also extended our method to be the first ATPG to generate tests for RSFQspecific static fault models \[77\]. Experiment results show we can detect more than $98 %$ of the faults with less than 100 patterns \[77\].

Based on the fault model we developed above, We developed our built-in self-test/design-for-testability (BIST/DFT) method that enables high-quality testing of RSFQ logic. We first identified the test requirements for RSFQ logic by analyzing every aspect of RSFQ testing, especially by identifying the barriers to achieving high coverage of static and delay faults, challenges in terms of special test application requirements, causes of high test data volume (which impacts test time and cost), and the limitations of the external test equipment. In particular, we showed that the key requirements of DFT for RSFQ pertain to interfacing with much slower external test equipment and the achievement of high fault coverage for logic blocks with feedback as well as long cascades of non-feedback blocks. (Interestingly, special characteristics of RSFQ one-pattern delay testability and fine-grained pipelining make delay testing a much smaller challenge for RSFQ relative to CMOS.)

We designed our new scan DFT approach to address the above challenges. Due to the unique characteristics of RSFQ logic, the basic principle behind our scan design for RSFQ is unique: it does not use the multiplexer-based scan cells used in most CMOS designs (which are predominantly flipflop based), nor does it use the level-sensitive scan design (LSSD; developed for latch-based designs). Also, our scan design controls scan testing in new ways. We present our scan DFT design top-down and demonstrate its correctness via extensive simulations.

Based on the scan chain designed above, we designed a scan-based BIST structure by further extending our scan chain design by integrating PRPG (pseudo-random pattern generator) and SISR (single input signature register) into our scan chain design to enable at-speed test for the chip under test \[78\].

In order to evaluate the performance of BIST and DFT of the circuits, we emulate the circuit of a random pattern generator and generate K random patterns. Then, we apply each random pattern to the circuit to perform fault simulation to see the coverage of the pattern set we generated. Finally, we emulate the behavior of single input signature compressor and extract the compressed result from the compressor to check the coverage of given pattern set.

We developed $\\mathrm { \ q T V }$ to validate the circuit via JoSIM simulation. For a cell, the parameter values used by our timing analysis tool do not capture all the details when the cell works in a large circuit. Hence, $\\mathrm { \ q T V }$ constructs JoSIM simulation script based on the post-routing netlist and simulates it using JoSIM. Finally, qTV performs logic simulation to generate the golden result and uses it to check the JoSIM simulation results.

For instances where very large circuits result in long simulation runtimes, we divide the circuit into small test windows as showed in \[79\]. Each test window is then simulated in a topological flow to validate the functional correctness of given circuit.

# D. Timing Analysis

We developed TimEx \[80\] to extract timing models for dcbiased RSFQ and ERSFQ cells from JoSIM electrical simulations. For this, we developed the concept of flux signatures to identify every possible state – including error states – of a logic circuit. Version 2.05 (May 2020) of TimEx is available as open-source software \[81\].

We furthermore developed different methods to efficiently find the conditional probability density function (PDF) of the minimum workable clock period of SFQ circuits in view of manufacturing-induced process variations and present qSSTA, a statistical static timing analysis tool targeting SFQ circuits \[82\], \[83\]. Following a grid-based correlation model, qSSTA represents the spatial correlation of SFQ gates at different positions with respect to process parameters. By approximating the timing characteristics of SFQ gates in a linear model, qSSTA can estimate the clock period as a normal random variable. Furthermore, process variations that generally result in extra delays in CMOS circuits can result in functional errors in SFQ circuits. qSSTA derives the closed form of the conditional PDF of the clock period under the scenario where all SFQ gates in the circuit work correctly. Compared to Monte Carlo simulations on look-up tables, experimental results show that the average percentage errors are $0 . 8 9 %$ for the mean values, $8 . 0 4 %$ for the standard deviation, and $0 . 6 1 %$ for the 98-percentile point, whereas the runtime of qSSTA is $83 %$ faster on average.

In the case of timing characterization for AQFP logic cells, a tool called AQFPTX (Adiabatic Quantum-Flux-Parametron Timing eXtraction) is used \[84\]. The adiabatic switching of AQFP logic cells means there are no clear, abrupt switching events typically used in other gate-level characterization approaches. A first attempt in the special treatment of this unique timing characteristic was started in \[85\] which used custom non-industry standard timing definitions. In the SuperTools program, the ColdFlux team adopted industry standard timing parameters to better align with the overall top-down design flow through the development of AQFPTX. Because the logic cells are adiabatic, the timing definitions are all clock frequency dependent, thus a set of timing parameters are provided for a number of clock frequencies with $5 \\mathrm { G H z }$ being the nominal standard. An SDF (standard delay format) file is generated after the timing characterization is finished. This SDF file can then be used in conjunction with a digital simulation tool that can run a gate-level simulation of an AQFP circuit via HDL modeling of logic gates used in the circuit \[17\]. The modular nature of AQFPTX also makes it easy to support other standard or custom timing information formats in the future. The tool is available through the ColdFlux repository as AQFPTX v1.3 \[6\].

# E. Cell Optimization

We developed qCS, a standalone cell-level optimization tool, to analyze and optimize component values of superconductor-based cells such as RSFQ and AQFP using a graphical user interface. The tool supports the JSIM and JoSIM circuit simulators.

${ \\mathfrak { q C S } }$ has built-in capabilities such as critical margin calculation, parametric yield analysis, and critical margin range optimization. The tool utilizes a hybrid cell optimization methodology (ANPS-FW) \[86\], \[87\] employing the Automatic Niching Particle Swarm Optimization (ANPSO) and Fireworks Algorithm (FWA). Thus, its balanced characteristics of exploration and exploitation can increase the chances of finding better cell design values. During the optimization process, the tool is also capable of restarting the optimization while using the best result as an initial point. Its novel centeringfavored margin calculation as an objective function utilizes both lower- and upper-bound margin sides to provide robust solutions against process variations.

The tool generates detailed output files for the analysis. Each session can be exported and imported. The generated files are independent of the operating system. Thus, the files initially exported on a system with Windows be imported to a system with CentOS 7 and vice versa.

We also implemented a Distance-to-Failure-Maximization (DTFM) optimization method \[88\] in JoSIM-Tools as one of three optimizers available in the ColdFlux tool suite. A Center-of-Gravity method was implemented in a standalone tool, Optimum, that was still only used in-house by the time that ColdFlux was completed.

![](https://cnrs.hal.science/hal-04872216v1/file/images/d2c0d1b80acd54f4465f6cc9746bb3b089afa52dc66a28e403ee7f845893824c.jpg)

Fig. 6. FLOOPS generated finite element mesh for SCE process flow.

# VII. TECHNOLOGY CAD AND CELL LIBRARY DESIGN

# A. Process and Device Modeling

The Florida Object-Oriented Superconductor Simulator (FLOOSS) was developed to meet the specific needs of SCE. The FLOOSS simulator was developed to augment the existing Florida Object-Oriented Process Simulator (FLOOPS) and Florida Object-Oriented Device Simulator (FLOODS). At the start of the SuperTools project, no coupled process and device simulator existed for the SCE. To start, a process simulator containing process steps unique to SCE had to be developed \[89\]. A device simulation approach also had to be developed based on the physics of JJ devices.

FLOOPS/FLOOSS solves the moving boundary problem using the levelset method (LSM). In an LSM simulation, a boundary representing the initial surface is propagated using a physics-based velocity function. A finite element mesh is generated once the boundary has propagated for the specified amount of time. Many thin film processing steps utilized in semiconductor processing are utilized in SCE, such as, $\\mathrm { S i O \_ { 2 } }$ deposition and etching, chemical mechanical polishing (CMP), and niobium and aluminum sputtering. Process steps with existing semiconductor models were adapted for SCE. Novel processing steps had to be created from scratch, such as metal anodization and aluminum metal oxidation. An example of an SCE process flow simulation is shown in Fig. 6. The process simulator itself could be used as a stand-alone tool for investigating the geometric properties of SCE thin film process steps, or the finite element mesh it produces can be used in the FLOODS/FLOOSS tool.

Two approaches are taken to simulate JJ electrical properties in FLOODS/FLOOSS. The first is a semi-classical approach that models the room temperature resistance of a JJ similar to the room temperature measurements made on JJs. The semiclassical approach directly couples to the process simulator since it extracts conductance from a device scale finite element mesh \[90\], \[91\]. Barrier layer thickness computed by the process simulator is used in device simulation to compute a local conductivity from the low voltage ohmic tunneling condition. The simplicity of this approach enables the large-scale statistical simulation of thousands of JJs to investigate variability. The second approach is a direct atomistic ab initio simulation using the Bogoliubov-de Gennes (BdG) Hamiltonian \[92\], \[93\]. The BdG module simulates the superconducting properties of an arbitrary junction type on a finite element grid, where the nodes represent atomic positions. Insulators are modeled using a spatially defined barrier height parameter, ferromagnetic layers are simulated using a magnetization parameter, and normal metals are simulated as normal regions with an absence of barrier height and magnetization. Current-phase relationships are primarily computed, and voltage can be applied to the system using a spatial chemical potential field. The drawback of the BdG solution method is that simulation resources grow rapidly with the size of the physical region, which limits structures that can be simulated on a typical personal computer to a few hundred atoms.

![](https://cnrs.hal.science/hal-04872216v1/file/images/1ff838346b3225214b2f4455514c29a45091ef9573542c06ffbc84ddf15745d9.jpg)

Fig. 7. A basic RSFQ D flip-flop with input phase sources and output load.

# B. Parameterized Cell Libraries

1. RSFQ: At the start of SuperTools, a formalized design method for RSFQ circuits had not been published yet. Experienced circuit designers could assemble a circuit schematic from SQUID loops and use phase concepts to estimate working parameter values, but students or engineers new to the field could not study such methods as circuit theory from the publicly available literature.

Under ColdFlux we formalized the design process for RSFQ circuits through the use of circuit equations in the phase domain \[94\], \[95\] and applied this to cell library development \[94\].

We showed that circuit component values – such as those of a basic RSFQ D flip-flop (DFF) shown in Fig. 7 – can be described entirely in terms of parameterized equations, with the design steps detailed in \[96\].

The parameterized cell can now be adjusted for any required standard critical current $I \_ { C }$ (which was chosen as $2 5 0 \\mu \\mathrm { A }$ for the ColdFlux cell library). For example the RSFQ DFF equations \[96\] for arbitrary values of the Stewart-McCumber parameter $\\beta \_ { C }$ , critical current $I \_ { C }$ , and bias current fraction $a$ (which was chosen as 0.7 for the ColdFlux cell library), and with junction capacitance $C$ scaled for $I \_ { C }$ , are:

![](https://cnrs.hal.science/hal-04872216v1/file/images/ad57a4f1369f6d1692aeb9c6ce539bf276ba7a9b3d29c8f8e2b8fa16b0fab4fb.jpg)

Fig. 8. Margins of the parameterized DFF for all possible input combinations.

![](https://cnrs.hal.science/hal-04872216v1/file/images/201a8e66b0ce0c4d4b1dcb6faa92dba77cda32fff67478eab39bec735e2f3af3.jpg)

Fig. 9. Mealy state diagram of the RSFQ DFF. The two states are $\\mathbf { \\vec { \\Delta } } ^ { 0 }$ and “1”, lowercase labels represent inputs, and the uppercase label with a filled circle represents an SFQ output.

$$
\\begin{array} { c } { { I \_ { ( \\mathcal { L } ( \\mathcal { L } ) ) } = I \_ { \\mathcal { C } ( \\mathcal { L } ) ) } = I \_ { \\mathcal { C } } } } \ { { I \_ { ( \\mathcal { L } ( \\mathcal { L } ) ) } = I \_ { \\mathcal { C } ( \\mathcal { L } ) ) } = 0 . 9 I \_ { \\mathcal { C } } } } \ { { I \_ { B } = a I \_ { \\mathcal { C } } } } \ { { - I \_ { ( \\mathcal { R } ) } } } \ { { R \_ { s h u n i t } ( \\boldsymbol { z } ) = R \_ { s h u n i t } ( \\boldsymbol { z } ) = \\sqrt { \\frac { \\hat { \\mathcal { L } } \_ { C } \\Phi \_ { 0 } } { 2 \\pi I \_ { C } C } } } } \ { { - I \_ { e , \\mathrm { h e n t } ( \\mathcal { L } ) ) } = I \_ { \\delta u n i t } ( \\boldsymbol { z } ) = \\sqrt { \\frac { \\hat { \\mathcal { L } } \_ { C } \\Phi \_ { 0 } } { 2 \\pi I \_ { C } C ( 0 , \\Phi ) ^ { 2 } } } } } \ { { I \_ { L } = L \_ { 1 } = L \_ { 4 } = \\frac { \\Phi \_ { 0 } } { 4 I \_ { C } } - \\frac { \\Phi \_ { 0 } } { 2 \\pi ( 0 , \\Phi ) I \_ { C } ) } } } \ { { L \_ { 2 } = \\frac { \\Phi \_ { 0 } } { T \_ { C } } } } \ { { L \_ { 3 } = \\frac { 4 I \_ { \\mathcal { C } } } { 4 I \_ { C } } } } \\end{array}
$$

![](https://cnrs.hal.science/hal-04872216v1/file/images/99f1980e622277036366ad0649f52a278b2acaec69540d9fe4f9463db278ed2b.jpg)

Fig. 10. Layout of a 2-input RSFQ OR gate with integrated PTL drivers and receivers and covering $4 \\times 7$ track blocks.

The margins of the parameterized circuit, analyzed here without any parasitic elements for simplicity, are shown in Fig. 8.

The DFF remains fully functional, with the critical margin above $40 %$ , when $I \_ { C }$ is changed between $5 0 \\mu \\mathrm { A }$ and $5 0 0 \\mu \\mathrm { A }$ – and beyond – although this represents the range of interest.

One of the ways in which the ColdFlux modules make design easier is the use of flux signatures, obtained with TimEx from JoSIM simulation models, to exhaustively analyze each loop in a circuit under test in order to find all possible states. A Mealy state diagram of a circuit under test then reveals hidden or error states that indicate undesired operation. The Mealy state diagram of the RSFQ DFF is shown in Fig. 9.

The ColdFlux RSFQ cell library \[97\] was designed to allow row-based place-and-route. Every cell was designed and laid out for two options: inductive interconnect between abutted cells and passive transmission line (PTL) interconnect between cells that are not directly adjacent to each other. All PTL interconnects are routed as stripline with conductors in layer M1 or M3 and respective ground planes on M0 and M2, and M2 and M4 respectively. PTL characteristic impedance is $5 . 4 \\Omega$ and the phase velocity is around $9 6 \\mu \\mathrm { m } / \\mu \\mathrm { s }$ . Under ColdFlux, we also investigated modelling of these PTL structures \[98\]–\[101\].

In order to meet the design rule constraints of the MIT Lincoln Laboratory (MITLL) SFQ5ee process \[102\], \[103\], a standard track block of $1 0 \\mu \\mathrm { m } \\times 1 0 \\mu \\mathrm { m }$ was designed \[104\] and all cells laid out to fit an integer number of track blocks in width and height.

The RSFQ OR2T cell (2-input OR gate with integrated PTL input receivers and output drivers) from version 3.0 of the ColdFlux RSFQ cell library \[105\] is shown in Fig. 10. It covers $4 \\times 7$ track blocks for a total size of $4 0 \\mu \\mathrm { m } \\times 7 0 \\mu \\mathrm { m }$ , with pins to M3 and M1 at every input and output, and M5 bias input tabs at the top and the bottom.

The final RSFQ cell library at the completion of ColdFlux consists of 35 cells – 4 interface, 13 logic, 8 buffer, and 10 interconnect cells. Cell specifications are listed in Table IV.

The SuperTools project required the development of cell libraries by each team to use with the respective tool chains. For a slightly different approach to cell library design, with smaller layout footprints, a different moat strategy and routing on layers M2 and M3 without a ground plane layer in between the different transmission line, see the work done at Hypres \[106\] for the Synopsys design flow \[107\]. In the Hypres library, an innovative layout framework allows switch-out of the bias structure to toggle cell technology between RSFQ and ERSFQ.

2. AQFP: Throughout the project, the standard AQFP library has been significantly expanded and improved through the use of the tools developed during the SuperTools program. The cell design is loosely based on the work from \[16\] but implemented using the MITLL SFQ5ee process. Both the dc-SQUID of the AQFP and the output transformer exist above the M4 ground plane, resulting in a relatively large cell area. The layers below M4 are completely dedicated to PTL interconnects. This is in contrast with the cell design proposed in \[108\] which opted to keep the dc-SQUID above M4 and stack the output transformer below it resulting in a compact footprint but with the trade-off of introducing more routing obstacles below M4 and having less flexibility in parameterizing the internal structures due to the compactness. The larger cell area in this work allows for fewer constraints for future parameterization and auto-generation of cell layouts.

TABLE IV COLDFLUX RSFQ CELL LIBRARY SUMMARY

|     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Standard Cells | Crit. Margin | Dimensions | Static Power | PTL Cells | Crit. Margin | Dimensions | Static Power |
| ALWAYS0\_SYNC\_NOA |  | 70x20 μm | 910 nW | ALWAYSOT\_SYNC\_NOA | - | 70x10 μm | - |
| ALWAYS0\_SYNC |  | 70x20 μm | 1370 nW | ALWAYSOT\_SYNC |  | 70x10 μm |  |
| ALWAYS0\_ASYNC\_NOA |  | 70x10 μm | 455 nW | ALWAYSOT\_ASYNC\_NOA | - | 70x10 μm |  |
| ALWAYS0\_ASYNC | - | 70x20 μm | 910 nW | ALWAYSOT\_ASYNC |  | 70x10 μm |  |
| JTL | 65.8% | 70x20 μm | 901 nW | JTLT | 28.6% | 70x20 μm | 913 nW |
| SPLIT | 48.3% | 70x20 μm | 1370 nW | SPLITT | 29.8% | 70x30 μm | 1510 nW |
| MERGE | 21.9% | 70x30 μm | 1840 nW | MERGET | 24.2% | 70x50 μm | 2370 nW |
| PTLTX | 59.3% | 70x20 μm | 910 nW |  |  |  |  |
| PTLRX | 28.2% | 70x20 μm | 1270 nW |  |  |  |  |
| AND2 | 33.8% | 70x50 μm | 2980 nW | AND2T | 21.9% | 70x50 μm | 3340 nW |
| OR2 | 34.0% | 70x40 μm | 2970 nW | OR2T | 26.1% | 70x40 μm | 3480 nW |
| XOR | 21.2% | 70x40 μm | 2530 nW | XORT | 17.0% | 70x50 μm | 3260 nW |
| NOT | 31.2% | 70x40 μm | 1710 nW | NOTT | 24.0% | 70x40 μm | 2070 nW |
| XNOR | 18.0% | 70x60 μm | 3560nW |  |  |  |  |
| DFF | 37.0% | 70x30 μm | 1940 nW | DFFT | 22.9% | 70x30 μm | 2180 nW |
| BUFF | 43.2% | 70x30 μm | 2150 nW | BUFFT | 32.3% | 70x20 μm | 858 nW |
| NDRO | 20.8% | 70x40 μm | 2590 nW | NDROT | 23.6% | 70x50 μm | 4060 nW |
| DCSFQ | 38.8% | 70x20 μm | - | DCSFQ-PTLTX | 37.2% | 70x20 μm | - |
| SFQDC | 27.0% | 70x40 μm | - | PTLRX-SFQDC | 29.1% | 70x40 μm | - |

The AQFP library includes 81 main cells and additional subcells used to construct the main cells. Sub-cells are designed to have a direct connection with other AQFP cells, or have a single PTL connection at either the input or output ports. Sub-cells are meant to be used for the construction of larger AQFP cells, such as the AND2 cells, and can also be used for manual test circuit setup. Main cells are constructed through sub-cells and are designed to be connected through PTLs. This is illustrated in Fig. 11. The main cells within the AQFP library include:

• Sub-cells: bfr, bfrL, inv, const0, const1

• Fan-outs: spl2, spl2L, spl3, spl3L

• Current boosters: boost1, boost2f2 (2 fan-out elements), boost2f4 (4 fan-out elements)

• Memory elements: storage gate, qfpl (QFP latch), ndro qfpl (non-destructive read-out QFP latch), ndro fb (NDRO with feedback)

• 2-input AND logic: AND2 with all 4 input combinations (pp, pn, np, nn)

• 3-input AND logic: AND3 with all 8 input combinations (ppp, ppn through to nnn)

• 2-input OR logic: OR2 with all 4 input combinations (pp, pn, np, nn)

• 3-input OR logic: OR3 with all 8 input combinations (ppp, ppn through to nnn)

• 3-input Majority logic: MAJ3 with all 8 input combinations (ppp, ppn through to nnn)

5-input Majority logic: MAJ5 with all 32 input combinations (ppppp, ppppn through to nnnnn)

• Hybrid interfaces and readout: rsfq2aqfp, aqfp2rsfq, qdc

Note that AQFP logic gates can perform inversion of inputs directly without any need for a discrete inverter, thus we adopted a $\\mathrm { \\cdot \_ { p } \\cdot }$ and $\\cdot \_ { \\mathrm { n } } \\cdot$ notation to refer to each data input terminal as positive (direct) or negative (inverting) respectively for each of the Boolean logic gates. The cells appended with an ‘L’, such as ‘bfrL’ or ‘spl2L’, indicate that the cells are designed to provide a larger output current for intermediate transmission lines (up to $0 . 8 \\mathrm { m m }$ ). The current booster cells are used for long transmission lines up to $1 . 7 \\mathrm { m m }$ .

The library includes netlists, schematics, symbols, layout, digital simulation and layout-versus-schematic (LVS) confirmation files for each cell. The cell layouts incorporate the standard track routing architecture developed during the ColdFlux project. Both the RSFQ and AQFP cell libraries delivered for the project implement the standard track routing architecture to ensure interoperability between the libraries. This also improves the interface with placement-and-routing routines developed during the project. Towards the latter end of the SuperTools program, a detailed investigation on flux trapping effects on the AQFP buffer sub-cell was conducted and it showed sufficient performance even in the presence of multiple fluxons trapped in the moats. The details of the finalized version of the AQFP cell library used in this research program are described in \[109\] and the library is available to download from the ColdFlux repository \[6\].

![](https://cnrs.hal.science/hal-04872216v1/file/images/8974c65e8c6ee01435df0422cd09c76706561eb08cca2a666b0753cc3b2cacdd.jpg)

Fig. 11. Hierarchical assembly of an AQFP logic gate for the ColdFlux AQFP cell library using the MITLL SFQ5ee $1 0 0 \\mu \\mathrm { A } \\mu \\mathrm { m } ^ { - 2 }$ process. (a) JJ-level schematic of the AQFP buffer, a typical sub-cell of the library. (b) Physical layout of the AQFP buffer. Note that it is built using a $1 0 \\mu \\mathrm { m } \\times 1 0 \\mu \\mathrm { m }$ track block. (c) A completed MAJ3 ppp logic gate where three buffers are connected in parallel using an inductor-based merging network. In this version, the I/Os have minor modifications to directly connect to PTLs. Also, the three buffer sub-cells partially overlap each other to create a more compact layout.

In the future, we intend to investigate more compact AQFP structures especially by eliminating the large output transformer through direct coupling or through new $\\pi$ -JJ rf-SQUIDs that behave as negative couplers. A more detailed flux trapping analysis will also be conducted on the full set of AQFP logic gates which is now possible through the compact model development done in ColdFlux.

# C. Layout Parameter Extraction

Layout parameter extraction was already mature for inductance extraction with the InductEx tool suite at the start of ColdFlux \[55\]–\[58\], but has been improved substantially over the course of the project.

1. Acceleration of numerical methods: Under ColdFlux, the aim was to drastically improve the maximum size of models that can be extracted. One research direction was the development of methods to improve the efficiency of numerical electromagnetic field solvers that use a multilevel fast multipole algorithm (MLFMA) solver to reduce required memory and accelerate the solution. An alternative method, multilevel adaptive cross approximation solver with singular value decomposition recompression (MLACA-SVD) \[110\], \[111\] was developed to replace MLFMA in a solver such as FastHenry \[112\], where it was shown to require less memory than FastHenry’s MLFMA for the same solution accuracy and offered control over accuracy as a speed tradeoff. However, rapid advances in the TetraHenry engine under ColdFlux negated the gains of MLACA through substantial speed improvements in MLFMA. The same MLFMA acceleration methods were used to speed up magnetic field calculation significantly \[113\].

2. Re-engineered meshing: At the start of the SuperTools program, InductEx already supported multilayer models for full-gate layout extraction with interleaved cuboid meshes \[58\] and tetrahedral meshes \[114\]. Although our prior work meant that solution speed was fast \[115\], with typical cells extracted in tens of seconds to a few minutes, multi-layer circuit models required many segments - in excess of several hundreds of thousands, due to the nature of our earlier mesh generation algorithms.


Under ColdFlux, we improved three-dimensional modeling and meshing significantly. Polygons are now smoothed with the Ramer–Douglas–Peucker algorithm to lower the vertex count and to allow for smoother, more uniform meshes. We also added hybrid meshing to the TetraHenry engine, which allows sheet current approximation and the use of hybrid meshes that contain cuboid, tetrahedral and triangular mesh segments. The meshed model of a shunted Josephson junction that demonstrates the different meshing options is shown in Fig. 12.

With the inclusion of elevation change over the surface area of a layer (although that is not required for the planarized MITLL SFQ5ee process), smoothed polygons, and support for any via-to-metal and metal-to-metal contact configuration, InductEx is now able to model a standard ColdFlux library cell with around 10 000 or fewer mesh segments. At the time of writing, InductEx easily handles large circuit models with 10 000 000 segments on a computer with 128GB RAM.

3. Improvement to mutual inductance fidelity: At the start of ColdFlux, InductEx used process definition files that were calibrated for mesh segment sizes of $2 \\mu \\mathrm { m }$ so that layouts with line widths down to $1 \\mu \\mathrm { m }$ would be handled adequately \[116\]. However, experimental measurements on the weak coupling between very narrow stripline layouts by SuperTools T&E partners were shown \[117\] to cause significant overestimation of the mutual inductance by InductEx.

![](https://cnrs.hal.science/hal-04872216v1/file/images/be06e685444516b27dd3ad00a457c881102f48bd8f6fc39ff450c2604ddf19b6.jpg)

Fig. 12. Cross-section of an InductEx model of a shunted Josephson junction with (a) no elevation change, (b) a cuboid mesh, (c) a tetrahedral mesh and (d) a triangular mesh with elevation change.

The cause of this overestimation comes from modeling. When lines are much narrower than the segment size – in this case down to $0 . 2 5 \\mu \\mathrm { m }$ , or eight times narrower than the segment size – the ground plane segments are far bigger than the line width. The return current is then modeled inaccurately beneath lines. Where the ground plane segments overlap both lines, the coupling is then created artificially. The InductEx model for such a circuit is shown in Fig. 13.

The easy solution is to decrease the maximum segment size to $0 . 2 5 \\mu \\mathrm { m }$ , but the resource cost for large layouts is prohibitive. A more elegant solution is to cast “shadows” from every object to the nearest ground planes above and below and to create mesh elements that have edges on the shadow boundaries, as is shown in Fig. 14. Furthermore, the addition of narrow segments with a width equal to the penetration depth around the outside of every conductor models the edge current distribution much better and improves the accuracy of mutual inductance extraction. All these methods were added

![](https://cnrs.hal.science/hal-04872216v1/file/images/ccfc495c8da145a87d563e00a6ff9fa4adc95f0620a37ae0e6d7e66774620789.jpg)

Fig. 13. InductEx model of a differential-arm inductance measurement SQUID for the MITLL SFQ5ee $1 0 \\mathrm { k A c m } ^ { - 2 }$ process with $L \_ { 1 }$ and $L \_ { c t r l }$ in layer M5.

![](https://cnrs.hal.science/hal-04872216v1/file/images/2161c957a15af0870e1f61c1a87eab02ba1feefe2f039449362a4df5d830890f.jpg)

Fig. 14. Rendered image of the 3D inductance model created by InductEx for an MITLL SFQ4ee JTL layout. The top image shows the model without the skyplane in M7, with shadow casting to the ground plane M4 visible. The bottom image shows the model with the M7 skyplane and the shadows cast on it included.

to InductEx under ColdFlux.

The RMSE results between measurement and calculation are shown in Table V. The mutual inductance differs between about $30 %$ of the self-inductance for half of the structures, where the coupling is between overlapping striplines on different layers and $9 %$ of the self-inductance where the coupling is between adjacent lines as shown in Fig. 13. The table includes RMSE results when the mutual inductance is normalized to self-inductance. Shadow casting and edge slicing bring self-inductance and normalized mutual inductance within an

TABLE V RMSE RESULTS FOR VERY NARROW COUPLED STRUCTURES IN MITLL SFQ5EE PROCESS.

|     |     |     |     |
| --- | --- | --- | --- |
| Meshing method | RMSE of L | RMSE of M | RMSE of M normalised to L |
| Normal mesh | 7.61% | 29.5% | 3.46% |
| Shadow casting | 4.89% | 8.19% | 3.19% |
| Shadow casting and edge slicing | 2.69% | 4.66 % | 1.47% |

TABLE VI SUMMARY OF INDUCTEX RESULTS FOR INDUCTANCE EXTRACTION VS MEASUREMENT WITH THE CUBOID AND TETRAHEDRAL SEGMENT OPTIONS OF INDUCTEX.

|     |     |     |
| --- | --- | --- |
| Figure of merit | Cuboid | Tetrahedral |
| Average error for 56 tests | 1.8 % | 2.4 % |
| Results within 15 % tolerance | 100 % | 100 % |
| Results within 10 % tolerance | 100 % | 98 % |
| Results within 5 % tolerance | 98 % | 89 % |

RMSE of $3 %$ . Crucially, this is for lines with width down to $0 . 2 5 \\mu \\mathrm { m }$ , while segment size is $2 \\mu \\mathrm { m } - \\alpha$ significant result.

These mutual inductance experiments confirm that errors in extracted inductance arise almost solely from modeling.

After the implementation of high-fidelity mutual inductance modeling and compact model extraction tools, it was applied to the analysis and improvement of AQFP layouts \[118\].

4. Calibrated results: InductEx was calibrated against measured results for inductance and mutual inductance results provided by MIT Lincoln Laboratory. Error between calculated and measured results with the calibrated process definition files, but without high-fidelity modelling (shadow casting and edge slicing) are shown in Table VI.

The test results, individually, are listed in Table VII.

With the latest available self and mutual inductance test structures from MIT Lincoln Laboratory, and with high-fidelity modelling enabled in InductEx, calculated versus measured results when triangular segments are used are shown in Table VIII. A summary of the results by tolerance band is shown in Table IX.

# D. Design Rule Checking

During the ColdFlux project, we developed a comprehensive Design Rule Check (DRC) script tailored for the MITLL SFQ5ee process. This versatile script can be executed within KLayout \[9\] or directly from a command line terminal, providing users with flexible interaction options. To enhance usability, we have integrated a graphical user interface (GUI) that simplifies the execution of the script and visualization of the results, as shown in Fig. 15. A notable feature of the DRC script is its support for hierarchical mode, also known as “deep” mode, which accelerates DRC checks for large-scale layouts and significantly streamlines complex layout designs. The performance of the DRC script has been extensively tested on layouts with up to 10 million Josephson junctions.

TABLE VII PER-TEST RESULTS FOR INDUCTANCE EXTRACTION VS MEASUREMENT WITH THE CUBOID AND TETRAHEDRAL MESH OPTIONS OF INDUCTEX.

|     |     |     |     |
| --- | --- | --- | --- |
| luctance structure Width µm |
| M1-M0 | 0.35 | Cuboid (%) -2.08 | Tetrahedral (%) -1.80 |
| M1-M0 | 0.5 | -0.83 | -0.13 |
| M1-M0 | 0.7 | 1.04 | 2.23 |
| M1-M0 | 1 | 1.79 | 2.48 |
| M1-M0 | 2 | -0.61 | 0.56 |
| M0-M1-M2 | 0.35 | -1.72 | -1.59 |
| M0-M1-M2 | 0.5 | 0.93 | 1.63 |
| M0-M1-M2 | 0.7 | 2.11 | 3.30 |
| M0-M1-M2 | 1 | -0.18 | 0.54 |
| M0-M1-M2 | 2 | 2.51 | 3.66 |
| M2-M3-M4 | 0.25 | -3.55 | -10.7 |
| M2-M3-M4 | 0.35 | -3.24 | -8.19 |
| M2-M3-M4 | 0.5 | -1.58 | -4.74 |
| M2-M3-M4 | 0.7 | -2.34 | -4.21 |
| M2-M3-M4 | 1 | -1.65 | -3.49 |
| M2-M3-M4 | 2 | -3.64 | -4.46 |
| M5-M4 | 0.35 | -2.08 | -5.20 |
| M5-M4 | 0.5 | 1.17 | -0.94 |
| M5-M4 | 0.7 | 2.89 | 1.66 |
| M5-M4 | 1 | -0.64 | -1.8 |
| M5-M4 | 2 | 0.88 | -0.39 |
| M5-M4 | 4 | 0.45 | 0.40 |
| M4-M5-M7 | 0.35 | -3.81 | -7.07 |
| M4-M5-M7 | 0.5 | 1.18 | -1.01 |
| M4-M5-M7 | 0.7 | 2.69 | 1.30 |
| M4-M5-M7 | 1 | 0.72 | -0.53 |
| M4-M5-M7 | 2 | 1.66 | 0.57 |
| M4-M5-M7 | 45 | 2.24 | 2.44 |
| M6-M4 | 0.35 | -2.42 | -2.27 |
| M6-M4 | 0.5 | -0.52 | -0.31 |
| M6-M4 | 0.7 | -0.16 | 0.12 |
| M6-M4 | 1 -0.89 |  | -1.41 |
| M6-M4 | 2 | -0.56 | -0.90 |
| M6-M4 | 4 | -1.15 | -1.10 |
| M6-M6-M7 | 0.35 | -4.53 | -4.36 |
| M6-M6-M7 | 0.5 | 9.27 | 10.0 |
| M6-M6-M7 | 0.7 | 1.06 | 1.31 |
| M6-M6-M7 | 1 | -2.75 | -1.93 |
| M6-M6-M7 | 1.4 | 0.39 | 1.71 |
| M4-M7 | 0.35 | -1.48 | -1.54 |
| M4-M7 | 0.5 | 0.97 | 0.94 |
| M4-M7 | 0.7 | 0.42 | 0.39 |
| M4-M7 | 1 | 4.43 | 3.59 |
| M4-M7 | 1.4 | 2.55 | 1.39 |
| M5-M7 | 0.35 | -3.85 | -6.5 |
| M5-M7 | 0.5 | -1.15 | -2.89 |
| M5-M7 | 0.7 | 2.46 | 1.23 |
| M5-M7 | 1 | -1.76 | -3.02 |
| M5-M7 | 2 | 1.17 | -0.91 |
| M5-M7 | 4 | 0.77 | -0.18 |
| M6-M7 | 0.35 | -2.73 | -2.50 |
| M6-M7 | 0.5 | 0.58 | 1.25 |
| M6-M7 | 0.7 | -0.12 | 0.81 |
| M6-M7 | 1 | 0.36 | 0.87 |
| M6-M7 | 2 | 1.11 | 2.35 |
| M6-M7 | 4 | 0.21 | 2.31 |

TABLE VIII ER-TEST RESULTS FOR INDUCTEX INDUCTANCE EXTRACTION VS MEASUREMENT ON COUPLED INDUCTORS WITH WIDTHS FROM $0 . 5 \\mu \\mathrm { M }$ TO $1 . 0 \\mu \\mathbf { M }$ WHEN HIGH-FIDELITY TRIANGULAR MESH MODELS WITH SHADOW CASTING AND EDGE SLICING ARE USED.

|     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- |
| Inductance | Ground | Measured L (pH) | Measured M (pH) | Calculation difference L (%) | Calculation difference M (%) |
| M0-MO | M1 | 14.7 | 1.35 | 0.9 | 7.5 |
| M1-M1 | M0, M2 | 12.0 | 0.26 | -2.6 | 0.8 |
| M2-M2 | M1, M3 | 12.0 | 0.32 | 0.6 | 2.8 |
| M3-M3 | M2, M4 | 11.7 | 0.37 | -1.9 | 4.5 |
| M5-M5 | M4, M7 | 12.7 | 0.16 | 0.3 | 7.9 |
| M6-M6 | M4, M7 | 10.0 | 0.24 | 4.5 | 6.6 |
| M0-M0 | M1 | 21.7 | 8.21 | 2.9 | 5.6 |
| M1-M1 | M0, M2 | 19.5 | 7.00 | -0.4 | 4.8 |
| M2-M2 | M1, M3 | 19.1 | 7.12 | 3.5 | 4.7 |
| M3-M3 | M2, M4 | 19.1 | 7.38 | 1.9 | 4.5 |
| M5-M5 | M4, M7 | 20.2 | 6.95 | 1.6 | 2.6 |
| M6-M6 | M4, M7 | 17.9 | 7.38 | 4.1 | 2.8 |
| M6-M5 | M4, M7 | 10.4 | 3.21 | 1.2 | 4.5 |
| M5-M6 | M4, M7 | 12.6 | 3.19 | 1.6 |  |
| M3-M2 | M1, M4 | 13.1 | 4.44 | 3.2 | 4.9 3.9 |
| M2-M3 | M1, M4 | 13.8 | 4.45 | 2.5 | 3.6 |
| M1-M2 | M0, M3 | 13.3 | 4.01 | 0.1 | 4.2 |
| M0-M1 | M2 | 19.0 | 7.10 | 4.3 | 7.2 |
| M6-M5 | M4, M7 | 18.0 | 10.4 | 3.7 | 3.6 |
| M5-M6 | M4, M7 | 20.1 | 10.5 | 2.1 | 3.4 |
| M3-M2 | M1, M4 | 20.2 | 11.4 | 3.1 |  |
| M2-M3 | M1, M4 | 21.0 | 11.4 | 2.5 | 2.1 |
| M1-M2 | M0, M3 | 20.6 | 10.7 | 1.5 | 1.9 3.4 |
| M0-M1 | M2 | 25.3 | 13.9 | 4.8 | 5.7 |

TABLE IX SUMMARY OF INDUCTEX RESULTS FOR INDUCTANCE AND MUTUAL INDUCTANCE EXTRACTION VS MEASUREMENT WITH TRIANGULAR MESHES AND HIGH-FIDELITY MODELS.

|     |     |     |
| --- | --- | --- |
| Figure of merit | Inductance (L) | Mutual inductance (M) |
| Average error for 24 tests | 1.8 % | 4.3 % |
| Results within 15 % tolerance | 100 % | 100 % |
| Results within 10 % tolerance | 100 % | 100 % |
| Results within 5 % tolerance | 100 % | 75 % |

![](https://cnrs.hal.science/hal-04872216v1/file/images/8f4c9d8253270985acbad5ac3ee7fab35c44fa48c7b4ad1c8a76993ec521f0e6.jpg)

Fig. 15. Graphical interface for performing DRC in KLayout.

# E. Layout-vs-Schematic Verification

In the initial phase of the SuperTools ColdFlux project, there was an absence of a layout versus schematic (LVS) verification tool suitable for large-scale superconducting electronic circuit layouts. As a consequence of the project, we have developed InductEx-LVS, a comprehensive LVS tool specifically tailored for superconductor circuit layouts, as shown in Fig. 16. InductEx-LVS facilitates large-scale LVS analysis, offering meticulous error reporting in the process. To bolster the tool’s performance, we have optimized graph extraction through the implementation of quadtrees and refined the graph isomorphism algorithm. These improvements have substantially decreased simulation times and memory consumption. Additionally, we have ensured compatibility between the latest AQFP and RSFQ cell libraries and InductEx-LVS, while also incorporating compact model extraction capabilities. The efficacy of the tool has been demonstrated by successful testing on a $1 \ \\mathrm { c m } \ \\times \ 1$ cm chip layout and a 10-million Josephson junction test case.

# F. Compact Simulation Models

During the SuperTools ColdFlux project, we developed tools for compact model extraction to enhance the accuracy of superconductor logic circuit simulations, including AQFP circuits \[118\]. Traditional hand-designed netlists often lack complete mutual inductances, causing discrepancies between the design schematic and the layout. By integrating compact simulation model extraction into the InductEx toolchain, we achieved a more accurate simulation model that includes all mutual inductances, allowing for improved verification of circuit performance after layout. Compact model extraction can be incorporated as the final step in cell library characterization for superconductor logic circuits. The compact models incorporate both fluxon (moat) and external magnetic field inductors, as shown in Fig. 17. These inductors are coupled to all the inductors within the compact circuit model. Although not shown in Fig. 17, the compact circuit model can also be extracted to include first and second order gradient field components.

![](https://cnrs.hal.science/hal-04872216v1/file/images/cdb196b8b92f90f3ba081484cc515cef5a59a0360abe477e69a439c0dc531775.jpg)

Fig. 16. The layout of a JTL cell features LVS labels that define the locations of pins, nets, Josephson junctions, and resistors. In the extracted layout graph, vertices represent pins and nets, while edges correspond to devices such as inductors, resistors, and junctions.

1. Effects of quasiparticles: Electrical circuit simulators such JSIM or earlier versions of JoSIM use the RCSJ (Resistively and Capacitively Shunted Junction) model for Josephson junctions. The RCSJ model only accounts for the dynamics of Cooper pairs. It is sufficient for simulation of most digital operations, as long as clock frequencies are below about a third of the gap frequency of superconductors. However, at higher frequencies or closer to the critical temperature $T \_ { c }$ , as well as for analog devices like Josephson on-chip oscillators, quasiparticles play a role that cannot be neglected. In practice, the RCSJ model has variants in JSIM or JoSIM which partially account for the non-linear sub-gap resistance observed in the $I { - } V$ curves of Josephson junctions. But they do not take into account the full electrodynamics of Josephson junctions that occurs when Cooper pairs are broken into quasi-particles, either by thermal effects or by incoming more energetic photons. Most of these effects on the tunneling properties of Josephson junctions have been described first by Werthamer \[119\], then by Larkin and Ovchinnikov \[120\] and Harris \[121\]. We first developed a “Werthamer simulator” (WSIM) whose objective was to improve the model of Josephson junction tunneling to account for the presence of quasi-particles in presence of RF sinusoidal signals applied to the junction. WSIM is able to calculate $I { - } V$ curves as well as current and voltage waveforms in the time domain. It is based on analytical formulas which make it fast but limited to only specific incoming waveforms reaching the junction.

In order to extend the capabilities of WSIM in the time domain we developed QuickSunds (QUasIparticle and Cooper pairs Kernel-based SUpercoNDucting Simulator) which has the advantage over WSIM to work with any time domain voltage or phase waveform applied to the junction. This is done at the price of a longer simulation time due to numerical techniques associated with the fitting of the frequency kernels that describe the behavior of Josephson junctions from the Bardeen-Cooper-Schrieffer (BCS) theory \[122\] in presence of both Cooper pairs and quasi-particles. Fig. 18 shows the interface of QuickSunds on macOS. A Windows 10 version is also available. Once the frequency kernels are determined, QuickSunds provides a normalized set of parameters embedded in a compact model that can be directly used to run timedomain simulations from JoSIM, which embeds the set of equations necessary to interpret the compact model accounting for quasi-particle effects, based on the works of Werthamer, Larkin & Ovchinnikov, and Harris.

QuickSunds needs to be run only one time for a given set of current density, superconducting materials, and temperature of operation. It can save data on files, including the .model syntax. An example of compact model derived by QuickSunds is shown in Fig. 19. Since values are normalized, the same model can be used for all junctions on a chip, which are usually made of the same materials. Nevertheless, it is possible to have different models on the same chip, for instance, if some junctions work at a different temperature because of thermal effects.

Fig. 20 shows the response of a Josephson junction biased over its critical current $I \_ { c }$ $\ l ( = \ 1 0 0 \\mu A )$ to produce an onchip clock signal at $5 4 0 ~ \\mathrm { \ G H z }$ . The junction is externally shunted such that its McCumber parameter is $\\beta \_ { c } ~ = ~ 1$ to avoid any $I { - } V$ curve hysteresis for correct digital operation. Its area and corresponding capacitance were adapted to keep $I \_ { c }$ constant. Three cases were studied for the three current densities of MITLL process, $1 0 \ \\mathrm { k A / c m ^ { 2 } }$ , $2 0 \ \\mathrm { k A / c m ^ { 2 } }$ , and $5 0 ~ \\mathrm { k A / c m ^ { 2 } }$ , which respectively correspond to $R \_ { n } I \_ { c }$ voltages of $0 . 8 1 \\mathrm { \ m V } ,$ $1 . 1 5 \ \\mathrm { m V } ,$ and $1 . 8 1 \ \\mathrm { m V } .$ One can observe that the $5 4 0 ~ \\mathrm { G H z }$ frequency is too high for the lowest critical current density, resulting in a signal that tends toward the waveform of a sinusoidal signal due to low-pass filtering by the junction’s capacitance. The situation is intermediate for $2 0 \\mathrm { \ k A / c m ^ { 2 } }$ , while clear SFQ pulses can be seen for the current density of $5 0 ~ \\mathrm { k A / c m ^ { 2 } }$ that corresponds to a higher $R \_ { n } I \_ { c }$ product. The influence of quasi-particles is negligible for $J \_ { c } = \\mathrm { \\bar { 1 0 } k A / c m ^ { 2 } }$ and limited for $J \_ { c } = 2 0 \\mathrm { k A / c m ^ { 2 } }$ . It is clearly visible for the highest current density of $\\mathrm { 5 0 ~ k A / c m ^ { 2 } }$ , resulting in a reduction of the pulse amplitude due to resistive losses caused by additional quasi-particles (shorter pulses result in more energy at higher frequencies that break more Cooper pairs), and a delay in the production of pulses, that can cause synchronization issues at higher clock frequencies if these effects are not taken into account during design simulations.

2. External Magnetic Fields: We have made significant advancements in magnetic field simulation for superconducting electronic circuits. We introduced robust and repeatable post-layout verification methods for analyzing the effects of static magnetic fields on circuit operation, enabling designers to assess circuit layouts for static magnetic field tolerance \[123\]. Furthermore, we developed an adaptive fast multipole algorithm to accelerate the computation of mag

![](https://cnrs.hal.science/hal-04872216v1/file/images/b1858259b8d9841139773d3865f79598964df9398f40030b4093a5234369da08.jpg)

Fig. 17. Equivalent compact circuit model of an AND2T cell with moat (fluxon) and external magnetic field inductors, extracted with InductEx-LVS.

![](https://cnrs.hal.science/hal-04872216v1/file/images/865eb5151ccfd27d849c3a76dee468513c6926b15167f1bcbcf0c7e37c179ce4.jpg)

Fig. 18. QuickSunds macOS interface showing frequency kernels for Cooper pairs

![](https://cnrs.hal.science/hal-04872216v1/file/images/773cc70599ad05105307de3e225ea332be8f3186d51ca2977bfaf1615b9ce29e.jpg)

Fig. 19. Compact model produced by QuickSunds to be used as a Josephson junction model in JoSIM

netic fields surrounding current-carrying superconducting volumes, employing a hierarchical tree of cubic cells and vector spherical harmonics to approximate the gradient of Green’s function \[113\]. The algorithm demonstrated its ability to calculate trapped flux magnetic fields and magnetic fields around type-II superconducting microstrips, with the overall complexity found to increase linearly with the number of evaluation points \[113\]. We also improved InductEx and TTH to efficiently evaluate superconducting gradiometer layouts, presenting numerical methods for analyzing and extracting the magnetic coupling between orthogonal components of a gradient magnetic field and the inductive coils of 1st and 2ndorder gradiometers.

![](https://cnrs.hal.science/hal-04872216v1/file/images/de3e6f99cc4e59c3cb9e1f7060518dd8d4e56ec8ec1172908dece203755a58f1.jpg)

Fig. 20. Response of a $\\beta \_ { c } = 1$ Josephson junction with $I \_ { c } = 1 0 0 \\mu \\mathrm { A }$ overbiased to produce a pulse train at $5 4 0 ~ \\mathrm { G H z }$ , with and without considering quasi-particles. $J \_ { c } = \\mathrm { \\dot { 1 } 0 ~ k A / c m ^ { 2 } }$ (top), $2 0 ~ \\mathrm { k A / c m ^ { 2 } }$ (middle) and $\\mathrm { 5 0 ~ k A / c m ^ { 2 } }$ (bottom). The vertical dashed blue lines illustrate the delay observed in simulations when quasi-particles are taken into account. More information in the text.

3. Flux Trapping: Several tools have been developed under the ColdFlux project for flux trapping analysis in superconducting integrated circuits. These tools focus on analyzing the effects of external magnetic fields, trapped flux on circuit operation \[123\], and the use of moats to create low energy locations for flux trapping \[124\]. Numerical simulation tools have been created to extract compact models for magnetic flux trapped in moats and their coupling to superconducting structures, with validation through experiments \[124\], \[125\], as shown in Fig. 21. Advances in InductEx and the TetraHenry numerical engine have enabled analysis of the coupling of trapped flux in moats to superconductor circuit structures, such as AQFP cells, and their influence on circuit performance \[126\]. The project has also investigated the impact of moat placement and geometry on circuit performance and provided design rules for optimizing moat configuration \[125\]. Additionally, the project has improved the accuracy of simulating trapped flux in AQFP superconductor logic circuits through full-circuit inductance extraction and compact model extraction, ensuring better circuit performance verification after layout \[118\].

4. Superconducting Passive Transmission Lines: At higher current densities SFQ pulses produced by Josephson junction switching events are shorter and some Cooper pairs of the superconducting propagation medium can be broken, resulting in absorption and dispersion. In the RF domain, particularly in radio-astronomy, this effect is well-known and led in the past to the use of other superconducting materials, like NbTiN instead of Nb, to alleviate this issue. For SFQ circuits the main consequence of this effect is that SFQ pulses are broadened and their amplitude decreases with the distance of propagation. After $1 \\mathrm { m m }$ it may happen that they are not able to trigger the receiving Josephson junction on the other end of the transmission line. To mitigate these effects the first thing is to know how pulses really propagate on the lines. Due to the non-linear properties of the complex conductivity of superconductors derived from the BCS theory, which also accounts for kinetic inductance effects, such calculations are nontrivial in the time domain. SuperLink3.1 (see Fig. 22) solves this issue and is able to see SFQ pulse dispersion and absorption occurring along superconducting lines transmission lines from a frequency domain approach, followed by Inverse Fourier Transforms for time-domain analysis.


![](https://cnrs.hal.science/hal-04872216v1/file/images/2c945214a4e1823c264134208d5ed17b7fd3c0083e1b46a149c66c03a93313ab.jpg)

Fig. 21. Overlay of microscope photograph and InductEx simulation of the magnetic field created by a trapped fluxon for a test SQUID.

# VIII. RESULTS

The ColdFlux project was ultimately successful in delivering a set of tools that are vastly more capable than the loose collection of design methods that existed at the start of the SuperTools program. In order to showcase the capabilities, we present some results achieved with the ColdFlux tools. Results on individual tools have been presented throughout this text. We briefly summarize the results as measured against the project milestone requirements here for analog design and synthesis (Table X) and for physical design and verification (Table XI).

# IX. APPLICATION

# A. ColdFlux tools used outside the project

One measure of the success of a design tool development project is arguably the uptake of the tools by end users other than those directly involved with the project.

On the physical level, JoSIM has rapidly replaced JSIM as the preferred simulation engine in SCE digital design groups from the USA through China to Japan; so much so that its user manual has been translated into Japanese. It is now used widely for SFQ circuit simulation \[127\], \[128\] and recently even for the simulation of oscillatory neural networks \[129\].

The parameter extraction and verification tools InductEx and TetraHenry are very widely used for digital circuit layout verification – including memory design \[130\] – but towards the end of ColdFlux, a significant user base has evolved into analog applications such as Josephson junction based amplifiers \[131\], SQUID and SQIF analysis \[50\], \[132\], \[133\], negative-inductance SQUID applications \[134\], SQUID-based calorimeters \[135\], \[136\], SQUID gradiometers \[137\], SQUID probes \[138\] and quantum electronics (specifically for filter design in quantum annealing systems \[139\] and the extraction of weak coupling to qubits).

![](https://cnrs.hal.science/hal-04872216v1/file/images/7a65b1806705070580bd6fc33a607323624feda71b5fece29c839b2f12ff8657.jpg)

Fig. 22. SuperLink GUI for macOS, along with displayed results. All results can be saved in ASCII files for post-processing.

TABLE X TECHNICAL FOCUS AREA 2: ANALOG DESIGN AND SYNTHESIS

|     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
| Milestones/Tasks | Figure of Merit | Phase 1 | Phase 2A | Phase 2B | Phase 3 | ColdFlux result |
| Circuit simulator, layout synthesis tools, and timing, yield and power | Design complexity (JJ count) | ≥ 104 JJs | ≥ 3 × 104 JJs | ≥ 105 JJs | ≥ 106 JJs | ≥ 107 JJs |
| analysis tools | Clock frequency, maximum (GHz) | ≥ 20 | ≥ 30 | ≥ 50 | ≥ 100 | ≥ 100 |

TABLE XI TECHNICAL FOCUS AREA 3: PHYSICAL DESIGN AND VERIFICATION

|     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
| Milestones/Tasks | Figure of Merit | Phase 1 | Phase 2A | Phase 2B | Phase 3 | ColdFlux result |
| Automated place-and- route (P&R) tools, circuit optimization | Device parameter extraction types, | L, | L, | L, M, R, J, | L, M, R, J, C, Z, | L, M, R, J, C, Z, |
| tolerance band (%), | ± 20%, | ± 15%, | ± 10%, | ± 10%, | ± 10%, |
| fraction | 0.9 | 0.9 | 0.9 | 0.95 | ≥ 0.95 |
| Circuit parameter extraction |  | - | ≥ 30, | ≥ 60, | ≥ 1000, |
| device count, area \[μm2\] | - | - | ≥ 5000 μm{2 | ≥ 10000 μm2 | ≥ 100 000 μm2 |
| P&R timing tolerance (%) |  |  | < 10% | < 5% | < 5% |
| P&R interconnect area, |  | - | ≤ 1 cm2 | ≤ 4 cm2 | ≤ 4 cm2 |
|  | area reduction (relative to baseline) |  | baseline | 10% | 20% | 20% |

A number of institutions expressed interest and started using the AQFP top-down flow for their own circuits or projects. These include Lawrence Berkeley National Laboratory (USA) and Kyushu University (Japan).

# B. Platforms

The commercial modules developed under ColdFlux are used by end-users on Linux platforms (about $45 %$ ), Microsoft Windows 10 (about $45 %$ ), and macOS (about $10 %$ ). Of Linux users, almost all uses Red Hat Enterprise Linux 7 or 8, with the rest mostly using CentOS 7.

# X. CONCLUSION

The ColdFlux project fired up a research and development effort that spanned continents and brought together groups with different fields of experience. A complete toolchain was developed that was used in-house to design cell libraries and synthesize large scale digital systems. The toolchain and its use scenarios have been widely disseminated in publications \[8\], \[140\], \[141\].

The ColdFlux project had a deep academic impact, and delivered $3 0 \\mathrm { P h D }$ degrees and 17 Masters degrees. A further 15 PhD students, 8 Masters students and 9 undergraduate students were supported by and contributed to the ColdFlux project. At the time of writing, 118 journal articles and conference papers had already been published on this work, with more in progress.

Since the conclusion of the ColdFlux project we have continued to maintain the tools. The goal is for us to maintain the tools and improve the tools’ interface based on feedback from users and through follow-up projects. We are also planning to add new future to tools, especially for the qPALACE and InductEx tool suites.

Under qPALACE, the ability of multi-phase and dual clocking will be included in synthesis and place and routing tools. The synthesis tool qYosys will support more advanced Verilog features, and the routing tool and hold-time violation tool will be improved to support more complex circuits. The expanded qPALACE tool will also support compound cells for dense, and high throughput logic circuits. The tools will be used for designing large scale circuits such as neural network accelerators, Josephson-based Ising machines, and modular multipliers for fully homomorphic cryptography.

Planned additions to the InductEx tool suite include a graphical user interface and support for the design and analysis of more complicated analog structures with a focus on resonators in quantum systems, and on SQUID arrays. We also intend to expand JoSIM to include more Josephson junction models and lossy transmission lines.

Other future improvements not yet planned include true three-dimensional meshing for the TCAD tools, and support for clockless dynamic SFQ (DSFQ) circuits \[142\], \[143\] with resistive loops in TimEx.

# ACKNOWLEDGMENTS

The authors thank DS Holmes for general comments, feedback, and suggestions on improvements over almost all aspects of the tool chain, as well as M Heiligman, M Sheu and J Sirevicius for driving the SuperTools program.

The authors thank the test and evaluation partners for valuable inputs to tool development and debugging and for performing experimental tests that validated the tools or indicated directions for improvement. In particular: M CastellanosBeltran, A Sirois, P Hopkins, P Dresselhaus, and D Olaya from NIST for performing the measurements and for their valuable feedback; A Wynn and S Tolpygo from MIT Lincoln Laboratory for fabrication and valuable discussions on magnetic rule checking; J Shalf, G Michelogiannakis, D Vasudevan, D Lyles, A Butko and F Fatollahi-Fard from LBNL for valuable feedback on synthesis tools; TJ Mannos, MP Frank, SB Kaplan, RM Lewis, J Rose and SJ Valancius from SNL for parameter extraction verification and feedback.

For their work on the development and verification of ColdFlux tools and library cells, guiding students on the project or providing in-house counsel, the authors thank MS Abrishami, M Annavaram, RS Bakolo, MM Botha, F China, ES Cishugi, JA Coetzee, H Cong, AP Davies, JF De Villiers, A Fayyazi, HF Herbst, Y Hironaka, D Ito, N Katam, F Ke, P Le Roux, H Li, M Li, T-R Lin, W Luo, CC Maree, K Meyer, I Mohanty, S Nazarian, S Nazar Shahsavani, M Nazemi, BAP Nel, G Pasandi, E Patrick, PJ Peiser, N Pohkrel, R Saito, H Shen, R Tadros, T Tanaka, R Van Staden, M Sun, BH Venter, E Verburg, F Wang, R Yahia, U Yilmaz and B Zhang.

For outside counsel, the authors thank W Hunt, O Mukhanov, V Semenov and I Sutherland.

L Iwanikow thanks the Centre National d’Etudes Spatiales, the Agence de l’Innovation de Defense and the Direction ´ Gen´ erale de l’Armement for his PhD thesis support. ´

# REFERENCES

\[1\] IARPA SuperTools Program. (2016). \[Online\]. Available: [https://www.iarpa.gov/index.php/research-programs/supertools](https://www.iarpa.gov/index.php/research-programs/supertools)

\[2\] C. J. Fourie and M. H. Volkmann, “Status of superconductor electronic circuit design software,” IEEE Transactions on Applied Superconductivity, vol. 23, no. 3, Jun 2013, art. no. 1300205.

\[3\] C. J. Fourie, “Digital superconducting electronics design tools - status and roadmap,” IEEE Transactions on Applied Superconductivity, vol. 28, no. 5, Aug 2018, art. no. 1300412.

\[4\] M. A. Manheimer, “Cryogenic computing complexity program: Phase 1 introduction,” IEEE Transactions on Applied Superconductivity, vol. 25, no. 3, Jun 2015, art. no. 1301704.

\[5\] A. Inamdar, S. S. Meher, B. Chonigman, A. Sahu, J. Ravi, and D. Gupta, “50 GHz operation of RSFQ arithmetic logic unit designed using the advanced design flow and the dual RSFQ/ERSFQ cell library,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 5, 2023, art. no. 1300908.

\[6\] “ColdFlux Repository.” \[Online\]. Available: [https://coldflux.usc.edu/protected-content/](https://coldflux.usc.edu/protected-content/)

\[7\] S. N. Shahsavani, T. Lin, A. Shafaei, C. J. Fourie, and M. Pedram, “An integrated row-based cell placement and interconnect synthesis tool for large SFQ logic circuits,” IEEE Transactions on Applied Superconductivity, vol. 27, no. 4, Jun 2017, art. no. 1302008.

\[8\] C. J. Fourie, K. Jackman, M. M. Botha, S. Razmkhah, P. Febvre, C. L. Ayala, Q. Xu, N. Yoshikawa, E. Patrick, M. Law, Y. Wang, M. Annavaram, P. Beerel, S. Gupta, S. Nazarian, and M. Pedram, “Coldflux superconducting EDA and TCAD tools project: Overview and progress,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug 2019, art. no. 1300407.

\[9\] KLayout. \[Online\]. Available: [https://www.klayout.de](https://www.klayout.de/)

\[10\] M. Pedram, “qPALACE: A suite of EDA tools for synthesis and physical design optimization of single flux quantum logic circuits,” in 33rd International Symposium on Superconductivity, Dec 2020.

\[11\] G. Pasandi, A. Shafaei, and M. Pedram, “SFQmap: A technology mapping tool for single flux quantum logic circuits,” in 2018 IEEE International Symposium on Circuits and Systems (ISCAS), 2018, pp. 1–5.

\[12\] G. Pasandi and M. Pedram, “PBMap: A path balancing technology mapping algorithm for single flux quantum logic circuits,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 4, 2019, art. no. 1300114.

\[13\] G. Pasandi and M. Pedram, “Balanced factorization and rewriting algorithms for synthesizing single flux quantum logic circuits,” in Proceedings of the 2019 on Great Lakes Symposium on VLSI, ser. GLSVLSI ’19. New York, NY, USA: Association for Computing Machinery, 2019, p. 183–188.

\[14\] G. Pasandi and M. Pedram, “A dynamic programming-based, path balancing technology mapping algorithm targeting area minimization,” in 2019 IEEE/ACM International Conference on Computer-Aided Design (ICCAD), 2019, pp. 1–8.

\[15\] C. L. Ayala, R. Saito, T. Tanaka, O. Chen, N. Takeuchi, Y. He, and N. Yoshikawa, “A semi-custom design methodology and environment for implementing superconductor adiabatic quantum-flux-parametron microprocessors,” Superconductor Science and Technology, vol. 33, no. 5, Mar. 2020, art. no. 054006.

\[16\] N. Takeuchi, S. Nagasawa, F. China, T. Ando, M. Hidaka, Y. Yamanashi, and N. Yoshikawa, “Adiabatic quantum-flux-parametron cell library designed using a $1 0 \ \\mathrm { k A \ c m ^ { - 2 } }$ niobium fabrication process,” Superconductor Science and Technology, vol. 30, no. 3, Jan 2017, art. no. 035002.

\[17\] Q. Xu, C. L. Ayala, N. Takeuchi, Y. Yamanashi, and N. Yoshikawa, “HDL-based modeling approach for digital simulation of adiabatic quantum flux parametron logic,” IEEE Trans. on Appl. Supercond., vol. 26, no. 8, Dec. 2016, art. no. 1301805.

\[18\] Q. Xu, C. L. Ayala, N. Takeuchi, Y. Murai, Y. Yamanashi, and N. Yoshikawa, “Synthesis flow for cell-based adiabatic quantum-fluxparametron structural circuit generation with HDL back-end verification,” IEEE Transactions on Applied Superconductivity, vol. 27, Jun. 2017, art. no. 1301905.

\[19\] Y. Murai, C. L. Ayala, N. Takeuchi, Y. Yamanashi, and N. Yoshikawa, “Development and demonstration of routing and placement EDA tools for large-scale adiabatic quantum-flux-parametron circuits,” IEEE Transactions on Applied Superconductivity, vol. 27, no. 6, Sep. 2017, art. no. 1302209.

\[20\] T. Tanaka, C. L. Ayala, Q. Xu, R. Saito, and N. Yoshikawa, “Fabrication of adiabatic quantum-flux-parametron integrated circuits using an automatic placement tool based on genetic algorithms,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug. 2019, art. no. 1301706.

\[21\] C. L. Ayala, T. Tanaka, R. Saito, M. Nozoe, N. Takeuchi, and N. Yoshikawa, “MANA: A Monolithic Adiabatic iNtegration Architecture microprocessor using 1.4-zJ/op unshunted superconductor Josephson junction devices,” IEEE J. Solid-State Circuits, vol. 56, no. 4, pp. 1152–1165, Apr. 2021.

\[22\] R. Cai, O. Chen, A. Ren, N. Liu, C. Ding, N. Yoshikawa, and Y. Wang, “A majority logic synthesis framework for adiabatic quantum-fluxparametron superconducting circuits,” in Proceedings of the 2019 on Great Lakes Symposium on VLSI, ser. GLSVLSI ’19. New York, NY, USA: Association for Computing Machinery, 2019, p. 189–194.

\[23\] R. Cai, X. Ma, O. Chen, A. Ren, N. Liu, N. Yoshikawa, and Y. Wang, “IDE Development, Logic Synthesis and Buffer/Splitter Insertion Framework for Adiabatic Quantum-Flux-Parametron Superconducting Circuits,” in 2019 IEEE Computer Society Annual Symposium on VLSI (ISVLSI), 2019, pp. 187–192.

\[24\] C. L. Ayala, N. Takeuchi, Y. Yamanashi, T. Ortlepp, and N. Yoshikawa, “Majority-Logic-Optimized parallel prefix carry Look-Ahead adder families using adiabatic Quantum-Flux-Parametron logic,” IEEE Trans. Appl. Supercond., vol. 27, no. 4, Jun. 2017, art. no. 1300407.

\[25\] Y.-C. Chang, H. Li, O. Chen, Y. Wang, N. Yoshikawa, and T.-Y. Ho, “ASAP: An analytical strategy for AQFP placement,” in 2020 IEEE/ACM International Conference On Computer Aided Design (ICCAD), 2020, pp. 1–7.

\[26\] P. Dong, Y. Xie, H. Li, M. Sun, O. Chen, N. Yoshikawa, and Y. Wang, “TAAS: A Timing-Aware Analytical Strategy for AQFP-Capable Placement Automation,” in Proceedings of the 59th ACM/IEEE Design Automation Conference, ser. DAC ’22. New York, NY, USA: Association for Computing Machinery, 2022, p. 1321–1326. \[Online\]. Available: [https://doi.org/10.1145/3489517.3530487](https://doi.org/10.1145/3489517.3530487)

\[27\] R. Saito, C. L. Ayala, O. Chen, T. Tanaka, T. Tamura, and N. Yoshikawa, “Logic synthesis of sequential logic circuits for adiabatic quantum-flux-parametron logic,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 5, Aug. 2021, art. no. 1301405.

\[28\] A. Fayyazi, M. Munir, A. Gopikanna, S. Nazarian, and M. Pedram, “A logic verification framework for SFQ and AQFP superconducting circuits,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 9, 2021, art. no. 1303211.

\[29\] A. D. Wong, K. Su, H. Sun, A. Fayyazi, M. Pedram, and S. Nazarian, “Verisfq: A semi-formal verification framework and benchmark for single flux quantum technology,” in 20th International Symposium on Quality Electronic Design (ISQED), 2019, pp. 224–230.

\[30\] S. Nazarian, A. Fayyazi, and M. Pedram, “qCG: a low-power multidomain sfq logic design and verification framework,” in 2019 IEEE 37th International Conference on Computer Design (ICCD), 2019, pp. 446–449.

\[31\] R. N. Tadros, A. Fayyazi, M. Pedram, and P. A. Beerel, “Systemverilog modeling of SFQ and AQFP circuits,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 2, 2020, art. no. 1300513.

\[32\] A. Fayyazi, S. Nazarian, and M. Pedram, “Logic verification of ultra-deep pipelined beyond-CMOS technologies,” 2020. \[Online\]. Available: [https://arxiv.org/abs/2005.13735](https://arxiv.org/abs/2005.13735)

\[33\] M. Munir, A. Gopikanna, A. Fayyazi, M. Pedram, and S. Nazarian, “QMC: a formal model checking verification framework for superconducting logic,” in Proceedings of the 2021 on Great Lakes Symposium on VLSI, ser. GLSVLSI ’21. New York, NY, USA: Association for Computing Machinery, 2021, p. 259–264.

\[34\] H. Zha, N. K. Katam, M. Pedram, and M. Annavaram, “HiPerRF: a dual-bit dense storage SFQ register file,” in 2022 IEEE International Symposium on High-Performance Computer Architecture (HPCA). IEEE, 2022, pp. 415–428.

\[35\] N. K. Katam, H. Zha, M. Pedram, and M. Annavaram, “Multi fluxon storage and its implications for microprocessor design,” in Journal of Physics: Conference Series, vol. 1559, no. 1, 2020, art. no. 012004.

\[36\] V. K. Semenov, A. A. Odintsov, and A. B. Zorin, “Automation of numerical analysis of circuits with josephson tunnel junctions,” in SQUID ’85 Superconducting Quantum Interference Devices and their Applications. Berlin, Boston: DE GRUYTER, Dec. 1986, pp. 71–76.

\[37\] V. K. Semenov, A. A. Odintsov, and A. B. Zorin, “Automation of numerical analysis of circuits with Josephson tunnel junctions,” in SQUID ’85, superconducting quantum interference devices and their applications, 1985, pp. 71–75.

\[38\] S. Polonsky, V. Semenov, and P. Shevchenko, “PSCAN: personal superconductor circuit analyser,” Superconductor Science and Technology, vol. 4, no. 11, p. 667, 1991.

\[39\] S. Polonsky, P. Shevchenko, A. Kirichenko, D. Zinoviev, and A. Rylyakov, “PSCAN’96: new software for simulation and optimization of complex RSFQ circuits,” IEEE Transactions on Applied Superconductivity, vol. 7, no. 2, pp. 2685–2689, 1997.

\[40\] P. Shevchenko. (2020, Feb.) PSCAN2 - Superconductor Circuit Simulator. \[Online\]. Available: [http://pscan2sim.org/](http://pscan2sim.org/)

\[41\] W. C. Stewart, “Current-voltage characteristics of Josephson junctions,” Applied Physics Letters, vol. 12, no. 8, pp. 277–280, 1968.

\[42\] D. E. McCumber, “Effect of ac impedance on dc voltage-current characteristics of superconductor weak-link junctions,” Journal of Applied Physics, vol. 39, no. 7, pp. 3113–3118, 1968.

\[43\] S. Whiteley, “Josephson junctions in SPICE3,” IEEE Transactions on Magnetics, vol. 27, no. 2, pp. 2902–2905, 1991.

\[44\] S. Whiteley. (2020, 2) WRspice. \[Online\]. Available: [http://www.wrcad.com/wrspice.html](http://www.wrcad.com/wrspice.html)

\[45\] E. S. Fang, “A Josephson integrated circuit simulator (JSIM) for superconductive electronics application,” in Extended Abstracts of 1989 International Superconductivity Electronics Conf.(The Japan Society of Applied Physics, Tokyo, 1989), 1989.

\[46\] J. Satchell, “Stochastic simulation of SFQ logic,” IEEE Transactions on Applied Superconductivity, vol. 7, no. 2, pp. 3315–3318, 1997.

\[47\] J. A. Delport, “Simulation and verification software for superconducting electronic circuits,” Ph.D. dissertation, Stellenbosch University, 2019.

\[48\] J. A. Delport, K. Jackman, P. le Roux, and C. J. Fourie, “JoSIM—superconductor SPICE simulator,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug 2019, art. no. 1300905.

\[49\] T. Hall, J. A. Delport, and C. J. Fourie, “Determination of the bit error rate due to thermal noise using JoSIM superconducting circuit simulator and the Monte Carlo method,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 5, 2023, art. No. 1302505.

\[50\] N. B. Ferrante, S. A. E. Berggren, S. T. Crowe, and B. J. Taylor, “Linearity improvements and large inductance spread methods in SQA design,” IEEE Transactions on Applied Superconductivity, vol. 33, 2023, art. no. 1600903.

\[51\] JoSIM. \[Online\]. Available: [https://github.com/JoeyDelp/JoSIM/](https://github.com/JoeyDelp/JoSIM/)

\[52\] R. van Staden, J. A. Delport, J. A. Coetzee, and C. J. Fourie, “Layout versus schematic with design/magnetic rule checking for superconducting integrated circuit layouts,” in 2019 IEEE International Superconductive Electronics Conference (ISEC), 2019, pp. 1–3.

\[53\] SPiRA. \[Online\]. Available: [https://github.com/rubenvanstaden/spira](https://github.com/rubenvanstaden/spira)

\[54\] S. Razmkhah and P. Febvre, “JOINUS: A user-friendly open-source software to simulate digital superconductor circuits,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 5, 2020, art. no. 1300807.

\[55\] C. J. Fourie, O. Wetzstein, T. Ortlepp, and J. Kunert, “Threedimensional multi-terminal superconductive integrated circuit inductance extraction,” Superconductor Science and Technology, vol. 24, no. 12, 2011, art. no. 125015.

\[56\] C. J. Fourie, O. Wetzstein, J. Kunert, H. Toepfer, and H.-G. Meyer, “Experimentally verified inductance extraction and parameter study for superconductive integrated circuit wires crossing ground plane holes,” Superconductor Science and Technology, vol. 26, no. 1, 2013, art. no. 015016.

\[57\] C. J. Fourie, O. Wetzstein, J. Kunert, and H.-G. Meyer, “SFQ circuits with ground plane hole-assisted inductive coupling designed with InductEx,” IEEE Transactions on Applied Superconductivity, vol. 23, no. 3, Jun 2013, art. no. 1300705.

\[58\] C. J. Fourie, “Full-gate verification of superconducting integrated circuit layouts with InductEx,” IEEE Transactions on Applied Superconductivity, vol. 25, no. 1, Feb 2015, art. no. 1300209.

\[59\] S. N. Shahsavani, B. Zhang, and M. Pedram, “A timing uncertaintyaware clock tree topology generation algorithm for single flux quantum circuits,” in 2020 Design, Automation & Test in Europe Conference & Exhibition (DATE), 2020, pp. 278–281.

\[60\] S. N. Shahsavani and M. Pedram, “A minimum-skew clock tree synthesis algorithm for single flux quantum logic circuits,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 8, 2019, art. no. 1303513.

\[61\] S. N. Shahsavani, A. Shafaei, and M. Pedram, “A placement algorithm for superconducting logic circuits based on cell grouping and super-cell placement,” in 2018 Design, Automation & Test in Europe Conference & Exhibition (DATE), 2018, pp. 1465–1468.

\[62\] G. Pasandi and M. Pedram, “An efficient pipelined architecture for superconducting single flux quantum logic circuits utilizing dual clocks,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 2, 2020, art. no. 1300412.

\[63\] M. Li, B. Zhang, and M. Pedram, “Striking a good balance between area and throughput of RSFQ circuits containing feedback loops,” IEEE Transactions on Applied Superconductivity, 2023, 1302606.

\[64\] S. N. Shahsavani and M. Pedram, “TDP-ADMM: A timing driven placement approach for superconductive electronic circuits using alternating direction method of multipliers,” in 2020 57th ACM/IEEE Design Automation Conference (DAC), 2020, pp. 1–6.

\[65\] X. Li, M. Pan, T. Liu, and P. A. Beerel, “Multi-phase clocking for multithreaded gate-level-pipelined superconductive logic,” in 2022 IEEE Computer Society Annual Symposium on VLSI (ISVLSI), 2022, pp. 62– 67.

\[66\] N. Takeuchi, M. Nozoe, Y. He, and N. Yoshikawa, “Low-latency adiabatic superconductor logic using delay-line clocking,” Appl. Phys. Lett., vol. 115, no. 7, Aug. 2019, art. no. 072601.

\[67\] Y. He, N. Takeuchi, and N. Yoshikawa, “Low-latency power-dividing clocking scheme for adiabatic quantum-flux-parametron logic,” Appl. Phys. Lett., vol. 116, no. 18, May 2020, art. no. 182602.

\[68\] R. Saito, C. L. Ayala, and N. Yoshikawa, “Buffer reduction via n-phase clocking in adiabatic quantum-flux-parametron benchmark circuits,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 6, Sep. 2021, art. no. 1302808.

\[69\] Y. He, C. L. Ayala, Y. Zeng, X. Zou, L. Yan, W. Pan, and N. Yoshikawa, “Low clock skew superconductor adiabatic quantum-flux-parametron logic circuits based on grid-distributed blocks,” Supercond. Sci. Technol., vol. 36, no. 1, Dec. 2022, art. no. 015006.

\[70\] R. Yang, S. Yang, J. Ren, X. Gao, W. Yan, and Z. Wang, “A local optimization method for single flux quantum logic circuits design utilizing synchronizer IPs,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 3, 2023, art. no. 1301308.

\[71\] R. Burch, F. Najm, P. Yang, and T. Trick, “A monte carlo approach for power estimation,” IEEE Transactions on Very Large Scale Integration (VLSI) Systems, vol. 1, no. 1, pp. 63–71, 1993.

\[72\] M. Li, F. Wang, and S. Gupta, “Data-driven fault model development for superconducting logic,” in 2020 IEEE International Test Conference (ITC), 2020, pp. 1–5.

\[73\] F. Wang and S. Gupta, “Automatic test pattern generation for timing verification and delay testing of RSFQ circuits,” in 2019 IEEE 37th VLSI Test Symposium (VTS), 2019, pp. 1–6.

\[74\] F. Wang and S. K. Gupta, “An effective and efficient automatic test pattern generation (ATPG) paradigm for certifying performance of rsfq circuits,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 5, 2020, art. no. 1300711.

\[75\] F. Wang and S. Gupta, “Timing verification for rapid single-fluxquantum (RSFQ) logic: New paradigm and models,” in 2019 IEEE International Superconductive Electronics Conference (ISEC), 2019, pp. 1–3.

\[76\] F. Wang, B. Zhang, M. Pedram, and S. Gupta, “Static timing analysis (STA) with timing bleed: Certifying much higher performance for rapid single flux quantum (RSFQ) logic,” Journal of Physics: Conference Series, vol. 1559, no. 1, Jun. 2020, art. no. 012003.

\[77\] M. Li, F. Wang, and S. Gupta, “Methods for testing path delay and static faults in RSFQ circuits,” in 2022 IEEE 40th VLSI Test Symposium (VTS), 2022, pp. 1–7.

\[78\] M. Li, Y. Lin, and S. Gupta, “Design for testability for RSFQ circuits,” in 2023 IEEE 41st VLSI Test Symposium (VTS), 2023.

\[79\] F. Wang and S. Gupta, “Multi-cell characterization: Developing robust cells and abstraction for rapid single flux quantum (RSFQ) logic,” in 2019 IEEE International Test Conference (ITC), 2019, pp. 1–10.

\[80\] C. J. Fourie, “Extraction of DC-biased SFQ circuit Verilog models,” IEEE Transactions on Applied Superconductivity, vol. 28, no. 6, Sep 2018, art. no. 1300811.

\[81\] TimEx. \[Online\]. Available: [https://github.com/sunmagnetics/TimEx](https://github.com/sunmagnetics/TimEx)

\[82\] B. Zhang, M. Li, and M. Pedram, “qSSTA: A statistical static timing analysis tool for superconducting single-flux-quantum circuits,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 7, 2020, art. no. 1301612.

\[83\] B. Zhang, F. Wang, S. Gupta, and M. Pedram, “A statistical static timing analysis tool for superconducting single-flux-quantum circuits,” in 2019 IEEE International Superconductive Electronics Conference (ISEC), 2019, pp. 1–5.

\[84\] C. L. Ayala, O. Chen, and N. Yoshikawa, “AQFPTX: adiabatic quantum-flux-parametron timing extraction tool,” in 2019 IEEE International Superconductive Electronics Conference (ISEC). IEEE, Jul. 2019, pp. 1–3.

\[85\] C. L. Ayala, N. Takeuchi, Q. Xu, T. Narama, Y. Yamanashi, T. Ortlepp, and N. Yoshikawa, “Timing Extraction for Logic Simulation of VLSI Adiabatic Quantum-Flux-Parametron Circuits,” IEICE Tech. Rep., vol. 115, no. 242, pp. 7–12, Oct. 2015.

\[86\] M. A. Karamuftuogl, S. N. Shahsavani, and M. Pedram, “Margin and yield optimization of single flux quantum logic cells using swarm optimization techniques,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 1, 2023, art. no. 1300110.

\[87\] M. A. Karamuftuoglu, S. Nazar Shahsavani, and M. Pedram, Margin Optimization of Single Flux Quantum Logic Cells. Cham: Springer International Publishing, 2023, pp. 105–133.

\[88\] P. le Roux and C. J. Fourie, “Distance-to-failure-maximization optimization algorithm for SFQ logic cells,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 7, Oct 2020, art. no. 1301405.

\[89\] N. Pokhrel, T. Weingartner, R. J. Burwell, E. E. Patrick, and M. E. Law, “Simulating the fabrication of Nb/Al-O/Nb Josephson junction for superconductive electronics application,” in 2019 IEEE International Superconductive Electronics Conference (ISEC), 2019, pp. 1–4.

\[90\] T. Weingartner, N. Pokhrel, M. Sulangi, L. Bjorndal, E. Patrick, and M. E. Law, “Modeling process and device behavior of Josephson junctions in superconductor electronics with TCAD,” IEEE Transactions on Electron Devices, vol. 68, no. 11, pp. 5448–5454, 2021.

\[91\] L. Bjorndal, N. Pokhrel, T. Weingartner, P. Leger, E. Patrick, and M. Law, “Modeling the effects of niobium surface roughness on electrical conductivity of Nb/Al- $\\mathrm { A l O } \_ { x } / \\mathrm { N b }$ Josephson junctions,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 5, Aug. 2023, art. no. 1100805. \[92\] M. A. Sulangi, T. A. Weingartner, N. Pokhrel, E. Patrick, M. Law, and P. J. Hirschfeld, “Disorder and critical current variability in Josephson junctions,” Journal of Applied Physics, vol. 127, no. 3, Jan. 2020, art. no. 033901. \[93\] M. A. Sulangi, L. Bettmann, T. A. Weingartner, N. Pokhrel, E. Patrick, M. Law, A. Kreisel, and P. J. Hirschfeld, “Critical currents in conventional Josephson junctions with grain boundaries,” Journal of Applied Physics, vol. 130, no. 14, Oct. 2021, art. no. 143901.

\[94\] L. Schindler, “The development and characterisation of a parameterised rsfq cell library for layout synthesis,” Ph.D. dissertation, Stellenbosch University, 2021. \[95\] L. Schindler and C. J. Fourie, “Application of phase-based circuit theory to RSFQ logic design,” IEEE Transactions on Applied Superconductivity, vol. 32, no. 3, Apr 2022, art. no. 1300512. \[96\] C. J. Fourie, “Inductance in superconductor integrated circuits,” DEng dissertation, Stellenbosch University, 2023. \[97\] L. Schindler, J. A. Delport, and C. J. Fourie, “The ColdFlux RSFQ cell library for MIT-LL SFQ5ee fabrication process,” IEEE Transactions on Applied Superconductivity, vol. 32, no. 2, Mar 2022, art. no. 1300207. \[98\] P. le Roux, K. Jackman, J. A. Delport, and C. J. Fourie, “Modeling of superconducting passive transmission lines,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug 2019, art. no. 1101605. \[99\] L. Schindler, P. le Roux, and C. J. Fourie, “Impedance matching of passive transmission line receivers to improve reflections between RSFQ logic cells,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 2, Mar 2020, art. no. 1300607.

\[100\] H. F. Herbst, P. le Roux, K. Jackman, and C. J. Fourie, “Improved transmission line parameter calculation through TCAD process modeling for superconductor integrated circuit interconnects,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 7, Oct 2020, art. no. 1100504.

\[101\] P. le Roux, C. Fourie, S. Razmkhah, and P. Febvre, “Accurate small signal simulation of superconductor interconnects in SPICE,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 5, Aug 2021, art. no. 1303006.

\[102\] S. K. Tolpygo, V. Bolkhovsky, T. J. Weir, A. Wynn, D. E. Oates, L. M. Johnson, and M. A. Gouker, “Advanced fabrication processes for superconducting very large-scale integrated circuits,” IEEE Transactions on Applied Superconductivity, vol. 26, no. 3, 4 2016, art. no. 1100110.

\[103\] S. K. Tolpygo, V. Bolkhovsky, R. Rastogi, S. Zarr, A. L. Day, E. Golden, T. J. Weir, A. Wynn, and L. M. Johnson, “Advanced fabrication processes for superconductor electronics: Current status and new developments,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, 2019, art. no. 1102513.

\[104\] C. J. Fourie, C. L. Ayala, L. Schindler, T. Tanaka, and N. Yoshikawa, “Design and characterization of track routing architecture for RSFQ and AQFP circuits in a multilayer process,” IEEE Transactions on Applied Superconductivity, vol. 30, no. 6, Aug 2020, art. no. 1301109.

\[105\] ColdFlux RSFQ Cell Library v3.0. \[Online\]. Available: [https://github.com/sunmagnetics/RSFQlib/tree/master/RSFQlib](https://github.com/sunmagnetics/RSFQlib/tree/master/RSFQlib)

\[106\] S. S. Meher, J. Ravi, M. E. C¸ elik, S. Miller, A. Sahu, A. Talalaevskii, and A. Inamdar, “Superconductor standard cell library for advanced EDA design,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 5, 2021, art. no. 1300807.

\[107\] A. Inamdar, J. Ravi, S. S. Meher, S. Miller, M. Eren C¸ elik, A. E. Lehmann, S. Lo, A. Barker, S. Whiteley, N. Johnson, R. Duncan, S. Devalapalli, N. Gopalan, T. V. Fillipov, and D. Gupta, “Development of superconductor advanced integrated circuit design flow using Synopsys tools,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 5, 2021, art. no. 1301907.

\[108\] Y. He, C. L. Ayala, N. Takeuchi, T. Yamae, Y. Hironaka, A. Sahu, V. Gupta, A. Talalaevskii, D. Gupta, and N. Yoshikawa, “A compact AQFP logic cell design using an 8-metal layer superconductor process,” Supercond. Sci. Technol., vol. 33, no. 3, Feb. 2020, art. no. 035010.

\[109\] L. Schindler, C. L. Ayala, K. Jackman, C. J. Fourie, and N. Yoshikawa, “Adopting a standard track routing architecture for next-generation hybrid ac/dc-biased logic circuits,” IEEE Trans. on Appl. Supercond., 2023, accepted for publication.

\[110\] B. A. P. Nel and M. M. Botha, “MLACA with modified grouping strategy for efficient superconducting circuit analysis,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, 2019, art. no.1100705.

\[111\] B. A. P. Nel and M. M. Botha, “An efficient MLACA-SVD solver for superconducting integrated circuit analysis,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 7, 2019, art. no. 1303310.

\[112\] M. Kamon, M. J. Tsuk, and J. K. White, “FASTHENRY: a multipoleaccelerated 3-D inductance extraction program,” IEEE Transactions on Microwave Theory and Techniques, vol. 42, no. 9, pp. 1750–1758, 9 1994.

\[113\] K. Jackman and C. J. Fourie, “Multipole accelerated magnetic field calculations for superconducting circuits,” Superconductor Science and Technology, vol. 32, no. 1, 2019, art. no. 015011.

\[114\] K. Jackman and C. J. Fourie, “Tetrahedral modeling method for inductance extraction of complex 3-D superconducting structures,” IEEE Transactions on Applied Superconductivity, vol. 26, no. 3, Apr 2016, art. no. 0602305.

\[115\] K. Jackman and C. J. Fourie, “Fast multicore FastHenry and a tetrahedral modeling method for inductance extraction of complex 3D geometries,” in 2015 15th International Superconductive Electronics Conference (ISEC), Jul 2015, pp. 1–3.

\[116\] C. J. Fourie, C. Shawawreh, I. V. Vernik, and T. V. Filippov, “Highaccuracy InductEx calibration sets for MIT-LL SFQ4ee and SFQ5ee processes,” IEEE Transactions on Applied Superconductivity, vol. 27, no. 2, Mar 2017, art. no. 1300805.

\[117\] S. K. Tolpygo, E. B. Golden, T. J. Weir, and V. Bolkhovsky, “Mutual and self-inductance in planarized multilayered superconductor integrated circuits: Microstrips, striplines, bends, meanders, ground plane perforations,” IEEE Transactions on Applied Superconductivity, vol. 32, no. 5, 2022, art. no. 1400331.

\[118\] C. J. Fourie and K. Jackman, “High-fidelity circuit simulation of AQFP circuits through compact models extracted from layout,” Journal of Physics: Conference Series, vol. 2323, no. 1, Aug 2022, art. No. 012034.

\[119\] N. Werthamer, “Nonlinear self-coupling of josephson radiation in superconducting tunnel junctions,” Physical Review, vol. 147, no. 1, p. 255, 1966.

\[120\] A. Larkin and Y. N. Ovchinnikov, “Tunnel effect between superconductors in an alternating field,” Sov. Phys. JETP, vol. 24, no. 11, pp. 1035–1040, 1967.

\[121\] R. E. Harris, “Cosine and other terms in the josephson tunneling current,” Physical Review B, vol. 10, no. 1, p. 84, 1974.

\[122\] L. Iwanikow and P. Febvre, “Time-domain simulator of Josephson junctions based on the BCS theory,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 5, 2023, art. no. 1800605.

\[123\] C. J. Fourie and K. Jackman, “Software tools for flux trapping and magnetic field analysis in superconducting circuits,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug 2019, art. no. 1301004.

\[124\] K. Jackman and C. J. Fourie, “Flux trapping experiments to verify simulation models,” Superconductor Science and Technology, vol. 33, no. 10, 2020, art. no. 105001.

\[125\] C. J. Fourie and K. Jackman, “Experimental verification of moat design and flux trapping analysis,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 5, Aug 2021, art. no. 1300507.

\[126\] C. J. Fourie, N. Takeuchi, K. Jackman, and N. Yoshikawa, “Evaluation of flux trapping moat position on AQFP cell performance,” Journal of Physics: Conference Series, vol. 1975, no. 1, Jul 2021, art. no. 012027.

\[127\] J. Lei, K. Cheng, J. Ren, M. Niu, H. Zhou, Y. Gao, and Z. Wang, “Design and implementation of two-stage time-to-digital converter based on Rapid Single-Flux-Quantum circuits,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 2, 2023, art. no. 1100107.

\[128\] M. Roncken, E. Esimai, V. Ramanathan, W. Hunt, and I. Sutherland, “State access for RSFQ test and analysis,” IEEE Transactions on Applied Superconductivity, 2023, in print.

\[129\] R. Cheng, C. Kirst, and D. Vasudevan, “Superconducting-oscillatory neural network with pixel error detection for image recognition,” IEEE Transactions on Applied Superconductivity, pp. 1–8, 2023, in print.

\[130\] A. E. Madden, J. C. Willard, R. Loloee, and N. O. Birge, “Phase controllable josephson junctions for cryogenic memory,” Superconductor Science and Technology, vol. 32, no. 1, Nov 2018, art. no. 015001.

\[131\] Y. Somei, H. Shimada, and Y. Mizugaki, “Enhanced operation frequencies of bipolar double-flux-quantum amplifiers fabricated using $1 0 ~ \\mathrm { k A }$ $\\mathrm { c m } ^ { - 2 }$ $\\mathrm { N b } / \\mathrm { A l O } \_ { x } / \\mathrm { N b }$ integration process,” Japanese Journal of Applied Physics, vol. 60, no. 7, Jul 2021, art. no. 073001.

\[132\] Q. Zhang, H. Wang, G. Li, X. Tang, J. Ren, W. Peng, and Z. Wang, “Geometric dependence of washer inductance for NbN DC SQUIDs,” IEEE Transactions on Applied Superconductivity, vol. 28, no. 7, 2018, art. no. 1601704.

\[133\] A. Labbe, E. Parzy, E. Thiaudi ´ ere, P. Massot, J.-M. Franconi, C. Ulysse, \` Y. Lemaˆıtre, B. Marcilhac, D. Cret´ e, and J. Kermorvant, “Effects of flux ´ pinning on the DC characteristics of meander-shaped superconducting quantum interference filters with flux concentrator,” Journal of Applied

\[134\] H. Li, J. Liu, Y. Zhang, H. Cai, G. Li, Q. Liu, S. Han, and W. Chen, “Principle and experimental investigation of current-driven negativeinductance superconducting quantum interference device,” Superconductor Science and Technology, vol. 30, no. 3, Jan 2017, art. no. 035012.

\[135\] S. Kempf, M. Wegner, A. Fleischmann, L. Gastaldo, F. Herrmann, M. Papst, D. Richter, and C. Enss, “Demonstration of a scalable frequency-domain readout of metallic magnetic calorimeters by means of a microwave SQUID multiplexer,” AIP Advances, vol. 7, no. 1, 2017, art. no. 015007.

\[136\] S. Kempf, M. Wegner, L. Deeg, A. Fleischmann, L. Gastaldo, F. Herrmann, D. Richter, and C. Enss, “Design, fabrication and characterization of a 64 pixel metallic magnetic calorimeter array with integrated, on-chip microwave squid multiplexer,” Superconductor Science and Technology, vol. 30, no. 6, May 2017, art. no. 065002.

\[137\] D. Xu, J. Li, S. Wang, M. Ma, W. Cao, X. Wang, M. Zhang, J. Zhao, and Q. Zhong, “Low-noise second-order gradient SQUID current sensors overlap-coupled with input coils of different inductances,” Superconductor Science and Technology, vol. 35, no. 8, Jun 2022, art. no. 085004.

\[138\] Y.-P. Pan, Y. Wang, R.-T. Yang, Y. Tang, X.-Y. Liu, H. Jin, L.-X. Ma, Y.-S. Lin, Z. Wang, J. Ren, Y.-H. Wang, and L. Chen, “Characterization of scanning SQUID probes based on 3D nano-bridge junctions in magnetic field,” Chinese Physics Letters, vol. 37, no. 8, Aug 2020, art. no. 080702.

\[139\] Y. He, S. Michibayashi, N. Takeuchi, and N. Yoshikawa, “Sharpselectivity in-line topology low temperature superconducting bandpass filter for superconducting quantum applications,” Superconductor Science and Technology, vol. 33, no. 3, Feb 2020, art. no. 035012.

\[140\] C. J. Fourie, “Electronic design automation tools for superconducting circuits,” Journal of Physics: Conference Series, vol. 1590, no. 1, Jun 2020, art. no. 012040.

\[141\] C. Pegrum, “Modelling high $\\mathit { T } \_ { C }$ electronics,” Superconductor Science and Technology, vol. 36, no. 5, Mar 2023, art. no. 053001.

\[142\] S. V. Rylov, “Clockless dynamic SFQ and gate with high input skew tolerance,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, Aug 2019, art. no. 1300805.

\[143\] S. Rylov, M. Beck, K. Tien, J. Bulzacchelli, M. Wong, J. Timmerwilke, and D. Friedman, “Superconducting vlsi logic cell library using dcpowered clockless dynamic sfq gates and asic-style layout template,” IEEE Transactions on Applied Superconductivity, vol. 33, no. 5, Aug 2023, art. no. 1303207.